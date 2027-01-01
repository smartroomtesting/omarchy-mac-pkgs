# SmartRoom carry on omarchy-mac-pkgs

Rooms build from `smartroom/edge`. The Room Controller on an installed room
is `/opt/smartroom/room-controller` (`smartroom-controller.service`).
`smartroom/main` is not the line rooms build from.

`smartroom/edge` (this branch) is our only active SmartRoom line on this fork:
upstream omacom `main` (`15d39e3`, synced 2026-12-17) plus the SmartRoom
carry below and the edge boot packages. The older
`smartroom/main` branch is retired.

`omarchy-apple-silicon-boot-check` already accepts `aura` as the bootloader
for `linux-aurora` (it refuses a root that has both `aura` and
`m1n1-aurora`). No change to that check was required for `aura`. The edge image
carries `aura` from `smartroom/pkgbuilds/aura` (smartroomtesting/aura
`smartroom/aura-1.0.0b21.r69`: upstream Omarchy edge `aura-1.0.0b21.r69-1`
(`7cbf02da6af806959ec9d7236feaa0a1dfa5e4d4`) plus upstream
`aurora-silicon/aura#995` (`72fa0727f44c0bcd7cc9f4f0c740758dac5da603`) so T602x
SIO protocol-9 firmware receives protocol-9 boot tables in the 1 TiB window and
does not crash on DisplayPort/HDMI audio, packaged as
`1.0.0b21.r69.g8785b07e.sredge1-1`, commit
`658d4ccf994eab39272cf6c64fbedd3d21dc33ca`). The edge image
installs `linux-aurora` 7.3 from `smartroom/pkgbuilds/linux-aurora`
(smartroomtesting/linux `smartroom/aurora-7.3.0-18`: upstream
`omacom/linux-aurora` tag `aurora-7.3.0-18`
(`18caeca808316c32f1d53c90d917a5cb3a557261`) plus thirteen carried commits:
three Mac Studio (M2 Max, J475c) device-tree commits (`dcpext2`/`dcpext3`
rear USB-C display wiring, `aurora-silicon/linux#6698`, SMC sensors + `mTPL`,
`aurora-silicon/linux#6686`, and `dpaudio3`/`dpaudio4` audio wiring for
`dcpext2`/`dcpext3`), Apple AVE sysfs usage counters
(`aurora-silicon/linux#6851`), the `apple-dcp` fix keeping dropped Type-C
sink recovery active across CRTC poweroff (Fixes `2668e025c932`), two
`apple-dcp` fixed HDMI recovery commits (preventing `hdmi_crtc_off` standby
hold on disconnected or mode-less outputs, Fixes `1ec5949923ba`, and bounded
re-probe recovery when a slow-waking fixed HDMI sink reports connected with
zero valid modes), and six `apple-dcp`/`tipd` Type-C multi-display wake
recovery commits (keeping routed direct Type-C ports on their owner CRTC and
guarding unstable follow swaps, unwinding `dcp_dptx_park()` error state and
reconnecting restored follow routes, recovering DCP 12.3/13.5 Type-C pipelines
after route-enable failure or link fault, fixing legacy DCP EDID retry /
`late_notify` re-arm / AV-rebind EDID wipe, forwarding repeated CD321x sticky
`IRQ_HPD` attentions to the fabric mux, and binding unmatched `DPDEV_ENDPOINT`
services on DCP 12.3/13.5 with reusable slots), packaged as
`7.3.0.aurora18.sredge6-1`, commit
`ad2641f1ce98031d5e9117ffce430c4434d5e0ae`). The commit is named once as
`_commit` at the top of each PKGBUILD and signed into the SmartRoom repo in
place of the channel packages. See [smartroom/docs/carried-packages.md](smartroom/docs/carried-packages.md)
for the maintained build, re-sync, upstream PR tracking, and release-pinning
process for every carried package.

The 7.3 kernel's GPU driver is named `aurora`. Omarchy's edge channel now
publishes `mesa-aurora` and `vulkan-aurora` (`1:26.3.0_devel.20261208` and
newer, from `omacom/omarchy-pkgs#3025`) which open `aurora` and still accept
`asahi`, so our carried `mesa-aurora` PKGBUILD has been dropped and images take
both directly from the edge channel.

### What an edge room runs that only we maintain

Each row is a full build of ours that the edge image installs from the signed
SmartRoom repo instead of the channel's package. The recipe is in this repo,
so every one can be rebuilt; the commit each builds is `_commit` in its
PKGBUILD.

| Package | Source we build | Why not the channel's | Drop when |
| --- | --- | --- | --- |
| `aura` | smartroomtesting/aura `smartroom/aura-1.0.0b21.r69` `658d4ccf` (`smartroom/pkgbuilds/aura`) | Upstream Omarchy edge `aura 1.0.0b21.r69.g8785b07e-1` (`7cbf02da`) lacks `aurora-silicon/aura#995` (T602x protocol-9 SIO boot tables in the 1 TiB high window), crashing SIO on first DisplayPort/HDMI audio `dmaengine_slave_config` | `aurora-silicon/aura#995` lands in an Omarchy edge `aura` release |
| `linux-aurora` 7.3 | smartroomtesting/linux `smartroom/aurora-7.3.0-18` `ad2641f1` (`smartroom/pkgbuilds/linux-aurora`) | Upstream `omacom/linux-aurora` `aurora-7.3.0-18` (`18caeca8`) lacks our three J475c `t6021-j475c.dts` commits (`dcpext2`/`dcpext3` rear USB-C displays, SMC sensors + `mTPL`, and `dpaudio3`/`dpaudio4` audio wiring for `dcpext2`/`dcpext3`), Apple AVE sysfs usage counters (`busy_ns`, `active_sessions`, `frames`), the `apple-dcp` dropped Type-C sink CRTC poweroff recovery fix, the two `apple-dcp` fixed HDMI standby-hold and zero-modes hotplug recovery fixes, and six `apple-dcp`/`tipd` Type-C multi-display wake, route-recovery, legacy EDID, sticky `IRQ_HPD`, and AFK `DPDEV_ENDPOINT` fixes | `aurora-silicon/linux#6698`, `#6686`, `#6851`, J475c `dpaudio3`/`dpaudio4`, the `apple-dcp` dropped Type-C sink fix, the two `apple-dcp` fixed HDMI recovery fixes, and the six `apple-dcp`/`tipd` Type-C wake recovery fixes all land in an `omacom/linux-aurora` release |
| `chromium-smartroom` 159.0.8154.112 | Omarchy stable Chromium plus `sr-0001`..`sr-0017` (and verified upstream Graphite/Canvas2D/color PRs), Debian Bullseye arm64 sysroot, bundled libraries (`smartroom/pkgbuilds/chromium-smartroom`; `BUILT` names the package the image pins) | Omarchy's Chromium has no direct V4L2 decode and encode for AVD and AVE | Omarchy's Chromium carries V4L2 decode and encode for AVD/AVE (the `sr-0001`..`sr-0007` changes are prepared for Chromium main) |
| `v4l2loopback-aurora` | Upstream v4l2loopback `v0.15.4` against our `linux-aurora-headers` with LLVM 20 (`smartroom/pkgbuilds/v4l2loopback-aurora`) | A prebuilt module for exactly our kernel (the room's network camera, `/dev/video30`); rebuilt with every `linux-aurora` build | `omacom/omarchy-pkgs#5927` ships the upstream package for our `linux-aurora` release (once we drop the carried kernel) |

`chromium-smartroom` is a long compile (hours on a Studio), so the installer's
`smartroom/build-packages` copies the built file (`room/prebuilt.sha256`)
instead of building it. `smartroom/test/chromium-smartroom-recipe-test.sh`
fails when the recipe here is not the one that built that file
(`.BUILDINFO`'s `pkgbuild_sha256sum`), unless `BUILT` names the change as
`recipe_after_build` (a recipe change waiting for its build).

The recipe declares the shared libraries the package links (`_soname_depends`).
They are not a hand list: `soname-depends PACKAGE` reads the built package's ELF
NEEDED entries and keeps each soname a repository package provides (`NEEDED`
holds that record for the shipped build; the recipe test checks the PKGBUILD
list against it). makepkg turns each `libfoo.so` into the version the build
linked (for example `libgbm.so=1-64`), so pacman, and the image build with it,
refuse a package set whose provider ships another soname. Codec libraries stay
bundled in 159.0.8154.112, so `libsimdutf.so` is not a dependency. After each
build: run `soname-depends` on the new package, write `NEEDED`, update
`_soname_depends` if it changed, and drop `recipe_after_build` from `BUILT`
when the shipped package matches the recipe.

How each of these reaches a room: the installer's `smartroom/build-packages`
builds it from the `_commit` here (or `copy-prebuilt` copies the pinned
`chromium-smartroom` file), signed with the SmartRoom package key, into the
SmartRoom repo. A release build (`smartroom/build-image` without `--dev`)
records it, with its version and sha256, in that release's `PACKAGES` and
serves it from the release's signed `[smartroom-release]` repository. A room
takes a new build only when it switches to the release that contains it
(`smartroom-release-repo switch`); nothing pulls it from a live repository.

`smartroom-release` is the Studio and Mini update
and rollback tool built on aura's trial boot (`aura-try`); see `docs/smartroom-release.md` in
smartroomtesting/smartroomcontrollerfirmware, installed as its README. Its source, PKGBUILD recipe
(`packages/smartroom-release/PKGBUILD`), and unit tests live
canonically in that repository (`overlay/`, `packages/`, `test/smartroom-release/`);
`smartroom/test/smartroom-release-recipe-test.sh` ensures no duplicate copy returns here. It installs a
release's root and boot set beside the running one, boots it once under aura's 178 s
hardware watchdog, and keeps it only when the room proves healthy (Room Controller
connected, network up, no screen lost, five quiet minutes inside fifteen); otherwise aura
boots the previous set by itself.
The firmware's `test/smartroom-release/all` runs the whole path offline with a fake `btrfs` and a fake clock.
It also holds the root invariant, `smartroom-release check-root` (2026-11-24): the one rule for every root a room can boot (no system path a login id or the Room Controller user owns, root-owned system dirs and sudoers, `visudo -c`). `build-release` refuses to send or sign a root that fails it, `stage` refuses to arm one, and the trial's `health-run` rolls back a trial that fails it (`unsafe-root`). The firmware's image checks and integrity report and the installer's `desk-check` call this command; the package installs the firmware's `overlay/usr/bin/smartroom-release` unchanged, so the image and the package carry one file. `build-release --source-path` makes the Studio release from a built image (installer `smartroom/release-pack`).

#### smartroom-release: the process

- **What we carry and why.** One package recipe of ours, no upstream file touched. Nothing in
  Omarchy or Asahi trials a boot set under aura; this is how a Studio gets updates and an
  automatic rollback with no person. It rides only on `smartroom/edge`, because `aura`
  (the enrolled first stage and its `aura-try` marker) exists only on the edge line.
- **How to rebuild it reproducibly.** It is a Python script plus data files, `arch=any`, built
  from smartroomtesting/smartroomcontrollerfirmware at one commit by smartroomtesting/omarchy-mac-installer
  `smartroom/build-packages` (from firmware `packages/smartroom-release/PKGBUILD`), which sets
  `SMARTROOM_FIRMWARE_COMMIT` (`_commit`), `SMARTROOM_FIRMWARE_DATE` (`pkgver`, the commit date)
  and optionally `SMARTROOM_FIRMWARE_REPO` (default the GitHub repository). `prepare()` refuses a
  checkout at another commit; `check()` runs the firmware's `test/smartroom-release/all` (needs
  `python3`, `tar`, `zstd`, `gpg`, `visudo`). Change the tool, its tests or its README in the
  firmware, then move the pin; change only the recipe here.
- **How to re-sync.** There is no upstream. Three things outside it can move and are the
  reason to re-test: aura's `trial.rs` (marker format `armed\n<path>\n`, the `chosen/aurora,trial`
  property, the 10 s fall-back), omarchy-mac-boot's Limine entry layout (`limine.conf`'s kernel entry
  and its `LoaderEntryOneShot` behaviour through U-Boot's `ubootefi.var`), and the Room Controller's
  snapshot-helper contract (`fw/docs/smartroom-release.md`, "Room Controller contract"). After bumping `aura` or
  `omarchy-mac-boot`, run the firmware's `test/smartroom-release/all` and one hardware cycle
  (`fw/docs/update-rollback.md`: a good release, an unhealthy one, a bad UKI).
- **How it gets into a pinned release.** A release pins exact package versions:
  the image build records this package's file name and sha256 in the image's package list like
  any other SmartRoom package; `desk-check` asserts the binary, the health unit, the release
  keyring and the Room Controller pin. Releases themselves are signed with the SmartRoom
  package key (the public key is `/usr/share/smartroom/release-keyring.gpg`).
- **Disk drift and as-installed snapshots.** On stage: create a nested `.snapshots` under the new root and
  `pacman-key --add` + `--lsign-key` the release keyring into that root's gnupg so
  pacman stops asking to import it; precompile shipped SmartRoom Python
  (`compileall`) so runtime writes no `__pycache__`. On promote: finalize
  limine defaults, re-import the key, run `smartroom-integrity record`, then
  take a read-only snapper snapshot `release <id> as installed` as type=post
  paired with a throwaway pre (snapper rejects orphan posts; no cleanup
  algorithm; `EXCLUDE_SNAPSHOT_TYPES=post` skips the post UKI;
  `limine-snapper-remove` clears the pre's UKI). Also rewrite
  `ROOT_SUBVOLUME_PATH` / `ROOT_SNAPSHOTS_PATH` to the live `@r-<id>` so
  limine-snapper-sync keeps working after the first promote. Firmware side:
  `smartroomcontrollerfirmware` `docs/disk-drift.md`.
- **Outgoing drift archive and home snapshots.** On stage: if the outgoing root has
  drift, `smartroom-integrity archive-outgoing` writes
  `/var/lib/smartroom/drift-archive/<old>-<time>/` (last 5; never blocks;
  never re-applies). Pending unacknowledged hand changes in
  `/var/lib/smartroom/integrity/hand-changes-pending.json` hold an update
  (`hand-changes`, failing closed on corrupt JSON). On promote: also take a
  home as-installed snapper snapshot (`-c home`, nested `/home/.snapshots` on
  `@home` so it survives root replace). Home runtime IGNORE list and layout
  extras: see `docs/disk-drift.md`.
- **ESP budget.** The ESP holds only the configured boot set and one
  fallback (previous, or trial while a trial is staged). Kept-release UKI and
  stage2 copies live on btrfs at `/var/lib/smartroom/boot-store/<id>/` with
  sha256 in `meta.json`; `rollback` / `restore` / `smartroom-rollback to`
  copy them back to the ESP trial slots. Stage computes the worst-case bytes
  promote will need, offloads the legacy ESP `smartroom-release/uki` store
  first, and refuses with `esp-full` in status JSON when it still does not
  fit. Promote failure is recovered to a bootable release (`promote-failed`).
  `smartroom-release esp-migrate` cleans rooms that still have the old ESP
  store or legacy `esp-hold` park files.

`user4k.patch` was dropped on 2026-12-17 after upstream merged Aurora `user4k=on`
into `omarchy-mac-boot/setup/grub-console.sh` (omacom/omarchy-mac-pkgs#46 / #243).
The Limine boot test reports an Asahi kernel for the one console-leaf call
that has no boot-update environment; Aurora's `user4k=on` cases live in
`omarchy-mac-boot/test/apple-grub-console-test.sh` and the `panic=10` check
stays in `omarchy-mac-boot/test/headless-device-wait-test.sh`.
`smartroom/pkgbuilds/omarchy-mac-boot/recipe-test.sh` verifies the recipe carries
no local patch, depends on `aurora-scripts>=20260127.1` and
`smartroom-omarchy-helpers`, and passes both console tests directly.

`omarchy-apple-silicon-boot-check` still requires a blake2 hash on a Limine
entry. It skips that compare only when the last `ENABLE_VERIFICATION` is
`no` (packaged conf, then drop-ins, then `/etc/default/limine`) and the path
is exactly `boot():/EFI/Linux/omarchy_<kernel>.efi`. SmartRoom's drop-in is
what sets `no`. The UKI must still exist and carry the installed kernel, and
a hash that is present is still compared. An entry with no hash and no `no`
still fails.

Rooms run no desktop, so the only changes to Omarchy's boot logic are what a
headless room needs; everything else is kept unchanged from upstream `main`
(mirrored here as `main`, fast-forward only).

## Base

| | |
| --- | --- |
| Base commit | `15d39e346bbdcaee07451f2d30286c1899afb2e3` (omacom/omarchy-mac-pkgs main, "omarchy-mac: default M1 Pro MacBooks to s2idle so deep sleep can't reset them (#329)") |
| Last sync | 2026-12-17 (from `95b0dd9`, 154 commits: upstream merged Aurora `user4k=on` (#46/#243) so our carried `user4k.patch` was dropped; `KERNEL_CMDLINE[default]+=` in Limine cmdline (#44); `aurora-scripts` and dropped `asahi-alarm-keyring` in `omarchy-mac-boot` recipe; `wait_vendor_firmware` in first boot; encrypted root `tries=0`; M4/M5 display gate, ctxr, and Touch ID; `omarchy-mac` 0.2.14). Sync at least once a month and whenever omacom touches a file this carry patches. |
| Upstream recipe alignment | `smartroom/pkgbuilds/omarchy-mac-boot/PKGBUILD` tracks omacom/omarchy-pkgs `pkgbuilds/omarchy-mac-boot` (`20261213-1`): `aurora-scripts>=20260127.1`, no `asahi-alarm-keyring`, `checkdepends=('dtc' 'nodejs')`, and no local `user4k.patch`. |

## Carried patches

| # | What | Why | Upstream PR candidate? | Drop when |
| --- | --- | --- | --- | --- |
| 1 | `CARRY.md`, `smartroom/sync-upstream.sh` | This file and the sync script | No (ours) | Never |
| 2 | `omarchy-mac-boot/setup/limine-boot.sh`: keep a `TARGET_OS_NAME` the image (or an admin) already set in `/etc/default/limine`, default `Omarchy`; key the menu entry by that name. `test/apple-limine-boot-test.sh`, `test/apple-grub-console-test.sh`, `test/mac-limine-cmdline-test.sh`: the image's checksum drop-in and `panic=10` survive that first-boot rewrite | The Limine entry must say "SmartRoom Firmware"; without this, first boot's setup-boot rewrites it to "Omarchy". The same rewrite keeps only `TARGET_OS_NAME`, so `ENABLE_VERIFICATION=no` has to live in a drop-in the leaf does not touch (`/etc/limine-entry-tool.d/`, loaded after `/etc/limine-entry-tool.conf`'s `yes` and before `/etc/default/limine`). `panic=10` is a word of `GRUB_CMDLINE_LINUX_DEFAULT`: the console leaf does not rewrite that line, and `omarchy-mac-limine-cmdline` copies it onto the UKI line. The leaf's own test runs both scripts on that built configuration and checks the drop-in still wins (the menu gets no checksum; without the drop-in the packaged `yes` puts one on) and that `panic=10` is on the derived UKI line | No (SmartRoom kiosk/rebrand) | omacom adds a way to name the entry |
| 3 | `omarchy-mac-boot/.../omarchy-mac-first-boot`: a headless image (`/etc/omarchy-mac-boot/headless`) stages no owner provisioning, enables no display manager and never takes tty1 on a failure (the unit fails; the next boot retries); also populates the `smartroom` keyring when `/usr/share/pacman/keyrings/smartroom.gpg` ships (`test/mac-first-boot-test.sh`) | Rooms have no person and no display; stock first boot hard-fails without the runtime's owner provisioning and otherwise waits on tty1 forever; release images sign packages with the SmartRoom key | No (SmartRoom kiosk/rebrand) | omacom ships its own headless first boot |
| 4 | `smartroom-omarchy-helpers/`: a tiny package of the omacom/omarchy runtime files the boot package, the image builder and first boot read, **copied unchanged** (tag in `SOURCE`, list in `FILES`, `sync-from-runtime` to refresh) | Lets `omarchy-mac-boot` drop its `omarchy` dependency (the full desktop) without reimplementing anything. One omarchy-settings file is deliberately left out: the mkinitcpio HOOKS baseline `00-omarchy-hooks.conf`, which names `plymouth` on a Mac; without it mkinitcpio's default plus omarchy-mac-boot's 90-95 drop-ins give Omarchy's exact hook list minus `plymouth` (checked on the stock image) | No (ours) | omacom splits these helpers out of `omarchy` themselves |
| 5 | `smartroom/pkgbuilds/`: the omacom/omarchy-pkgs recipe for `omarchy-mac-boot`, unchanged except source (this fork), `depends` (`smartroom-omarchy-helpers` + `sudo` instead of `omarchy`, with upstream `aurora-scripts>=20260127.1` and no `asahi-alarm-keyring`) and pkgver/_commit from the build; and the helpers' recipe | omacom builds its packages in omarchy-pkgs from omacom main; ours build from this fork | No (ours) | Never |
| 6 | `smartroom-boot-os/` and its recipe: `smartroom-boot-os macos\|firmware [--once] [--reboot]` for Apple Silicon (`aurora-bless`) | Zoom-room Apple Silicon Macs switch between SmartRoom Firmware and macOS (Zoom Rooms) from Linux with no macOS password using `aurora-bless` (`boot-volume` / `alt-boot-volume`). Intel T2 Mac mini (`efibootmgr` + `efivarfs`) lives in `smartroomtesting/smartroomcontrollerfirmware` under `mini-install/` | No (ours) | Never |
| 7 | `omarchy-mac-boot/setup/grub-console.sh`: on a headless (`/etc/omarchy-mac-boot/headless`), unencrypted image the root-device wait is `x-systemd.device-timeout=60`, not `0` (an older endless value is replaced); an encrypted image or a Mac that is not headless keeps `0`. `test/headless-device-wait-test.sh` covers the headless wait and `panic=10` surviving Aurora `user4k=on` | A room with a missing or unreadable root disk waited for ever in the initramfs with no screen; after 60 s systemd reaches the emergency target, which the room's initrd hook turns into a reboot | Maybe: "finite root wait for images with nobody to unlock" | omacom takes it |
| 8 | `smartroom/test/smartroom-release-recipe-test.sh` (source, recipe, and tests canonical in smartroomtesting/smartroomcontrollerfirmware): guard ensuring no duplicate `smartroom-release` copy returns to this fork | Parity: one update tool on both lines; recipe lives with source in firmware | No (ours) | Never |
| 9 | Fork workflows & lints: `.github/workflows/` (inherited upstream workflows `workflow_dispatch`-only, plus `check.yml`, `smartroom-ci.yml`, `build-heavy-packages.yml`, and PR gate workflows `check-tests.yml` / `check-tests-required.yml`), `bin/test-ci.sh`, `test/workflows.sh`, `legacy-aliases.txt` (read by `smartroom/test/legacy_names_lint.py`), `ai-attribution-allow.txt`, and SmartRoom headers in `README.md` and `AGENTS.md` | Keep inherited upstream workflows manual and guard SmartRoom naming, attribution, and workflow policy | No (ours) | Never |
| 10 | `omarchy-mac-boot/bin/omarchy-apple-silicon-boot-check`: allow an unhashed Limine UKI path only when the last `ENABLE_VERIFICATION` (packaged conf, drop-ins, `/etc/default/limine`) is `no` and the path is `boot():/EFI/Linux/omarchy_<kernel>.efi`, plus `test/apple-silicon-boot-check-test.sh` (including a `blkid` stub so encrypted Linux hosts do not leak `/dev/mapper/root`) | SmartRoom rooms disable Limine file checksums via drop-in so a room never stops at a Limine key prompt | No (SmartRoom zero-touch boot) | omacom adds an unhashed Limine check mode |

Nothing else differs from omacom (#6, #7, #8, #9, and #10 are our additions beside theirs). In particular the initramfs, in-place
encryption (still switchable: `omarchy/install.conf` on the ESP, `encrypt=1`),
vendor firmware, Limine activation, snapshots and factory reset are
upstream's code.

### Why patch the boot package instead of installing `omarchy` and turning things off

Final model (2026-11-17): rooms never run `omarchy-update`; they take
our own fixed releases. So "an Omarchy update re-enables sddm" is not a risk,
and the deciding question is what keeps this fork easy to sync. Dropping one
dependency and adding a package of unchanged copies touches no upstream file
but the recipe; installing `omarchy` would put the whole desktop (hyprland
session, quickshell, uwsm, sddm, plymouth, owner provisioning, its
`omarchy-apply-system` defaults) on every room, and each would need its own
"turn it off" patch, all of which move with every Omarchy release.

## Branches

- `main`: an exact mirror of omacom's `main`. Fast-forward only, never commit to it.
- `smartroom/edge`: `main` + the carry above. Syncs with upstream by a reviewed `--no-ff` merge (never rebased or force-pushed).

## Syncing with upstream

```sh
smartroom/sync-upstream.sh          # fast-forward main, show how far behind smartroom/edge is
smartroom/sync-upstream.sh --merge  # merge upstream main into a local sync/upstream-<date> branch from smartroom/edge
```

After a sync: update "Base commit" and "Last sync" above, run `bin/test-ci.sh`
(in an Arch Linux environment) and
`OMARCHY_TEST_RUNTIME=<omarchy checkout at the tag in smartroom-omarchy-helpers/SOURCE> smartroom-omarchy-helpers/test/all`;
when omacom/omarchy-pkgs moves its `omarchy-mac-boot` recipe, diff it against
`smartroom/pkgbuilds/omarchy-mac-boot/PKGBUILD`; when the channel moves
to a new Omarchy release, run `smartroom-omarchy-helpers/sync-from-runtime`.
Then rebuild with `smartroomtesting/omarchy-mac-installer` `smartroom/build-packages`.

Inherited upstream workflows under `.github/workflows/` are `workflow_dispatch`-only
and use no secrets (enforced by `test/workflows.sh`), alongside `check.yml`,
`smartroom-ci.yml`, `build-heavy-packages.yml`, and the PR test/gate workflows
below. `.github/workflows/check-tests.yml` (workflow
`tests`) runs `bin/test-ci.sh` on a pull request's head commit when a maintainer
adds the `run-tests` label (the label comes off again, so adding it after the
next push runs them again), or by hand for a pull request number or a ref.
`.github/workflows/check-tests-required.yml` adds the check `tests-required`,
which passes only when `tests` passed on the pull request's current head
commit. Require `tests-required` in branch protection, not `tests`: a `tests`
job skipped for another label counts as passing there. The tests run on
`ubuntu-latest`, which gets `device-tree-compiler`, `pacman-package-manager`, `lua5.4`, and an en_US.UTF-8 locale
from apt and `sh` as bash, as on Arch. To use the SmartRoom build runners, register them with this
repository (or share them with it through an organization runner group), then
set the repository variable `CI_RUNS_ON` to `["self-hosted","linux","smartroom-build"]`.
Only a pull request from this repository gets them; a fork's pull request and
every run by hand stay on `ubuntu-latest`. A pull request runs the workflow
files of its own branch, so a fork could edit them to ask for any runner this
repository has: before registering runners here, require approval for every
outside contributor's workflow run (Settings, Actions, General) and have the
runner refuse a fork's job itself. `.github/workflows/smartroom-ci.yml`
runs every package's `test/all` (including `smartroom-boot-os`), `test/workflows.sh`,
and `smartroom/test/all` in upstream `tests.yml`'s pinned Arch container, comparing
`smartroom-omarchy-helpers` against `omacom/omarchy` at its `SOURCE` commit.
`.github/workflows/check.yml` dispatches `bin/test-ci.sh`.

`omarchy-mac-first-boot` also populates the `smartroom` keyring when the
image ships `/usr/share/pacman/keyrings/smartroom.gpg`: a SmartRoom release
image (`smartroomtesting/omarchy-mac-installer`) takes every package
from one repository signed with the SmartRoom package key, and each Mac's
first boot makes its keyring from that directory. Stock images ship no such
file and populate what they did before (`mac-first-boot-test.sh`,
`keyring-smartroom`).

## Rules

- Do not add AI-attribution, co-author, or assistant trailers, or AI tool
  credits, in code, docs, or commits (`smartroom/test/ai_attribution_lint.py`
  checks the tree).
- Upstream PRs go to the appropriate upstream repository (for example
  `omacom/omarchy-mac-pkgs` for Omarchy boot/package changes) after maintainer
  review.
