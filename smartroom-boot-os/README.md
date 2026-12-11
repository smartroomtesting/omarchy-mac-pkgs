# smartroom-boot-os

SmartRoom Firmware only (SmartRoom fork). Not an Omarchy package.

Switches an Apple Silicon room Mac between SmartRoom Firmware and macOS (which
runs Zoom Rooms) from Linux, with no macOS password:

```
sudo smartroom-boot-os macos --once --reboot   # macOS for one start, then back
sudo smartroom-boot-os macos                    # macOS from now on
sudo smartroom-boot-os firmware                 # SmartRoom Firmware from now on
sudo smartroom-boot-os status
```

A test unit (`/etc/smartroom/unit-role` says `test`) keeps macOS as its default start, so a hang or a bad test build lands where it can be repaired. There `firmware` needs `--once`, or `--force` for a test unit that must run the firmware (a server). A room's default is the firmware.

Thin wrapper around `aurora-bless` (`boot-volume` / `alt-boot-volume` NVRAM
variables). Intel T2 Mac mini (`Macmini8,1`, `efibootmgr` + `efivarfs`) lives
in `smartroomtesting/smartroomcontrollerfirmware` under `mini-install/`.

Going the other way (macOS to SmartRoom Firmware) is macOS's `bless` via
`smartroom/mac/smartroom-boot-os` in `smartroomtesting/omarchy-mac-installer`.

Tests: `test/all` (simulated `aurora-bless`; no root, no Mac).
