# chromium-smartroom 159

A Chromium 159.0.8154.58 package for the SmartRoom Mac Studio rooms. It starts
from Omarchy stable (`omacom-io/omarchy-pkgs` pkgbuilds/chromium) and adds
direct V4L2 decode and encode on Apple's AVD and AVE. Decode and encode go
through V4L2: `use_vaapi=false`, `use_v4l2_codec=true`, `use_av1_hw_decoder=true`.

The build uses Google's Debian Bullseye arm64 sysroot (`use_sysroot=true`) and
keeps Chromium's bundled libraries. Arch shared libraries such as simdutf,
dav1d, openh264, opus, webp, and FLAC stay inside the binary. Qt stays off
(`use_qt5=false`, `use_qt6=false`). `use_thin_lto=false`, `is_cfi=false`, and
`concurrent_links=1`, because the Studio has 31 GB and runs a kiosk while it
builds.

It is built on the home Mac Studio (`home-studio-heavy`, aarch64) and shipped
as a prebuilt package whose digest is recorded in `BUILT` and pinned in
`smartroomtesting/omarchy-mac-installer` (`smartroom/room/prebuilt.sha256`).

What is added to Omarchy stable:

- `sr-0001` to `sr-0016`: Apple AVD stateless decode, AVE stateful H.264/HEVC
  encode, and desktop Linux V4L2 GPU sandbox brokering. `sr-0008` is rebased
  onto 159's `CreateV4L2VEA` signature; the V4L2 encoder behavior is unchanged.
- `chromium-v4l2.rules`: udev links `/dev/video-dec0`, `/dev/media-dec0`,
  `/dev/video-enc0` and `/dev/video-enc1`, kept for older kiosk scripts. The
  GPU sandbox finds the codec nodes itself.
- Native aarch64 fixes that 159 still needs: the node version check,
  compiler-rt paths, the rust 1.95 bytemuck fix, isolatedDeclarations,
  TypeScript, and the chromium-bidi `Protocol` import. Crubit
  `cc_bindings_from_rs` is built from the revision pinned by this release with
  rustc 1.99.0. The lite tarball's x86-64 `gn` is replaced with the aarch64
  `gn` pinned by DEPS, because V8 metagen runs `buildtools/linux64/gn`.

Build on aarch64 with `build-chromium-smartroom.sh prep` and then
`build-chromium-smartroom.sh build`, as an unprivileged user inside the
srbuild chroot. That script uses the rustup toolchain 1.99.0 through
`SR_RUST_SYSROOT`.
