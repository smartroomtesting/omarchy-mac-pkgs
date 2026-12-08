#!/usr/bin/env bash
# The docs-reference lint passes the tree and catches line references and missing paths.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "$here/docs_reference_lint.py"
python3 "$here/docs_reference_lint.py" --self-test
echo "ok - docs reference lint"
