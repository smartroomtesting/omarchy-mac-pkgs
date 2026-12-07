#!/bin/bash
# The tracked commit-msg hook rejects an AI trailer and allows a plain message.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(cd -- "$here/../.." && pwd)
hook=$here/hooks/commit-msg
chmod +x "$hook"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
printf 'Fix the unit.\n' >"$tmp/ok.txt"
"$hook" "$tmp/ok.txt"
printf 'Fix the unit.\n\nCo-Authored-By: Example <dev@example.org>\n' >"$tmp/bad.txt"
if "$hook" "$tmp/bad.txt" >/dev/null 2>&1; then
  echo "not ok - commit-msg hook accepted an AI trailer" >&2
  exit 1
fi
common=$(git -C "$root" rev-parse --path-format=absolute --git-common-dir)
mkdir -p "$common/hooks"
cp "$hook" "$common/hooks/commit-msg"
chmod +x "$common/hooks/commit-msg"
echo "ok - commit-msg hook"
