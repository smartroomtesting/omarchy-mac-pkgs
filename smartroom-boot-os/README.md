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

`smartroom-room-mode` runs at firmware start (before `smartroom-controller`,
retrying up to 45 s while Ethernet/DHCP/DNS come up because Studio images mask
`NetworkManager-wait-online`) and when the Room Controller is told to apply a
change. It reads the room's mode from `GET /api/rooms/<id>/config` (`serverUrl`
and `roomId` in `/opt/smartroom/config/room-controller.json`, falling back to
`/etc/smartroom/server-url` and the room's hostname). `zoom-rooms` runs
`smartroom-boot-os macos --once`, records the trip only after NVRAM is verified,
and reboots. `smartroom` stays. The last mode is kept at
`/var/lib/smartroom/room-mode.json`, so a start during a real server outage
still acts. After 3 trips to macOS within an hour it stays and writes
`/var/lib/smartroom/room-mode-alert.json`; the Room Controller reports that, and
ops shows it. A test unit stays put.

Tests: `test/all` (simulated `aurora-bless` and a simulated server; no root, no Mac).
