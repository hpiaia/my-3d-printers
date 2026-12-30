# Working on these printers

This repository is the single source of truth for the printers: configuration, calibration, modelling, slicing and printing. Read [README.md](README.md) for the overview, [docs/profiles.md](docs/profiles.md) for the current values of each printer and filament, and [docs/calibration.md](docs/calibration.md) for the test log. Before modelling a part, read [models/README.md](models/README.md); before slicing or printing, read [docs/printing.md](docs/printing.md). **Update the calibration doc after every step, and profiles.md when a value or its status changes.** When the owner asks to remember something, write it in this repository, not in the assistant's private memory. Everything in this repository is written in English. The repository is public: keep IP addresses, local paths and personal data in `CLAUDE.local.md`, which is not committed.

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
- No manual backup of `printer.cfg` is needed for routine saves (mesh, PID, Z offset): `SAVE_CONFIG` keeps its own dated copy. Run `scripts/pull-configs.sh` afterwards.
- Never restart Klipper or the host during a print.

## Models, slicing and printing
- Model with the ClassCAD MCP, slice with `scripts/slice.py`, send with `scripts/send-to-printer.py`. Do not build slicer profiles by hand: fix the ones in `slicer/`, then run `scripts/orca-profiles.py --install` with OrcaSlicer closed.
- "Slice and send" means upload only. Use `--start` only after the owner says yes to that print.
- Everything in `models/` except its README is ignored by Git. Never force-add models or G-code. New knowledge goes in the docs, not in `models/<part>/`.
- When a print teaches something (a fit, a temperature, a speed), update the profile or the guide, not only the calibration log.

## Printing on the S1
- It has a textured PEI sheet since 2026-12-29, which needs the nozzle **lower** than the previous sheet. A larger `z_offset` lowers the nozzle. If the sheet is swapped, redo the mesh and the Z offset.
- PETG needs a slow, hot first layer on it, skirt included. The `s1 petg` profiles already do this; the stock skirt is too fast.
- PLA prints lower than PETG on it, so it has its own machine preset, `Ender-3 S1 PLA`. Do not set a Klipper offset for it.
- If PETG comes loose and balls up on the nozzle, suspect a nozzle that is too high before one that is too low.
- Always embed a thumbnail in generated G-code before uploading it. `scripts/slice.py` does it; for other files use `scripts/add-thumbnail.py part.gcode image.png`. The OrcaSlicer command line does not write them.

## Tips
- For slow commands (PID, homing, heating) use ports **7125/7126**. On 80/8001/8002 nginx cuts the request at 60 s, but the command **keeps running** on the printer.
  `curl -X POST -H 'Content-Type: application/json' -d '{"script":"G28"}' http://ender.local:7125/printer/gcode/script`
- Console output: `/server/gcode_store?count=50`. Temperatures: `/server/temperature_store`.
