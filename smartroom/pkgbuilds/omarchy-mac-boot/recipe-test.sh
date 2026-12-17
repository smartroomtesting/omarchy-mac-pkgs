#!/bin/bash
# The omarchy-mac-boot recipe, offline: user4k.patch was dropped after
# omacom/omarchy-mac-pkgs#46/#243 merged upstream, so PKGBUILD builds directly
# from this tree with no local patch, depends on smartroom-omarchy-helpers and
# aurora-scripts (not omarchy or asahi-alarm-keyring), and the console tests
# pass on this tree directly.
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
repo=$(cd -- "$here/../../.." && pwd)
t=$(mktemp -d); trap 'rm -rf "$t"' EXIT
fail() { echo "not ok - $*" >&2; exit 1; }

[[ ! -e $here/user4k.patch ]] || fail "user4k.patch should stay removed (merged upstream)"
! grep -q 'user4k\.patch' "$here/PKGBUILD" || fail "PKGBUILD must not reference user4k.patch"
echo "ok - user4k.patch is dropped from recipe and PKGBUILD"

depends_block=$(sed -n '/^[[:space:]]*depends=(/,/)/p' "$here/PKGBUILD")
grep -q "'smartroom-omarchy-helpers'" <<<"$depends_block" || fail "PKGBUILD must depend on smartroom-omarchy-helpers"
grep -q "'aurora-scripts>=20260127.1'" <<<"$depends_block" || fail "PKGBUILD must depend on aurora-scripts>=20260127.1"
! grep -q "'omarchy'" <<<"$depends_block" || fail "PKGBUILD must not depend on desktop omarchy"
! grep -q "'asahi-alarm-keyring'" <<<"$depends_block" || fail "PKGBUILD must not depend on dropped asahi-alarm-keyring"
! grep -v '^[[:space:]]*#' "$here/PKGBUILD" | grep -q 'omarchy-mkinitcpio-hooks-baseline' || fail "PKGBUILD must not require omarchy-mkinitcpio-hooks-baseline on headless rooms"
echo "ok - PKGBUILD dependencies match SmartRoom edge + upstream aurora-scripts"

cp -a "$repo/omarchy-mac-boot" "$t/boot"
(cd "$t/boot/test" && bash apple-grub-console-test.sh >"$t/test.out" 2>&1) \
  || fail "apple-grub-console-test.sh fails: $(tail -5 "$t/test.out")"
(cd "$t/boot/test" && bash headless-device-wait-test.sh >"$t/headless.out" 2>&1) \
  || fail "headless-device-wait-test.sh fails: $(tail -5 "$t/headless.out")"
echo "ok - apple-grub-console-test.sh and headless-device-wait-test.sh pass"
