# Current values by printer and filament

The one place for the values in use now. How each was measured, and what failed, is in [calibration.md](calibration.md). When a value changes, update the profile in [`slicer/`](../slicer), this page and the calibration log, then run `scripts/orca-profiles.py --install`.

- ✅ **Confirmed**: gave a good result on a real part, or on a check print over the whole bed for heights.
- 🟡 **Provisional**: chosen from a test print, not confirmed on a real part yet.
- ⬜ **Not calibrated**: a stock or assumed value. It may work, but nobody has compared it with others.

Last review: 2026-12-30.

## By combination

| | S1 + PETG | S1 + PLA | V2 + PLA | V2 + PETG |
|---|---|---|---|---|
| **Command** | `slice.py s1 petg` | `slice.py s1 pla` | `slice.py v2 pla` | `slice.py v2 petg` |
| **Printer preset** | `Ender-3 S1` | `Ender-3 S1 PLA` | `Ender-3 V2` | `Ender-3 V2` |
| **Filament preset** | `PETG S1 textured PEI` | `PLA S1 textured PEI` | `PLA V2` | `PETG` (generic) |
| **Process preset** | `0.20mm S1 PETG textured PEI` | `0.20mm S1` | `0.20mm V2` | `0.20mm V2` |
| **Nozzle, first layer / rest** | ✅ 240 / 230 °C | ⬜ 210 / 210 °C | ⬜ 210 / 210 °C | ⬜ 230 / 230 °C |
| **Bed** | ✅ 70 °C | ⬜ 60 °C | ⬜ 60 °C | ⬜ 70 °C |
| **Nozzle height** | ✅ printer `z_offset` | ✅ 0.07 mm lower than PETG (centre only) | ✅ printer `z_offset` | ⬜ not checked |
| **Pressure advance** | 🟡 0.075 | 🟡 0.045 | 🟡 0.1375 | ⬜ none in the profile |
| **Retraction** | ⬜ 0.4 mm, 60 mm/s | ⬜ 0.4 mm, 60 mm/s | 🟡 1.5 mm, 30 mm/s | ⬜ same as V2 + PLA |
| **First layer walls / infill** | ✅ 15 / 20 mm/s | ⬜ 15 / 35 mm/s | ⬜ 15 / 20 mm/s | ⬜ 15 / 20 mm/s |
| **Skirt** | ✅ 15 mm/s | ⬜ 50 mm/s | none | none |
| **Flow** | ⬜ 1.00 | ⬜ 0.98 | ⬜ 0.98 | ⬜ 1.00 |

All use 0.2 mm layers, 3 walls, 15% infill, no brim and no support.

### S1 + PETG
- The switch cover (106 × 156 mm, 2026-12-29) is the reference: the owner reports a whole PETG part that came out 100% perfect, and it is the only large one finished that day. It used these temperatures, height, speeds and 0.4 mm retraction, but **no** pressure advance, so 0.075 is still unconfirmed on a part.
- 0.4 mm retraction was never compared with other values. Test lines at 0.8 mm were clean. Do not change it without asking the owner.

### S1 + PLA
- The 0.07 mm is the only difference between the `Ender-3 S1 PLA` and `Ender-3 S1` presets: `z_offset` -0.07 in OrcaSlicer, so the first layer prints at Z0.13. It is a machine setting there, which is why PLA has its own printer preset. It shifts the G-code only, so nothing stays in Klipper for the next PETG print.
- First layer perfect on a 20 mm cube in the centre. The edges were only checked on small squares at X40 and X140.
- **Pending:** corners, walls and size of that cube.

### V2 + PLA
- `z_offset` was confirmed with seven squares across the bed.
- 0.1375 is the middle of a range that looked the same (0.125 to 0.150), and high for a direct drive.
- 20 mm cube, 2026-12-30, from photos: even walls, no strings, no ripples near the corners. Two flaws with no known cause: a groove with small notches along the seam corner, which could be pressure advance or retraction, and one raised line around the cube at about 5.4 mm.
- Caliper: 20.00 mm tall, 20.1 mm in X, 19.9 mm in Y.
- **Pending:** the cause of the seam groove. Next print: `cube-pa-bands-v2-pla.gcode`, the same cube with five pressure advance values. Until then both values stay provisional.

### V2 + PETG
- **Not calibrated. Do not trust it for a real part.** The profile only holds generic values.
- It sets no pressure advance, so the printer keeps the 0.1375 measured with PLA.
- To do: first layer (height, temperatures, speed), pressure advance, retraction. Then create a `PETG V2` profile.

## By printer
These do not depend on the filament. The live values are in [`configs/`](../configs).

| | Ender 3 S1 | Ender 3 V2 |
|---|---|---|
| Build | Direct drive, textured PEI sheet since 2026-12-29 | Homemade direct drive, new bed since 2026-12-29 |
| `z_offset` in Klipper | ✅ 1.474 | ✅ 3.25 |
| X twist compensation | ✅ | ✅ |
| Bed mesh `default` | ✅ probed at 70 °C | ✅ probed at 60 °C |
| Extruder `rotation_distance` | ✅ 26.359, gear ratio 42:12 | 🟡 32.4, average of tests that differ by 2% |
| Z `rotation_distance` | ✅ 8 | ✅ 8, the cube measured 20.00 mm tall |
| Nozzle and bed PID | ✅ | ✅ nozzle; bed tuned on the old bed |
| Pressure advance in `printer.cfg` | none, set by the filament | 0.1375, replaced by the filament if it sets one |
| Input shaper | ⬜ | ⬜ |

## Still to calibrate
1. Finish the two PLA cubes. S1: corners, walls and size. V2: the seam groove and the raised line.
2. S1: look at the corners of the next PETG part, now with pressure advance 0.075.
3. S1 + PLA: retraction, and the first layer of a wide part.
4. V2 + PETG: everything.
5. Flow and temperature, for every combination.
6. Input shaper on both printers, and the uneven layers on the S1 walls.

## In the OrcaSlicer window
Choose the printer first, then the filament and the process from the table above.

- **S1: the printer preset depends on the filament.** `Ender-3 S1` is for PETG, `Ender-3 S1 PLA` for PLA. Same printer, same host.
- The calibrated S1 and V2 filaments and the S1 processes name their printer preset (`compatible_printers`), so OrcaSlicer should list them only with the right one.
- The generic `PETG` is only a placeholder for the V2. The generic `PLA` was removed on 2026-12-30: it set pressure advance to 0.02, wrong for both printers. The stock `Generic PLA` presets do not have our values either.
- Keep the bed type on `High Temp Plate`, also for the PEI sheet: the bed temperatures are set there.

`slicer/` is the source. `scripts/orca-profiles.py` shows what differs from the window, and `--install` backs up the OrcaSlicer profiles to `~/backup-orcaslicer/` and copies ours, with OrcaSlicer closed. It never deletes or renames a profile. To keep a change made in the window, copy it from `~/.config/OrcaSlicer/user/<id>/` to `slicer/` first, or the next install replaces it.

The profiles sync with the owner's OrcaSlicer account. From its source code (2.5.5), new files are uploaded on the next start and a local file is replaced only by a newer cloud copy. After the first start, run `scripts/orca-profiles.py` once to check that nothing was changed.
