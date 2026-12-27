# my-3d-printers

Klipper configuration, calibration log and setup scripts for two 3D printers, an **Ender 3 S1** and an **Ender 3 V2**, both driven by one RK322x TV box running Armbian.

| | Ender 3 S1 | Ender 3 V2 |
|---|---|---|
| Instance | `ender3s1` | `ender3v2` |
| Board | STM32F401 | STM32F103 |
| Moonraker API | `ender.local:7125` | `ender.local:7126` |
| Own Mainsail, for the slicer | `http://ender.local:8001` | `http://ender.local:8002` |

`http://ender.local` shows both printers in one Mainsail, with a printer selector.

## Layout
- [`configs/`](configs): copy of the live `printer.cfg` and `moonraker.conf` of each printer
- [`docs/calibration.md`](docs/calibration.md): calibration checklist, results and next steps
- [`docs/history.md`](docs/history.md): what happened and why
- [`scripts/`](scripts): `status.sh` shows both printers, `pull-configs.sh` refreshes `configs/`, `screws-tilt.sh` heats the bed and measures the bed screws, `bed-mesh.sh` probes the bed mesh, `first-layer-test.py` generates the Z offset test print
- [`setup/`](setup): scripts used to install the host

## Slicer (OrcaSlicer)
Use one printer profile per printer. Host type `Octo/Klipper`, host `ender.local:8001` (S1) or `ender.local:8002` (V2), no API key.

## Reinstalling the host
Flash Armbian (Debian 13 minimal), copy this repository to the box and run as root `setup/1-base.sh`, then `setup/2-instances/install.sh`. Check the USB ports in each `printer.cfg` before starting Klipper. The scripts were adjusted after the original install and have not been re-run since.

These configs match my own machines. Do not use them as they are on another printer.
