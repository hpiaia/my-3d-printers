#!/usr/bin/env python3
"""Print G-code for a one-layer retraction length test, for the direct drive V2.

Usage: retraction-test.py [step, default 0.1] [first value, default 0] > retraction-v2.gcode
       retraction-test.py --pa 0.045 --no-preheat --printer "Ender-3 S1" > retraction-s1-pla.gcode

Temperatures default to PLA (210/60). --printer writes the printer name that send-to-printer.py checks.

21 lines, front to back, one retraction length (mm) each. The length is used for the travel that leads
to the line, so judge the START of each line (left): a blob means filament oozed on the way or too much
came back, a gap means too little came back. Strings between lines count too.
Every fifth line (1, 6, 11, 16, 21) is longer, for counting. Uses the pressure advance in printer.cfg, unless --pa is given.
With --pa, it goes back to 0 at the end; if the print is cancelled, it stays until Klipper restarts.
"""
import argparse
from math import pi

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("step", nargs="?", type=float, default=0.1)
p.add_argument("first", nargs="?", type=float, default=0.0)
p.add_argument("--nozzle", type=int, default=210)
p.add_argument("--bed", type=int, default=60)
p.add_argument("--pa", type=float, help="pressure advance for this test")
p.add_argument("--printer", choices=("Ender-3 S1", "Ender-3 V2"))
p.add_argument("--no-preheat", action="store_true", help="heat straight to the final temperature, no 150 C step")
a = p.parse_args()
STEP, FIRST, NOZZLE, BED = a.step, a.first, a.nozzle, a.bed
H, W = 0.2, 0.45               # layer height, line width
SPEED, RETRACT = 20, 30        # mm/s
X0, X1 = 40, 160
Y0, GAP, N = 45, 5, 21
E = H * W / (pi * (1.75 / 2) ** 2)


def move_e(length):
    return [f"G1 E{length:.3f} F{RETRACT * 60}"] if length else []


lengths = [round(FIRST + i * STEP, 3) for i in range(N)]
out = [
    "; HEADER_BLOCK_START", "; retraction test", "; HEADER_BLOCK_END",
    *([f"; printer_settings_id = {a.printer}"] if a.printer else []),
    f"M140 S{BED}", f"M104 S{NOZZLE if a.no_preheat else 150}", f"M190 S{BED}", f"M104 S{NOZZLE}",
    "G28", "BED_MESH_PROFILE LOAD=default",
    *([f"SET_PRESSURE_ADVANCE ADVANCE={a.pa}"] if a.pa is not None else []),
    "G90", "M83", "G92 E0",
    "G1 Z10 F300", "G1 X20 Y12 F6000", f"M109 S{NOZZLE}", "M107",
    "G1 Z0.3 F300", f"G1 X140 Y12 E{120*E*1.6:.4f} F1200",
    f"G1 X140 Y12.6 E{0.6*E:.4f}", f"G1 X20 Y12.6 E{120*E*1.6:.4f} F1200",
    # Unjudged line, so that the travel to line 1 is like the others.
    "G1 E-0.8 F1800", "G1 Z1 F300", f"G1 X{X0} Y{Y0 - 10} F7200", f"G1 Z{H} F300", "G1 E0.8 F1800",
    f"G1 X{X1} Y{Y0 - 10} E{(X1 - X0) * E:.5f} F{SPEED * 60}",
]
for i, r in enumerate(lengths):
    y, end = Y0 + i * GAP, X1 + (15 if i % 5 == 0 else 0)
    out += [f"M117 Line {i + 1} of {N}: {r:.2f} mm", *move_e(-r),
            "G1 Z1 F300", f"G1 X{X0} Y{y} F7200", f"G1 Z{H} F300", *move_e(r),
            f"G1 X{end} Y{y} E{(end - X0) * E:.5f} F{SPEED * 60}"]
out += ["G1 E-0.8 F1800", *(["SET_PRESSURE_ADVANCE ADVANCE=0"] if a.pa is not None else []), "G1 Z20 F300", "TURN_OFF_HEATERS", "G1 X10 Y200 F6000", "M107", "M84 X Y E"]
print("\n".join(out))
