#!/usr/bin/env bash
# Usage: B3TA_KEY=... ./b3ta-upload.sh FILE [FILE...]
set -euo pipefail
: "${B3TA_KEY:?set B3TA_KEY}"
[ $# -ge 1 ] || { echo "usage: $0 FILE [FILE...]" >&2; exit 1; }
for f in "$@"; do
  curl -fsS -X POST --data-binary "@$f" -H "Authorization: Bearer $B3TA_KEY" -H "Content-Type: application/octet-stream" \
    --get --data-urlencode "name=$(basename "$f")" "https://b3ta.lol/api/files/upload" | sed -n 's/.*"url" *: *"\([^"]*\)".*/\1/p'
done
