#!/usr/bin/env bash
# Offline checks for the carried aura edge PKGBUILD and docs.
set -euo pipefail

here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(cd -- "$here/../.." && pwd)
pkgdir=$root/smartroom/pkgbuilds/aura
pkgbuild=$pkgdir/PKGBUILD
carry=$root/CARRY.md
proc=$root/smartroom/docs/carried-packages.md

fail() { echo "FAIL aura-pkg: $*" >&2; exit 1; }

(
  # shellcheck disable=SC1090
  source "$pkgbuild"
  [[ $_commit =~ ^[0-9a-f]{40}$ ]] || fail "_commit is not a 40-hex hash: $_commit"
  [[ $pkgver == *.sredge[0-9]* ]] || fail "unexpected pkgver: $pkgver"
  [[ ${source[*]} == *"https://github.com/smartroomtesting/aura.git#commit=${_commit}"* ]] ||
    fail "source does not pin smartroomtesting/aura commit $_commit"
  grep -Fq "$_commit" "$carry" || fail "CARRY.md does not name $_commit"
  grep -Fq "${pkgver}-${pkgrel}" "$carry" || fail "CARRY.md does not name ${pkgver}-${pkgrel}"

  for i in "${!source[@]}"; do
    item=${source[$i]}
    sum=${sha256sums[$i]}
    if [[ $item == *::* ]]; then
      [[ $sum == SKIP ]] || fail "expected SKIP checksum for $item"
      continue
    fi
    [[ -f $pkgdir/$item ]] || fail "missing local source file: $item"
    got=$(sha256sum "$pkgdir/$item" | awk '{print $1}')
    [[ $got == "$sum" ]] || fail "sha256 mismatch for $item ($got != $sum)"
  done

  if command -v vercmp >/dev/null 2>&1; then
    (( $(vercmp "${pkgver}-${pkgrel}" "1.0.0b21.r69.g8785b07e-1") > 0 )) ||
      fail "${pkgver}-${pkgrel} must sort above 1.0.0b21.r69.g8785b07e-1"
    (( $(vercmp "${pkgver}-${pkgrel}" "1.0.0b22-1") < 0 )) ||
      fail "${pkgver}-${pkgrel} must sort below 1.0.0b22-1"
  fi
)

[[ -f $proc ]] || fail "missing process doc: $proc"
grep -Fq "https://github.com/aurora-silicon/aura/pull/995" "$proc" ||
  fail "carried-packages.md missing upstream PR link for aura#995"

echo "PASS aura-pkg"
