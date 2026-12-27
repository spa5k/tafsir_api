#!/usr/bin/env python3
"""Import one translated tafsir from tanzil.net into tafsir/<slug>.

Example:
    python3 scripts/import_tanzil.py id.jalalayn in-tafsir-jalalayn

The edition must already be in data/editions.json; the script sets its source
to Tanzil. The file is checked before use: its footer must name the requested
translation, and it must have a text for every ayah.

Terms of use (https://tanzil.net/trans/): the translations are for
non-commercial purposes only. The wording is redistributed unchanged.
"""

import argparse
import re
import subprocess
from pathlib import Path

from import_qul_sqlite import (
    load_editions,
    load_surahs,
    update_readme,
    write_json,
    write_tafsir,
)

SOURCE = "https://tanzil.net/trans/"
LINE_RE = re.compile(r"(\d+)\|(\d+)\|(.*)")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("translation_id", help="Tanzil translation ID, for example id.jalalayn")
    parser.add_argument("slug")
    parser.add_argument("--ayah-data", default="data/ayah_data.json")
    parser.add_argument("--data-editions", default="data/editions.json")
    parser.add_argument("--tafsir-editions", default="tafsir/editions.json")
    parser.add_argument("--readme", default="README.md")
    parser.add_argument("--output-root", default="tafsir")
    return parser.parse_args()


def parse(content, translation_id, surahs):
    if not re.search(rf"^#\s+ID: {re.escape(translation_id)}$", content, re.M):
        raise RuntimeError(f"the file does not name the translation {translation_id}")
    texts = {}
    for line in content.splitlines():
        match = LINE_RE.fullmatch(line)
        if match and match[3].strip():
            texts[int(match[1]), int(match[2])] = match[3].strip()
    expected = {(surah, ayah) for surah, count in surahs for ayah in range(1, count + 1)}
    if texts.keys() != expected:
        raise RuntimeError(f"unexpected or missing ayahs: {sorted(texts.keys() ^ expected)[:20]}")
    return texts


def main():
    args = parse_args()
    surahs = load_surahs(args.ayah_data)
    editions = load_editions(args.data_editions)
    edition = next(edition for edition in editions if edition["slug"] == args.slug)

    result = subprocess.run(
        ["curl", "-sSL", "--fail", "-m", "120", SOURCE + args.translation_id], capture_output=True, check=True
    )
    texts = parse(result.stdout.decode("utf-8-sig"), args.translation_id, surahs)
    print(write_tafsir(args.output_root, args.slug, texts, surahs))

    edition["source"] = SOURCE
    write_json(Path(args.data_editions), editions)
    write_json(Path(args.tafsir_editions), editions)
    update_readme(args.readme, editions)


if __name__ == "__main__":
    main()
