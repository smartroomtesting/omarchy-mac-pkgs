#!/usr/bin/env bash
# Build driver for chromium-smartroom on an aarch64 build host inside /var/lib/srbuild/chroot.
#   prep:  download, extract, fetch arm64 sysroot, apply Omarchy + SmartRoom V4L2 patches.
#   build: run gn gen + ninja + package() on the prepared tree (makepkg -e).
#   all:   prep followed by build.
set -euo pipefail

phase=${1:-all}
SRBUILD_DIR=${SRBUILD_DIR:-/var/lib/srbuild}
T=${SR_RUST_SYSROOT:-$SRBUILD_DIR/.rustup/toolchains/1.99.0-aarch64-unknown-linux-gnu}

if [[ -d "$T/bin" ]]; then
  export PATH="$T/bin:/usr/local/bin:/usr/bin:/bin"
  export SR_RUST_SYSROOT="$T"
  export RUSTUP_TOOLCHAIN="${T##*/}"
  export RUSTUP_AUTO_INSTALL=0
fi

export NINJAFLAGS=${NINJAFLAGS:--j10}
export MAKEFLAGS=${MAKEFLAGS:--j10}

case "$phase" in
  prep)
    makepkg --nobuild --nodeps --noconfirm
    ;;
  build)
    makepkg -e --nodeps --noconfirm --force
    ;;
  all)
    makepkg --nodeps --noconfirm --force
    ;;
  *)
    echo "usage: $0 prep|build|all" >&2
    exit 2
    ;;
esac
