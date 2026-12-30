#!/usr/bin/env python3
"""Print G-code for a one-layer test of how lines start, when the first millimetre is dragged by the nozzle.

Usage: line-start-test.py --pa 0.045 --printer "Ender-3 S1" > line-start-s1-pla.gcode

Four equal groups of five lines, front to back. Inside each group, one change per line:
  1 (longer) reference   2 nozzle 0.04 mm lower   3 nozzle 0.08 mm lower
  4 first 5 mm at 5 mm/s instead of 20   5 waits 0.5 s after priming, before moving
Judge only the START of each line (left). The groups repeat, so a real effect shows in all four.
Defaults are PLA, 210/60. Pressure advance goes back to 0 at the end; if cancelled, it stays until Klipper restarts.
"""
import argparse
from math import pi

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("--nozzle", type=int, default=210)
p.add_argument("--bed", type=int, default=60)
p.add_argument("--pa", type=float, required=True)
p.add_argument("--retract", type=float, default=1.5, help="mm, at 30 mm/s")
p.add_argument("--printer", choices=("Ender-3 S1", "Ender-3 V2"), required=True)
a = p.parse_args()
H, W, X0, R = 0.2, 0.45, 40, a.retract
E = H * W / (pi * (1.75 / 2) ** 2)
# name, height change, speed of the first 5 mm (mm/s), wait (ms)
VARIANTS = (("reference", 0, 20, 0), ("0.04 lower", -0.04, 20, 0), ("0.08 lower", -0.08, 20, 0),
            ("slow start", 0, 5, 0), ("wait 0.5 s", 0, 20, 500))


def line(y, end, dz=0, start=20, wait=0):
    return [f"G1 E-{R} F1800", "G1 Z1 F300", f"G1 X{X0} Y{y} F7200", f"G1 Z{H + dz:.2f} F300", f"G1 E{R} F1800",
            *([f"G4 P{wait}"] if wait else []),
            f"G1 X{X0 + 5} Y{y} E{5 * E:.5f} F{start * 60}",
            f"G1 X{end} Y{y} E{(end - X0 - 5) * E:.5f} F1200"]


out = [
    "; HEADER_BLOCK_START", "; line start test", "; HEADER_BLOCK_END", f"; printer_settings_id = {a.printer}",
    f"M140 S{a.bed}", f"M104 S{a.nozzle}", f"M190 S{a.bed}",
    "G28", "BED_MESH_PROFILE LOAD=default", f"SET_PRESSURE_ADVANCE ADVANCE={a.pa}", "G90", "M83", "G92 E0",
    "G1 Z10 F300", "G1 X20 Y12 F6000", f"M109 S{a.nozzle}", "M107",
    "G1 Z0.3 F300", f"G1 X140 Y12 E{120*E*1.6:.4f} F1200",
    f"G1 X140 Y12.6 E{0.6*E:.4f}", f"G1 X20 Y12.6 E{120*E*1.6:.4f} F1200",
    *line(30, 160),  # not judged, so that the travel to the first line is like the others
]
for g in range(4):
    for i, (name, dz, start, wait) in enumerate(VARIANTS):
        out.append(f"M117 Group {g + 1}, line {i + 1}: {name}")
        out += line(45 + g * 28 + i * 4, 130 if i == 0 else 100, dz, start, wait)
out += ["G1 E-0.8 F1800", "SET_PRESSURE_ADVANCE ADVANCE=0", "G1 Z20 F300", "TURN_OFF_HEATERS",
        "G1 X10 Y200 F6000", "M107", "M84 X Y E"]
print("\n".join(out))
