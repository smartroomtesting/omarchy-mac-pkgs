#!/bin/bash
# smartroom-release source, recipe (packages/smartroom-release/PKGBUILD), and
# tests live canonically in smartroomtesting/smartroomcontrollerfirmware.
# Ensure neither the old source tree nor the duplicate recipe returns here.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(cd -- "$here/../.." && pwd)
fail() { echo "FAIL smartroom-release recipe guard: $*" >&2; exit 1; }

if [[ -e $root/smartroom-release ]]; then
  fail "smartroom-release/ is back in this fork; its source and tests live in smartroomcontrollerfirmware"
fi
if [[ -e $root/smartroom/pkgbuilds/smartroom-release ]]; then
  fail "smartroom/pkgbuilds/smartroom-release is back in this fork; its recipe lives in smartroomcontrollerfirmware/packages/smartroom-release"
fi
echo "ok - no smartroom-release source or duplicate recipe in this fork"
