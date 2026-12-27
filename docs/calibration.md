# Calibration

Filament: mostly PLA, sometimes PETG. No accelerometer. Slicer: OrcaSlicer.

## Ender 3 S1
- [x] Homing and BLTouch: `PROBE_ACCURACY` range 0.0047 mm (2026-12-27)
- [x] Z axis: `rotation_distance` 7.5 → **8**. A 100 mm move measured 106 mm; after the fix the check measurement matched.
  `z_offset` converted from 1.35 to 1.44, **not calibrated yet**.
- [x] Nozzle PID, 210 °C with fan: Kp 14.538, Ki 1.114, Kd 47.431 (was 23.561 / 1.208 / 114.859). Held 209.96–210.07 °C idle and 209.56–210.17 °C while extruding.
- [x] Bed PID, 60 °C: Kp 61.672, Ki 2.066, Kd 460.229 (was 71.867 / 1.536 / 840.843)
- [x] Extruder: `rotation_distance` 26.359 with `gear_ratio` 42:12 confirmed. 100 mm requested, exactly 100 mm used.
- [ ] **Next:** bed screws (`SCREWS_TILT_CALCULATE`)
- [ ] Z offset (`PROBE_CALIBRATE`)
- [ ] New bed mesh. The saved one predates the Z fix.
- [ ] Input shaper, with a test tower
- [ ] Temperature, pressure advance, flow and retraction in OrcaSlicer. The old flow value may have compensated for the Z error.

## Ender 3 V2
- [x] Homing and BLTouch: `PROBE_ACCURACY` range 0.0075 mm (2026-12-27)
- [ ] Z axis: set to 8, the usual value; confirm by measuring
- [ ] Nozzle and bed PID
- [ ] Extruder: `rotation_distance` 31, looks already calibrated
- [ ] Bed screws, Z offset, mesh, input shaper and OrcaSlicer tuning

## Last step: OrcaSlicer
Set up one profile per printer (see the README). The configs have no `START_PRINT` macro, so check that the start G-code does not call macros that do not exist.
