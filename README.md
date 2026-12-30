# my-3d-printers

Everything about my two 3D printers: Klipper configuration, calibration log, host setup, and how to model, slice and print parts. They are an **Ender 3 S1** and an **Ender 3 V2**, both driven by one RK322x TV box running Armbian.

| | Ender 3 S1 | Ender 3 V2 |
|---|---|---|
| Instance | `ender3s1` | `ender3v2` |
| Board | STM32F401 | STM32F103 |
| Moonraker API | `ender.local:7125` | `ender.local:7126` |
| Own Mainsail, for the slicer | `http://ender.local:8001` | `http://ender.local:8002` |

`http://ender.local` shows both printers in one Mainsail, with a printer selector.

## From idea to print
1. **Model** the part with the ClassCAD MCP: [models/README.md](models/README.md)
2. **Slice** it with the profiles in this repository: `scripts/slice.py s1 petg part.stl image.png`
3. **Send** it to the printer: `scripts/send-to-printer.py s1 part-s1-petg.gcode`, and add `--start` to print

Steps 2 and 3 are explained in [docs/printing.md](docs/printing.md).

## Layout
- [`CLAUDE.md`](CLAUDE.md) (also `AGENTS.md`): rules for AI agents working here
- [`configs/`](configs): copy of the live `printer.cfg` and `moonraker.conf` of each printer
- [`docs/printing.md`](docs/printing.md): slicing, uploading, printing and first layer
- [`docs/profiles.md`](docs/profiles.md): **current values by printer and filament**, what is confirmed and what is missing
- [`docs/calibration.md`](docs/calibration.md): calibration log, with every test and result
- [`docs/history.md`](docs/history.md): what happened and why
- [`models/`](models): how to model parts. The models themselves are not versioned.
- [`slicer/`](slicer): OrcaSlicer machine, filament and process profiles
- [`scripts/`](scripts): see below
- [`setup/`](setup): scripts used to install the host
- `.claude/`, `.codex/`: project settings that load the ClassCAD MCP

| Script | What it does |
|---|---|
| `status.sh` | Shows the state of both printers (read-only) |
| `slice.py` | Slices an STL and checks the G-code |
| `orca-profiles.py` | Compares `slicer/` with the OrcaSlicer window and, with `--install`, updates it |
| `add-thumbnail.py` | Puts an image in a G-code file; `slice.py` already does it |
| `send-to-printer.py` | Uploads a G-code file and, with `--start`, prints it |
| `pull-configs.sh` | Refreshes `configs/` from the host |
| `pid.sh` | Tunes the nozzle and bed PID |
| `screws-tilt.sh` | Heats the bed and measures the bed screws |
| `bed-mesh.sh` | Probes the bed mesh |
| `first-layer-test.py` | Generates the Z offset and X twist test prints |
| `ringing-tower.py` | Generates the input shaper test tower |

## Slicer (OrcaSlicer)
Which profiles to choose in the OrcaSlicer window is in [docs/profiles.md](docs/profiles.md#in-the-orcaslicer-window). Host type `Octo/Klipper`, host `ender.local:8001` (S1) or `ender.local:8002` (V2), no API key.

With host type `Moonraker`, the upload window asks for a storage. Choose `gcodes`: with `config` the file goes to the settings folder and printing fails with `Unable to open file`.

## Reinstalling the host
Flash Armbian (Debian 13 minimal), copy this repository to the box and run as root `setup/1-base.sh`, then `setup/2-instances/install.sh`. Check the USB ports in each `printer.cfg` before starting Klipper. The scripts were adjusted after the original install and have not been re-run since.

These configs match my own machines. Do not use them as they are on another printer.
