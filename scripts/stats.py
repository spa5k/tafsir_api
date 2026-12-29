#!/usr/bin/env python3
"""Show request statistics for tafsir.quranapis.com.

Prints the number of requests, the HTTP statuses, the most used editions and
the apps that send the most requests. Only totals are read. The script does not
read or store IP addresses.

Needs the Cloudflare CLI (``cf``) with a login, and these variables:

    CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_ZONE_ID

Usage: ``scripts/stats.py [--days 30] [--top 15]``

Cloudflare samples busy traffic, so the numbers are estimates. The editions are
counted from the 10,000 most requested URLs, and so are the app names in the URL
(``/app/NAME/tafsir/...``).
"""

import argparse
import collections
import json
import os
import subprocess
import sys

HOST = "tafsir.quranapis.com"
MAX_ROWS = 10_000  # page size limit of the Cloudflare SQL API


def query(column, where, days, limit):
    sql = (
        f"SELECT {column} AS value, COUNT() AS requests FROM events.httpRequests "
        f"WHERE clientRequestHttpHost = '{HOST}' {where} "
        f"AND timestamp >= now() - INTERVAL {days} DAY "
        f"GROUP BY value ORDER BY requests DESC LIMIT {limit} FORMAT TabSeparated"
    )
    zone = os.environ["CLOUDFLARE_ZONE_ID"]
    result = subprocess.run(
        ["cf", "sql", "query", sql, f"--scope-zone={zone}"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        sys.exit(f"error: the Cloudflare query failed\n{result.stderr or result.stdout}")
    lines = json.loads(result.stdout).splitlines()
    rows = (line.rsplit("\t", 1) for line in lines if line)
    return [(value, int(requests)) for value, requests in rows]


def show(title, rows, total):
    print(f"\n{title}")
    for value, requests in rows:
        # Clients choose this text, so remove characters that control a terminal.
        text = "".join(c for c in value if c.isprintable())[:70] or "(none)"
        print(f"  {requests:>12,}  {requests / total:>6.1%}  {text}")


def main():
    parser = argparse.ArgumentParser(description="Show request statistics.")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--top", type=int, default=15)
    args = parser.parse_args()

    for name in ("CLOUDFLARE_ACCOUNT_ID", "CLOUDFLARE_ZONE_ID"):
        if not os.environ.get(name):
            sys.exit(f"error: {name} is not set")

    statuses = query("edgeResponseStatus", "", args.days, 50)
    total = sum(requests for _, requests in statuses)
    if not total:
        sys.exit(f"No requests in the last {args.days} days.")

    served = "AND edgeResponseStatus = 200"
    editions = collections.Counter()
    url_apps = collections.Counter()
    for path, requests in query("clientRequestPath", served, args.days, MAX_ROWS):
        parts = path.split("/")
        if len(parts) > 3 and parts[1] == "app":
            url_apps[parts[2]] += requests
            parts = parts[:1] + parts[3:]
        if len(parts) > 3 and parts[1] == "tafsir":
            editions[parts[2]] += requests
    apps = query("userAgent", served, args.days, args.top)

    print(f"{HOST}, last {args.days} days: {total:,} requests")
    show("HTTP status", statuses, total)
    show("Editions", editions.most_common(args.top), total)
    show("Apps (name in the URL)", url_apps.most_common(args.top), total)
    show("Apps (User-Agent)", apps, total)


if __name__ == "__main__":
    main()
