# Calibration

Filament: mostly PLA, sometimes PETG. No accelerometer. Slicer: OrcaSlicer.

## Ender 3 S1
- [x] Homing and BLTouch: `PROBE_ACCURACY` range 0.0047 mm (2026-12-27)
- [x] Z axis: `rotation_distance` 7.5 → **8**. A 100 mm move measured 106 mm; after the fix the check measurement matched.
  `z_offset` converted from 1.35 to 1.44; see the Z offset item for the current value.
- [x] Nozzle PID, 210 °C with fan: Kp 14.538, Ki 1.114, Kd 47.431 (was 23.561 / 1.208 / 114.859). Held 209.96–210.07 °C idle and 209.56–210.17 °C while extruding.
- [x] Bed PID, 60 °C: Kp 61.672, Ki 2.066, Kd 460.229 (was 71.867 / 1.536 / 840.843)
- [x] Extruder: `rotation_distance` 26.359 with `gear_ratio` 42:12 confirmed. 100 mm requested, exactly 100 mm used.
- [x] Bed screws, bed at 60 °C: four corners within 0.0475 mm, largest correction 3 "minutes" (1/20 turn). No screw was turned (2026-12-27). Re-measure with `scripts/screws-tilt.sh`.
- [x] Bed mesh, 5 × 5, bed at 60 °C for 5 min, with twist compensation, saved as `default` (2026-12-27). Redo with `scripts/bed-mesh.sh 7125 60 300`, then `SAVE_CONFIG`.
- [x] Z offset, **1.394**: by live adjustment (`SET_GCODE_OFFSET`) on a printed first layer, using `scripts/first-layer-test.py` (uploaded as `first-layer-s1.gcode`). No paper test, by choice.
  First print, no offset applied (2026-12-27): `z_offset` 1.44 is perfect front right, centre and rear right; front left and rear left are too low.
  The mesh was active in that print. The owner saw uneven squish before the reinstall too, so warm-up alone is unlikely; main suspect is X gantry twist (`[axis_twist_compensation]`).
  Mesh after a 5 min warm-up (not saved): within 0.045 mm of the saved one, mean change 0.01 mm. The left side read *lower*, which would make it tighter still, so warm-up is not the cause.
  Left side height test (`scripts/first-layer-test.py left`, X30–50): +0.03 and +0.06 mm too tight, +0.09 almost, **+0.12 perfect**.
  Added `[axis_twist_compensation]` with 0.165, 0.090, 0, 0, 0 mm at X10, 60, 110, 160, 210. Only X40 (0.12) was measured; the slope from there to the centre is an estimate.
  New mesh with the compensation: the left side came up as expected, but the whole mesh was also about 0.03 mm higher, because the homing height varies between runs.
  Added `zero_reference_position: 115.2, 113.5` (the homing point) so that shift no longer reaches the mesh. The saved mesh was shifted by -0.092 mm to match, and `z_offset` went from 1.44 to **1.394** to keep the nozzle height of the good prints (their mesh was 0.046 mm at that point).
  Confirmed with `verify-s1.gcode` (`scripts/first-layer-test.py verify`), seven squares across the bed: all good, including the estimated area at X75. Only the first lines of the front left square were slightly rough. Cause not checked: it is where the print starts, and also where the mesh varied most between runs.
- [ ] **Next:** S1 profile in OrcaSlicer. Edited (2026-12-27): `BED_MESH_PROFILE LOAD=default` after `G28`, host `ender.local:8001`. Still to do: open it in OrcaSlicer, check the G-code of a sliced file and print it.
- [ ] Input shaper, with a test tower
- [ ] Temperature, pressure advance, flow and retraction in OrcaSlicer. The old flow value may have compensated for the Z error.

## Ender 3 V2
- [x] Homing and BLTouch: `PROBE_ACCURACY` range 0.0075 mm (2026-12-27)
- [ ] Z axis: set to 8, the usual value; confirm by measuring
- [ ] Nozzle and bed PID
- [ ] Extruder: `rotation_distance` 31, looks already calibrated
- [ ] Bed screws, Z offset, mesh, input shaper and OrcaSlicer tuning
- [ ] OrcaSlicer profile: host changed from `ender.local`, which answers as the **S1**, to `ender.local:8002` (2026-12-27). Still to do, after the new mesh: load it in the start G-code.

## Last step: OrcaSlicer
Set up one profile per printer (see the README). The configs have no `START_PRINT` macro, so check that the start G-code does not call macros that do not exist.

The start G-code must load the mesh after `G28` (`BED_MESH_PROFILE LOAD=default`); Klipper does not load it by itself. None of the G-code files kept from the old install had a mesh command, so those prints probably ran without compensation.
