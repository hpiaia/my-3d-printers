#!/usr/bin/env python3
"""Print G-code for a one-layer Z offset test (both printers; the squares fit the S1 and the V2).

Usage: first-layer-test.py > first-layer-s1.gcode         five squares, same height
       first-layer-test.py left > left-heights-s1.gcode   four small squares on the left,
                                                          front to back +0.03, +0.06, +0.09, +0.12 mm
       first-layer-test.py twist > twist-heights-v2.gcode to measure X twist, front to back:
                                                          X40 +0.04, +0.08, +0.12, +0.16, +0.20 mm
                                                          X75 0, +0.03, +0.06, +0.09, +0.12 mm; centre 0
       first-layer-test.py left-fine > left-fine-v2.gcode fine-tunes the left side once it is close:
                                                          one square at the front centre to prime, then
                                                          X40 front to back 0, -0.02, -0.04, -0.06 mm
       first-layer-test.py verify > verify-s1.gcode       seven small squares across the bed, same height
       first-layer-test.py lower-s1 > heights-s1-pla.gcode   for the S1 with PLA: left column X40, right column X140,
                                                          both front to back 0, -0.04, -0.07, -0.10 mm
"""
import sys
from math import pi, hypot

NOZZLE, BED = 210, 60          # PLA
H, W = 0.2, 0.45               # layer height, line width
SPEED = 25                     # print speed mm/s
S1_PLA = sys.argv[1:] == ["lower-s1"]  # calibrated pressure advance and no 150 C step
if sys.argv[1:] == ["left"]:
    SIZE = 20                  # square side mm
    SQUARES = [(40, 40, 0.03), (40, 75, 0.06), (40, 110, 0.09), (40, 145, 0.12)]
elif sys.argv[1:] == ["twist"]:
    SIZE = 20
    SQUARES = ([(40, y, dz) for y, dz in zip(range(40, 181, 35), (0.04, 0.08, 0.12, 0.16, 0.20))]
               + [(75, y, dz) for y, dz in zip(range(40, 181, 35), (0, 0.03, 0.06, 0.09, 0.12))]
               + [(110, 110, 0)])
elif sys.argv[1:] == ["left-fine"]:
    SIZE = 20
    SQUARES = [(110, 40, 0), (40, 40, 0), (40, 75, -0.02), (40, 110, -0.04), (40, 145, -0.06)]
elif sys.argv[1:] == ["verify"]:
    SIZE = 20
    SQUARES = [(x, y, 0) for x, y in
               [(40, 40), (110, 40), (180, 40), (75, 97), (110, 97), (180, 160), (40, 150)]]
elif S1_PLA:
    SIZE = 20
    SQUARES = [(x, y, dz) for y, dz in zip(range(45, 151, 35), (0, -0.04, -0.07, -0.10)) for x in (40, 140)]
elif not sys.argv[1:]:
    SIZE = 30
    SQUARES = [(x, y, 0) for x, y in [(40, 40), (180, 40), (110, 97), (180, 160), (40, 160)]]
else:
    sys.exit(__doc__)
E = H * W / (pi * (1.75 / 2) ** 2)

out = [
    "; HEADER_BLOCK_START", "; one-layer Z offset test", "; HEADER_BLOCK_END",
    *(["; printer_settings_id = Ender-3 S1"] if S1_PLA else []),
    f"M140 S{BED}", f"M104 S{NOZZLE if S1_PLA else 150}", f"M190 S{BED}",
    f"M104 S{NOZZLE}",  # start now, so a nozzle that is already hot does not cool to 150 first
    "G28", "BED_MESH_PROFILE LOAD=default",
    *(["SET_PRESSURE_ADVANCE ADVANCE=0.045"] if S1_PLA else []),
    "G90", "M83", "G92 E0",
    "G1 Z10 F300", "G1 X20 Y12 F6000", f"M109 S{NOZZLE}", "M107",
    "G1 Z0.3 F300", f"G1 X140 Y12 E{120*E*1.6:.4f} F1200", f"G1 X140 Y12.6 E{0.6*E:.4f}", f"G1 X20 Y12.6 E{120*E*1.6:.4f} F1200", "G1 E-0.8 F1800",
]
pos = None
def line(x, y):
    global pos
    d = hypot(x - pos[0], y - pos[1])
    out.append(f"G1 X{x:.3f} Y{y:.3f} E{d*E:.5f} F{SPEED*60}")
    pos = (x, y)

for n, (cx, cy, dz) in enumerate(SQUARES, 1):
    x0, x1, y = cx - SIZE / 2, cx + SIZE / 2, cy - SIZE / 2
    out += [f"M117 Square {n} of {len(SQUARES)}: +{dz} mm", "G1 Z1 F300", f"G1 X{x0} Y{y} F7200",
            f"G1 Z{H + dz:.3f} F300", "G1 E0.8 F1800"]
    if n == 1:                 # skirt, so the first square starts with a clean, full nozzle
        out.append("G1 E-0.8 F1800")
        d0 = 3 + 2 * W
        out += ["G1 Z1 F300", f"G1 X{x0 - d0:.3f} Y{y - d0:.3f} F7200", f"G1 Z{H + dz:.3f} F300", "G1 E0.8 F1800"]
        pos = (x0 - d0, y - d0)
        for k in range(3):
            d = d0 - k * W
            for px, py in [(x0 - d, y - d), (x1 + d, y - d), (x1 + d, y + SIZE + d), (x0 - d, y + SIZE + d), (x0 - d, y - d)]:
                if (px, py) != pos:
                    line(px, py)
        out += ["G1 E-0.8 F1800", "G1 Z1 F300", f"G1 X{x0} Y{y} F7200", f"G1 Z{H + dz:.3f} F300", "G1 E0.8 F1800"]
    pos, right = (x0, y), True
    for i in range(round(SIZE / W) + 1):
        if i:
            line(pos[0], y + i * W)
        line(x1 if right else x0, pos[1])
        right = not right
    out.append("G1 E-0.8 F1800")
out += [*(["SET_PRESSURE_ADVANCE ADVANCE=0"] if S1_PLA else []), "G1 Z20 F300", "TURN_OFF_HEATERS", "G1 X10 Y200 F6000", "M107", "M84 X Y E"]
print("\n".join(out))
