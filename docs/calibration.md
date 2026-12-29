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
- [x] Z offset, **1.394** (previous sheet; now 1.474, see the textured PEI item): by live adjustment (`SET_GCODE_OFFSET`) on a printed first layer, using `scripts/first-layer-test.py` (uploaded as `first-layer-s1.gcode`). No paper test, by choice.
  First print, no offset applied (2026-12-27): `z_offset` 1.44 is perfect front right, centre and rear right; front left and rear left are too low.
  The mesh was active in that print. The owner saw uneven squish before the reinstall too, so warm-up alone is unlikely; main suspect is X gantry twist (`[axis_twist_compensation]`).
  Mesh after a 5 min warm-up (not saved): within 0.045 mm of the saved one, mean change 0.01 mm. The left side read *lower*, which would make it tighter still, so warm-up is not the cause.
  Left side height test (`scripts/first-layer-test.py left`, X30–50): +0.03 and +0.06 mm too tight, +0.09 almost, **+0.12 perfect**.
  Added `[axis_twist_compensation]` with 0.165, 0.090, 0, 0, 0 mm at X10, 60, 110, 160, 210. Only X40 (0.12) was measured; the slope from there to the centre is an estimate.
  New mesh with the compensation: the left side came up as expected, but the whole mesh was also about 0.03 mm higher, because the homing height varies between runs.
  Added `zero_reference_position: 115.2, 113.5` (the homing point) so that shift no longer reaches the mesh. The saved mesh was shifted by -0.092 mm to match, and `z_offset` went from 1.44 to **1.394** to keep the nozzle height of the good prints (their mesh was 0.046 mm at that point).
  Confirmed with `verify-s1.gcode` (`scripts/first-layer-test.py verify`), seven squares across the bed: all good, including the estimated area at X75. Only the first lines of the front left square were slightly rough. Cause not checked: it is where the print starts, and also where the mesh varied most between runs.
- [x] S1 profile in OrcaSlicer (2026-12-27): `BED_MESH_PROFILE LOAD=default` after `G28`, host `ender.local:8001`. Sliced G-code checked, then printed from OrcaSlicer.
  First cube, PLA 210/60 °C, 0.2 mm layers, flow 0.98, pressure advance 0.02, finished without errors. From three photos: clean bottom, no obvious flared base, no obvious ringing. Seen: fine horizontal bands on the walls, small nubs on some top corners, visible lines on the top surface, a few strings. Causes not tested. Caliper: 19.96 mm tall, 19.88 mm on the sides (target 20); no axis was changed for this.
  The lack of ringing says little: the outer walls ran at only 40 mm/s and 500 mm/s².
- [ ] **Next:** input shaper, with a test tower (`scripts/ringing-tower.py`, uploaded as `ringing-tower-s1.gcode`, printed 2026-12-27 without errors).
  100 mm/s, 1500 to 5000 mm/s² in 5 mm steps. If the print is cancelled, the raised acceleration stays active until Klipper restarts.
  Ringing is faint even at 4000-5000 mm/s². A rough photo estimate on one wall, front or right not known, gives waves about 1.4-2.2 mm apart (45-70 Hz). Not precise enough to configure: measure with the caliper.
- [ ] Uneven layers on the walls, seen on the cube and on the tower. The tower has no infill, so infill is not the main cause. In the photos each line is even along the wall but differs from its neighbours. A marked line continues unchanged around all four sides, which points to the Z axis rather than extrusion (an indication, not proof). Next: inspect, clean and grease the Z screws, then reprint the same cube file to compare. The owner adjusted the eccentric nuts of the Z column carriages (2026-12-27): re-check the bed screws, mesh and first layer before printing anything else. Corners at 60 °C after that: front left 0.284, front right -0.033, rear right -0.048, rear left 0.246 mm. Range 0.33 mm, was 0.0475. The change is left to right (about 0.3 mm over 176 mm), so the X gantry has probably tilted, left side low. The owner then put the nuts back as they were and levelled the bed with its screws: corners within **0.015 mm** at 60 °C. Relative to each other the corners are within about 0.025 mm of the state the saved mesh was made in, so the same cube file was reprinted with that mesh. Result: walls unchanged, and the owner thinks the first layer is slightly high (not measured). The owner checked the hardware and found nothing wrong (2026-12-29). Klipper logs of 2026-12-27: one print stall in the whole day, so stalls do not explain it. Still open: filament or extrusion, Z axis, slicing.
  New mesh made by the owner on 2026-12-29 (bed 70 °C, nozzle 230 °C), saved as `default`. Against the previous saved mesh the right edge is 0.12-0.15 mm higher and the left up to 0.065 mm lower, so the previous mesh no longer fitted; the corner comparison above underestimated this. The owner reports no mechanical play (not re-checked today).
  First layer with this mesh, PETG 230/70 °C, `z_offset` 1.394 unchanged (`shaft-fit-test-s1-petg.gcode`, 2026-12-29): the owner reports it came out great. Only the centre of the bed was covered (about X100-120, Y83-137), so the edges, where the mesh changed most, are still unchecked.
- [x] Textured PEI sheet (2026-12-29), replacing the previous sheet. **`z_offset` 1.394 → 1.474**: the nozzle has to sit 0.08 mm lower than on the previous sheet (a larger `z_offset` lowers the nozzle).
  New mesh at 70 °C, saved as `default`: range 0.178 mm, highest at the front right (+0.147). Not redone at 80 °C.
  PETG first layer that works, reported perfect by the owner (`relief-gauge-s1-petg-pei.gcode`): nozzle 240 °C then 230 °C, bed 80 °C, skirt and walls 15 mm/s, infill 20 mm/s, 0.2 mm layers. The part is a narrow strip in the centre of the bed (X103-117, Y48-172); a wide part is still unchecked.
  Attempts, all PETG: at 230/70 °C with the skirt at 50 mm/s, 1.394 and 1.314 both balled up on the nozzle during the skirt. At 240/80 °C with the slow skirt, 1.414 held the skirt but not the start of the part, and 1.474 worked. Height, speed and temperature changed together between those two groups, so only the last step (1.414 → 1.474) is evidence for the height alone.
  Not explained: the owner first described the nozzle at 1.394 as almost scraping. Homing height may also vary: the 12:45 mesh read about 0.08 mm at the homing point, the 15:14 mesh about 0. If the first layer changes from print to print, check this first.
- [ ] Temperature, pressure advance, flow and retraction in OrcaSlicer. The old flow value may have compensated for the Z error.

## Ender 3 V2
Modified: homemade direct drive, with the extruder and its motor mounted right above the nozzle and no Bowden tube. Do not use stock V2 (Bowden) values for retraction, pressure advance or acceleration. Top clearance with the motor on the carriage has not been checked against `position_max` 250.

- [x] Homing and BLTouch: `PROBE_ACCURACY` range 0.0075 mm (2026-12-27)
- [ ] Z axis: set to 8, the usual value; confirm by measuring
  Ruler, Z10 to Z110 with a single Z screw (2026-12-27): left 38.5 → 137 mm (98.5 mm), right 38.5 → 138 mm (99.5 mm). An earlier right-side reading at the top was 137.5, so readings vary by about 0.5 mm. Not conclusive: `rotation_distance` left at 8; needs a more precise check. The right side also seems to end about 1 mm higher than the left.
- [x] Nozzle PID, 210 °C with fan: Kp 16.712, Ki 1.013, Kd 68.938 (was 25.522 / 1.309 / 124.422). Saved 2026-12-27; Held 209.7-210.2 °C while extruding, fan off. Redo with `scripts/pid.sh 7126`.
- [x] Bed PID, 60 °C: Kp 60.524, Ki 1.620, Kd 565.145 (was 71.345 / 1.235 / 1030.039)
- [x] Extruder: `rotation_distance` 31 → **32.4** (2026-12-27), measured with a 15 cm ruler. The February backups had 28.
  31: 100 mm requested, 106 used → 32.86. 32.86: 100 requested, 99 used → 32.53. 32.70: 200 requested, 197 used → 32.21. 32.4 is the average with the longer test weighted more; the tests differ by 2%, so fine-tune with the flow in OrcaSlicer. 32.4 itself was not re-tested.
  Prints made with 31 got about 4-5% too much plastic, so an old flow value may have compensated for it.
- [x] Bed screws, bed at 60 °C: four corners within 0.0375 mm, largest correction 3 "minutes" (1/20 turn). No screw was turned (2026-12-27).
- [x] Bed mesh, 5 × 5, bed at 60 °C, saved as `default` (2026-12-27). Range 0.130 mm; two meshes about 2 min apart matched within 0.01 mm. The left and right edges are about 0.08-0.10 mm higher than the middle.
  Added `zero_reference_position: 75, 112.5`, the probe position at the homing point. The old mesh was about 0.05 mm there, so with the mesh loaded the nozzle now sits about that much lower than before for the same `z_offset` (3.25).
  The owner replaced the bed on 2026-12-29 and probed a new mesh (bed 60 °C, nozzle 210 °C). Range 0.17 mm, front right corner highest (+0.156). Saved as `default` on 2026-12-29. The bed screw and bed PID results above are from the old bed.
- [ ] Z offset, 3.25 so far. `first-layer-v2.gcode` printed on the old bed on 2026-12-27, result not recorded. Reprinted on the new bed with the new mesh (2026-12-29): right side perfect, left side much too low, the same pattern as the S1. Main suspect is X gantry twist.
  `twist-heights-v2.gcode` (`scripts/first-layer-test.py twist`), which measures X40 and X75, finished on 2026-12-29. **Next:** the owner says which square is best in each column and how the centre looks; then `[axis_twist_compensation]` and a new mesh.
- [ ] Input shaper and OrcaSlicer tuning
- [ ] OrcaSlicer profile: host changed from `ender.local`, which answers as the **S1**, to `ender.local:8002` (2026-12-27). Still to do, after the new mesh: load it in the start G-code.

## Last step: OrcaSlicer
Set up one profile per printer (see the README). The configs have no `START_PRINT` macro, so check that the start G-code does not call macros that do not exist.

The start G-code must load the mesh after `G28` (`BED_MESH_PROFILE LOAD=default`); Klipper does not load it by itself. None of the G-code files kept from the old install had a mesh command, so those prints probably ran without compensation.
