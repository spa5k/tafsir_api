#!/usr/bin/env bash
# Publish tafsir/ and data/ to a Cloudflare R2 bucket with rclone.
#
# Uploads new and changed files, then deletes files that are no longer in the
# repository. Objects outside tafsir/ and data/ are never touched.
#
# Required environment variables:
#   R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET
# Optional:
#   R2_ENDPOINT   for buckets with a jurisdiction, for example
#                 https://<account>.eu.r2.cloudflarestorage.com
#
# Extra arguments go to rclone:
#   scripts/sync_r2.sh --dry-run
#   scripts/sync_r2.sh --max-delete 10000   # after an edition is removed

set -euo pipefail
cd "$(dirname "$0")/.."

: "${R2_ACCESS_KEY_ID:?is not set}"
: "${R2_SECRET_ACCESS_KEY:?is not set}"
: "${R2_BUCKET:?is not set}"
if [ -z "${R2_ENDPOINT:-}" ]; then
  R2_ENDPOINT="https://${R2_ACCOUNT_ID:?is not set}.r2.cloudflarestorage.com"
fi

if [ -n "$(git status --porcelain -- tafsir data)" ]; then
  echo "error: tafsir/ or data/ has uncommitted changes. Commit them first." >&2
  exit 1
fi

# Credentials go through the environment so they do not show in process lists.
export RCLONE_CONFIG_R2_TYPE=s3
export RCLONE_CONFIG_R2_PROVIDER=Cloudflare
export RCLONE_CONFIG_R2_ENDPOINT="$R2_ENDPOINT"
export RCLONE_CONFIG_R2_ACCESS_KEY_ID="$R2_ACCESS_KEY_ID"
export RCLONE_CONFIG_R2_SECRET_ACCESS_KEY="$R2_SECRET_ACCESS_KEY"
# Tokens that are limited to one bucket cannot check or create buckets.
export RCLONE_CONFIG_R2_NO_CHECK_BUCKET=true

echo "Publishing commit $(git rev-parse --short HEAD) to bucket $R2_BUCKET"

for dir in data tafsir; do
  echo "== $dir"
  # --checksum: a new checkout changes every modification time, so dates cannot
  #   tell which files changed.
  # --fast-list: about 800 list requests instead of one or more per directory.
  # --s3-no-head: rclone sends an MD5 with each upload and the server checks it,
  #   so a second request for each file is not necessary.
  rclone sync "$dir" "r2:$R2_BUCKET/$dir" \
    --include '*.json' \
    --checksum \
    --fast-list \
    --s3-no-head \
    --transfers 64 \
    --checkers 32 \
    --delete-after \
    --max-delete 1000 \
    --header-upload 'Cache-Control: public, max-age=3600, s-maxage=86400' \
    --stats 15s --stats-one-line --stats-log-level NOTICE \
    "$@"
done
