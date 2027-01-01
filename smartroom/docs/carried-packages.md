# Maintained process for SmartRoom carried packages

SmartRoom maintains its own edge-line packages (`aura`, `linux-aurora`,
the network camera module `v4l2loopback-aurora`, and the prebuilt room browser `chromium-smartroom`, alongside the
boot packages listed in `CARRY.md`) for as long as rooms require patches not yet
landed in Omarchy's published channel packages. Switching to an upstream Omarchy
package happens only once that channel package carries every required fix and
passes Studio qualification.

## 1. What we carry and why

| Package | Repo / Branch | Carried changes and why | Upstream PR links (drop condition) |
| --- | --- | --- | --- |
| `aura` | `smartroomtesting/aura` (`smartroom/aura-1.0.0b21.r69`) | Single-commit carry on upstream Omarchy edge `aura-1.0.0b21.r69-1` (`7cbf02da6af806959ec9d7236feaa0a1dfa5e4d4`): cherry-pick of `aurora-silicon/aura#995` (`72fa0727f44c0bcd7cc9f4f0c740758dac5da603`) so T602x (`iop,ascwrap-v4`) SIO protocol-9 firmware receives 5x32-byte DMA shim and 8x8-byte device-type tables in the 1 TiB window instead of T6041 protocol-10 tables, preventing the SIO data-abort crash on DisplayPort/HDMI audio. | Drop when [aurora-silicon/aura#995](https://github.com/aurora-silicon/aura/pull/995) lands in an Omarchy edge `aura` release. |
| `linux-aurora` (`linux-aurora-headers`) | `smartroomtesting/linux` (`smartroom/aurora-7.3.0-18`) | Razor-thin 13-commit carry on upstream `omacom/linux-aurora` tag `aurora-7.3.0-18` (`18caeca808316c32f1d53c90d917a5cb3a557261`): three J475c `arch/arm64/boot/dts/apple/t6021-j475c.dts` commits (`dcpext2`/`dcpext3` wiring across all four rear USB-C ports for three simultaneous displays, SMC temperature discovery / `mTPL` thermal pressure / verified power rails, and `dpaudio3`/`dpaudio4` audio wiring for `dcpext2`/`dcpext3`), Apple AVE sysfs usage counters (`busy_ns`, `active_sessions`, `frames`), the `apple-dcp` fix keeping dropped Type-C sink recovery active across CRTC poweroff (preventing `typec_crtc_off` from blocking `typec_dropped_wq`, forced DRM detect, and `IRQ_HPD` recovery), two `apple-dcp` fixed HDMI recovery commits (guarding `hdmi_crtc_off` standby hold against disconnected or mode-less outputs, and bounded DPTX/HPD re-probe recovery when a slow-waking fixed HDMI sink reports connected with zero valid modes while HPD stays high), and six `apple-dcp`/`tipd` Type-C multi-display wake recovery commits (narrowing routed direct Type-C ports to their owner CRTC and refusing unstable follow swaps, unwinding `dcp_dptx_park()` error state and reconnecting restored follow routes, recovering DCP 12.3/13.5 Type-C pipelines after route-enable failure or link fault, fixing legacy DCP EDID retry / `late_notify` re-arm / AV-rebind EDID wipe, forwarding repeated CD321x sticky `IRQ_HPD` attentions to the fabric mux, and binding unmatched `DPDEV_ENDPOINT` services on DCP 12.3/13.5 with reusable slots). Upstream `aurora-7.3.0-18` already includes the T6021 AVE encoder stack, disabled auxiliary DMA blocks, and warm-reboot USB3 fixes. | Drop when all thirteen commits land in an `omacom/linux-aurora` release:<br>J475c `dcpext2`/`dcpext3`: [aurora-silicon/linux#6698](https://github.com/aurora-silicon/linux/pull/6698)<br>J475c SMC sensors + `mTPL`: [aurora-silicon/linux#6686](https://github.com/aurora-silicon/linux/pull/6686)<br>AVE sysfs usage counters: [aurora-silicon/linux#6851](https://github.com/aurora-silicon/linux/pull/6851)<br>J475c `dpaudio3`/`dpaudio4` (follows T6041 pattern in [aurora-silicon/linux#2780](https://github.com/aurora-silicon/linux/pull/2780))<br>`drm/apple`: keep dropped Type-C sink recovery active across CRTC poweroff (Fixes `2668e025c932`)<br>`drm/apple`: do not arm HDMI standby hold on disconnected or mode-less outputs (Fixes `1ec5949923ba`)<br>`drm/apple`: recover fixed HDMI sinks reporting zero valid modes on hotplug<br>`drm/apple`: keep routed direct Type-C ports on their owner CRTC and guard unstable swaps<br>`drm/apple`: unwind `dcp_dptx_park()` state on error and reconnect restored follow routes<br>`drm/apple`: recover DCP 12.3/13.5 Type-C pipelines after route-enable failure or link fault<br>`drm/apple`: fix legacy DCP EDID retry, `late_notify` re-arm, and AV-rebind EDID wipe<br>`usb: typec: tipd`: forward repeated CD321x sticky `IRQ_HPD` attentions to fabric mux<br>`drm/apple`: bind unmatched `DPDEV_ENDPOINT` services on DCP 12.3/13.5 with reusable slots |
| `omarchy-mac-boot`, `smartroom-omarchy-helpers`, `smartroom-boot-os` | `smartroomtesting/omarchy-mac-pkgs` (`smartroom/edge`) | Headless boot flow (`TARGET_OS_NAME` preserved across first boot, no owner provisioning/TTY1 hang), extracted unchanged runtime helpers without desktop `omarchy`, and `aurora-bless` wrapper. | See `CARRY.md` table (carried in fork; SmartRoom-specific). |
| `chromium-smartroom` | Built on aarch64 Mac Studio (M2 Max) | Omarchy stable Chromium 159.0.8154.112 with the Debian Bullseye arm64 sysroot, bundled libraries, PGO (`linux.pgo` + merged ARM64 Graphite PGO), verified Graphite/Canvas2D/color fixes, and direct V4L2 hardware decode and encode (`omarchy-chromium-bin` replacement). Pinned by SHA-256 in `omarchy-mac-installer` (`smartroom/room/prebuilt.sha256`). | Maintained separately until upstream Chromium/Omarchy builds include V4L2 encode/decode parity. |
| `v4l2loopback-aurora` | Upstream [v4l2loopback](https://github.com/v4l2loopback/v4l2loopback) tag `v0.15.4` (sha256 pinned in `smartroom/pkgbuilds/v4l2loopback-aurora/PKGBUILD`), built against our `linux-aurora-headers` with LLVM 20 | The room's network camera: one loopback device (`/dev/video30`, "Network camera") that the Room Controller feeds from an RTSP camera with ffmpeg and Chromium lists as a webcam. A prebuilt module for exactly one `linux-aurora` build (no dkms on a room); its `depends` pins that kernel. | Upstreamed in [omacom/omarchy-pkgs#5927](https://github.com/omacom/omarchy-pkgs/pull/5927). Drop the carried rebuild once we drop the carried `linux-aurora` and the channel ships `v4l2loopback-aurora` for the matching upstream kernel. |

## 2. Reproducible builds

All aarch64 package builds run on a native aarch64 build host (never on an Intel Mini) inside `/var/lib/srbuild/chroot`.

1. **Kernel (`linux-aurora`, `linux-aurora-headers`)**:
   - Before packaging, DT changes must compile cleanly with zero `dtc` warnings and pass J475c DTB verification (display `dcpext0..3`, AVE encoders/aux DMA, SMC hwmon).
   - Push the target commit to `smartroomtesting/linux` so `_commit` in `smartroom/pkgbuilds/linux-aurora/PKGBUILD` is reachable by URL.
   - Bump `_aurorarel` (`<N>.sredge<M>`, which sorts above `7.3.0.aurora<N>-2` and below `7.3.0.aurora<N+1>-1`) or `pkgrel` whenever `_commit` changes so `pacman` sees an upgrade and `uname -r` (`7.3.0-${_aurorarel}-${pkgrel}-ARCH`) tracks the build.
   - Build and sign with the SmartRoom package key (`SMARTROOM_PKG_KEY`):
     ```sh
     cd smartroom/pkgbuilds/linux-aurora
     OMARCHY_BUILD_JOBS=8 PKGDEST=/path/to/out PKGEXT='.pkg.tar.zst' \
       makepkg --force --cleanbuild --syncdeps --noconfirm --sign --key "$SMARTROOM_PKG_KEY"
     ```
   - `prepare()` pins Rust 1.96.0 (plus Rust 1.99.0 `rustfmt` for the kernel tree's private bindgen builder) and LLVM 20, configures the kernel via `configure.sh` and `validate-config.py`, and enforces `-ARCH` kernelrelease; `_package_kernel()` records `/usr/share/doc/linux-aurora/smartroom-kernel-commit`.
   - Whenever `uname -r` changes (a new `_commit`, `_aurorarel` or `pkgrel`), rebuild `v4l2loopback-aurora`: `smartroom/pkgbuilds/v4l2loopback-aurora/PKGBUILD` derives `_auroraver`, `_aurorarel` and `_aurorapkgrel` automatically from `../linux-aurora/PKGBUILD` (`smartroom/test/v4l2loopback-aurora-recipe-test.sh` verifies they match). `smartroom/build-packages` in the installer builds it right after the kernel, against the `linux-aurora-headers` it just built (`AURORA_KERNEL_BUILD_DIR`, `LLVM=/usr/lib/llvm20/bin/`); its `check()` refuses a module whose `modinfo -F vermagic` is not the new release. A release image without it fails `desk-check` (network camera).
2. **Full local `smartroom` repository**:
   - In `smartroomtesting/omarchy-mac-installer` (`smartroom/edge`):
     ```sh
     SMARTROOM_PKG_KEY=<fpr> \
     SMARTROOM_EDGE_BOOT_PACKAGES=/path/to/prebuilts \
     SMARTROOM_ROOM_PACKAGES=/path/to/chromium-pkg \
       smartroom/build-packages OUT_PKGS <omarchy-mac-pkgs-commit>
     ```
   - Without `SMARTROOM_EDGE_BOOT_PACKAGES`, `smartroom/build-packages` compiles `linux-aurora` and `v4l2loopback-aurora` (against the headers it just built) directly from their pinned PKGBUILDs (`aura` comes from the upstream Omarchy `edge` channel); with it, that directory must hold `linux-aurora`, `linux-aurora-headers`, and `v4l2loopback-aurora` for the same kernel. Either way, `build-packages` adds the built packages to `OUT_PKGS/repo/smartroom.db` and records `omarchy_mac_pkgs_commit` in `OUT_PKGS/SOURCE`.

## 3. Re-syncing with upstream

1. **Packaging repo (`omarchy-mac-pkgs`)**:
   - Run `smartroom/sync-upstream.sh` to fast-forward the `main` mirror to `omacom/omarchy-mac-pkgs` and see what `smartroom/edge` lacks; `--merge` merges it into a local `sync/upstream-<date>` branch to test and review.
   - Diff upstream `omacom/omarchy-pkgs` `pkgbuilds/linux-aurora` against `smartroom/pkgbuilds/linux-aurora` (`PKGBUILD`, `config`, `configure.sh`, `validate-config.py`, `rust-toolchain.toml`).
2. **Kernel (`smartroomtesting/linux`)**:
   - Fetch the new `omacom/linux-aurora` release tag, cherry-pick only the remaining unmerged commits (`aurora-silicon/linux#6698`, `#6686`, `#6851`), dropping any commit whose upstream PR has landed.
   - Re-verify `t6021-j475c.dtb`, push the new branch, update `_commit` and `_aurorarel` in `smartroom/pkgbuilds/linux-aurora/PKGBUILD`, and run `smartroom/test/linux-aurora-pkg-test.sh`.

## 4. Getting into a pinned release

1. All carried commits (`_commit` in `linux-aurora` PKGBUILD and SHA-256 pins in `smartroom/room/prebuilt.sha256`) are committed to `smartroomtesting/omarchy-mac-pkgs` and `smartroomtesting/omarchy-mac-installer` before building a release candidate.
2. Build or copy signed packages into `OUT_PKGS` via `smartroom/build-packages OUT_PKGS <commit>`.
3. Build the release image with pinned channel inputs (`image-builder/bin/mac-image-inputs resolve` or an existing pinned inputs file) rather than floating channel tips:
   ```sh
   smartroom/build-image --inputs INPUTS --recovery-app REC --cache CACHE \
     --packages OUT_PKGS --firmware <pinned-fw-commit> --keys AUTHORIZED_KEYS OUT_IMG
   ```
   `build-image` records `installer_fork`, `firmware_git`, `omarchy_mac_pkgs_commit`, and the active bootloader into `/usr/share/smartroom/build-info` inside the image.
4. Run `sudo smartroom/desk-check OUT_IMG/*.zip WORKDIR` and `bash smartroom/test/all` in `omarchy-mac-installer`; every check (kernel release, `smartroom-kernel-commit`, GPU/Mesa driver match, `dcpext2`/`dcpext3` DT wiring, AVE encoders/DMA blocks, SMC sensors, Limine zero-touch boot, Recovery branding) must pass before promoting the release.
