# Working on these printers

Read [README.md](README.md) for the overview and [docs/calibration.md](docs/calibration.md) for the current state. **Update the calibration doc after every step.** Everything in this repository is written in English. The repository is public: keep IP addresses, local paths and personal data in `CLAUDE.local.md`, which is not committed.

## Host
- RK322x TV box (`rk322x-box`, 32-bit ARM, 1 GB RAM), Armbian Debian 13 minimal on SD card, wired network. The internal eMMC returns read errors and is not used.
- Access: `ssh root@ender.local`, by key. Klipper and Moonraker run as user `ender`, which has no password set.
- `linux-image`, `linux-dtb` and `linux-u-boot` are on `apt-mark hold`. Do not release them without asking: an upgrade left the previous install unable to boot.
- System updates through Mainsail are disabled on purpose. Use `apt` over SSH.
- Normal CPU temperature: 74 °C idle, 80 °C under load. Throttling starts at 90 °C.

## Printers
- On the host: `/home/ender/printer_<instance>_data/{config,logs,gcodes}`, services `klipper-<instance>` and `moonraker-<instance>`.
- **Do not swap the USB cables.** Each printer is identified by its physical port: S1 `platform-300a0000...`, V2 `platform-30120000...`.
- The S1 only shows up on USB with its power supply on. The V2 board powers up from USB alone, but motors and heaters do not work.
- If the S1 is turned on after the host, its Klipper has given up connecting. Send `FIRMWARE_RESTART`.
- MCU firmware is older (S1 v0.13.0-253, V2 v0.13.0-433) and works with host v0.14.0-20. Nothing was reflashed.

## Safety
- Before heating or moving anything, confirm with the user that they are next to the printer and that it is clear.
- Any script that heats must turn the heaters off on exit, errors included (`trap ... EXIT`).
- Back up `printer.cfg` on the host before editing it. Run `scripts/pull-configs.sh` afterwards.
- Never restart Klipper or the host during a print.

## Tips
- For slow commands (PID, homing, heating) use ports **7125/7126**. On 80/8001/8002 nginx cuts the request at 60 s, but the command **keeps running** on the printer.
  `curl -X POST -H 'Content-Type: application/json' -d '{"script":"G28"}' http://ender.local:7125/printer/gcode/script`
- Console output: `/server/gcode_store?count=50`. Temperatures: `/server/temperature_store`.
