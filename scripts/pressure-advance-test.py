#!/usr/bin/env python3
"""Print G-code for a one-layer pressure advance test, for the direct drive V2 (the lines also fit the S1).

Usage: pressure-advance-test.py [step, default 0.005] [first value, default 0] > pressure-advance-v2.gcode
       pressure-advance-test.py --nozzle 240 --bed 70 --no-preheat --printer "Ender-3 S1" > pressure-advance-s1-petg.gcode

Temperatures default to PLA (210/60). --printer writes the printer name that send-to-printer.py checks.

21 lines, front to back, one value each. Each line is slow, fast, slow: the best value is the line
with the most even width at both speed changes. Every fifth line (1, 6, 11, 16, 21) is longer, for counting.
Pressure advance goes back to 0 at the end. If the print is cancelled, the last value stays until Klipper restarts.
"""
import argparse
from math import pi

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("step", nargs="?", type=float, default=0.005)
p.add_argument("first", nargs="?", type=float, default=0.0)
p.add_argument("--nozzle", type=int, default=210)
p.add_argument("--bed", type=int, default=60)
p.add_argument("--printer", choices=("Ender-3 S1", "Ender-3 V2"))
p.add_argument("--no-preheat", action="store_true", help="heat straight to the final temperature, no 150 C step")
a = p.parse_args()
STEP, FIRST, NOZZLE, BED = a.step, a.first, a.nozzle, a.bed
H, W = 0.2, 0.45               # layer height, line width
SLOW, FAST = 20, 80            # mm/s
X = (40, 70, 130, 160)         # slow from X[0], fast from X[1], slow from X[2] to X[3]
Y0, GAP, N = 45, 5, 21
E = H * W / (pi * (1.75 / 2) ** 2)

out = [
    "; HEADER_BLOCK_START", "; pressure advance test", "; HEADER_BLOCK_END",
    *([f"; printer_settings_id = {a.printer}"] if a.printer else []),
    f"M140 S{BED}", f"M104 S{NOZZLE if a.no_preheat else 150}", f"M190 S{BED}", f"M104 S{NOZZLE}",
    "G28", "BED_MESH_PROFILE LOAD=default", "SET_PRESSURE_ADVANCE ADVANCE=0", "G90", "M83", "G92 E0",
    "G1 Z10 F300", "G1 X20 Y12 F6000", f"M109 S{NOZZLE}", "M107",
    "G1 Z0.3 F300", f"G1 X140 Y12 E{120*E*1.6:.4f} F1200",
    f"G1 X140 Y12.6 E{0.6*E:.4f}", f"G1 X20 Y12.6 E{120*E*1.6:.4f} F1200", "G1 E-0.8 F1800",
]
for i in range(N):
    pa, y = FIRST + i * STEP, Y0 + i * GAP
    end = X[3] + (15 if i % 5 == 0 else 0)
    out += [f"M117 Line {i + 1} of {N}: PA {pa:.4f}", f"SET_PRESSURE_ADVANCE ADVANCE={pa:.4f}",
            "G1 Z1 F300", f"G1 X{X[0]} Y{y} F7200", f"G1 Z{H} F300", "G1 E0.8 F1800"]
    for x0, x1, v in ((X[0], X[1], SLOW), (X[1], X[2], FAST), (X[2], end, SLOW)):
        out.append(f"G1 X{x1} Y{y} E{(x1 - x0) * E:.5f} F{v * 60}")
    out.append("G1 E-0.8 F1800")
out += ["SET_PRESSURE_ADVANCE ADVANCE=0", "G1 Z20 F300", "TURN_OFF_HEATERS", "G1 X10 Y200 F6000", "M107", "M84 X Y E"]
print("\n".join(out))
