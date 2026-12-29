# Slicing and printing

From an STL to a print. To make the STL, see [models/README.md](../models/README.md).

```bash
scripts/status.sh                                             # what both printers are doing
scripts/slice.py s1 petg models/knob/knob.stl knob.png        # slice, check, add the thumbnail
scripts/send-to-printer.py s1 models/knob/knob-s1-petg.gcode  # upload only
scripts/send-to-printer.py s1 models/knob/knob-s1-petg.gcode --start   # upload and print
```

## Rules
- **"Slice and send" means upload, not print.** Starting needs a clear yes from the owner for that print, such as "pode imprimir".
- Before starting, the owner confirms three things: they are next to the printer, the bed is clear, and which filament is loaded. After a failed print, the nozzle must be clean too.
- Every G-code has a thumbnail. The scripts enforce it.
- Tell the owner the time, the weight, the temperatures and what to look for in the first layer. Nobody watches the print remotely.
- Do not send anything to a printer that is printing, except live Z changes the owner asks for.
- If a print fails, find out what happened before changing settings, and change one thing at a time.

## 1. Slice
`scripts/slice.py` runs the OrcaSlicer command line with the profiles in [`slicer/`](../slicer). It needs OrcaSlicer (tested with 2.5.5), opened at least once, and ImageMagick.

| Command | Machine | Filament | Process | State |
|---|---|---|---|---|
| `s1 petg` | Ender-3 S1 | PETG S1 textured PEI | 0.20mm S1 PETG textured PEI | First layer confirmed on a narrow part |
| `s1 pla` | Ender-3 S1 | PLA | 0.20mm S1 | Not printed on the textured PEI sheet |
| `v2 petg` | Ender-3 V2 | PETG | 0.20mm V2 | V2 calibration not finished |
| `v2 pla` | Ender-3 V2 | PLA | 0.20mm V2 | V2 calibration not finished |

All use 0.2 mm layers, 3 walls, 15% infill, no brim and no support. Change a process setting for one part with `--set`, for example `--set wall_loops=5` for a part under load or `--set brim_type=outer_only`.

The script stops if OrcaSlicer fails or a preset or `--set` value did not reach the G-code. It prints the temperatures and warns if the start G-code does not load the bed mesh. **The V2 profile does not load it yet**: finish the V2 mesh first (see [calibration.md](calibration.md)).

It centres the part on the bed and does not rotate it. The bed type is always `High Temp Plate`, because the bed temperatures are set there, also for the PEI sheet.

### Profiles
- `machine/*.json`, `filament/PETG.json` and `filament/PLA.json` are copies of the owner's OrcaSlicer profiles (2026-12-29). `PETG S1 textured PEI` and the process profiles exist only here, not in the OrcaSlicer window.
- When a profile changes in the OrcaSlicer window, copy it from `~/.config/OrcaSlicer/user/<id>/` to `slicer/`. When a setting is proven by a print, change it here and note it in the calibration doc.
- The start G-code heats straight to the final temperature, by the owner's choice, with no 150 °C step.

## 2. Upload
`scripts/send-to-printer.py` refuses a file sliced for the other printer or without a thumbnail, then compares the uploaded file with the local one. Uploading does not move or heat anything.

From the OrcaSlicer window, use the hosts in the [README](../README.md#slicer-orcaslicer).

## 3. Print
`--start` also refuses if Klipper is not ready or a job is running. It cannot know whether the bed is clear: ask.

A file that is already uploaded can also be started from Mainsail.

## 4. First layer
Without cancelling the print, the height can be changed live, 0.02-0.03 mm at a time:

| What it looks like | Command |
|---|---|
| Round lines, gaps, coming loose: too high | `SET_GCODE_OFFSET Z_ADJUST=-0.02 MOVE=1` |
| Almost transparent, scraping, extruder clicking: too low | `SET_GCODE_OFFSET Z_ADJUST=0.02 MOVE=1` |
| One small bad spot, the rest is good | Probably dirt or grease there: clean the bed |

To keep the change, after the print: `Z_OFFSET_APPLY_PROBE`, then `SAVE_CONFIG`. `SAVE_CONFIG` restarts Klipper and turns the heaters off, so heat again if needed. Then run `scripts/pull-configs.sh` and update the calibration doc.

Klipper turns the heaters off after 10 minutes without a command. Let the bed cool before removing PETG.
