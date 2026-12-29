#!/usr/bin/env python3
"""Print G-code for a ringing (input shaper) tower on the Ender 3 S1.

Usage: ringing-tower.py > ringing-tower-s1.gcode

Hollow 70 x 70 x 40 mm tower, two walls, 100 mm/s, pressure advance off. The
acceleration rises by 500 mm/s2 every 5 mm of height, from 1500 to 5000.
The cut corner is the REAR LEFT one and holds the seam.

Each wall shows the vibration of the axis that has just stopped:
  front wall, from its left end:  Y axis
  right wall, from its front end: X axis
Frequency in Hz = 100 * N / D, for N waves measured over D mm. Skip the first two
waves: the nozzle is still speeding up there.
"""
import sys
from math import pi, hypot, sqrt

if sys.argv[1:]:
    sys.exit(__doc__)

NOZZLE, BED = 215, 60          # PLA; a bit hotter than usual because of the speed
H, W = 0.2, 0.45               # layer height, line width
SPEED, SLOW = 100, 25          # mm/s, tower and first layer
SIZE, CUT, CX, CY = 70, 10, 110, 110
BAND, ACCELS = 5, range(1500, 5001, 500)
MAX_ACCEL, CRUISE_RATIO = 2000, 0.5   # printer.cfg values, restored at the end
E = H * W / (pi * (1.75 / 2) ** 2)
X0, X1, Y0, Y1 = CX - SIZE / 2, CX + SIZE / 2, CY - SIZE / 2, CY + SIZE / 2

out = [
    "; ringing tower", f"M140 S{BED}", f"M104 S{NOZZLE}", f"M190 S{BED}",
    "G28", "BED_MESH_PROFILE LOAD=default", "G90", "M83", "G92 E0",
    "G1 Z10 F300", "G1 X20 Y12 F6000", f"M109 S{NOZZLE}", "M107",
    "SET_PRESSURE_ADVANCE ADVANCE=0",
    "SET_VELOCITY_LIMIT ACCEL=1000 MINIMUM_CRUISE_RATIO=0",
    "G1 Z0.3 F300", f"G1 X140 Y12 E{120*E*1.6:.4f} F1200", "G1 E-0.8 F1800",
    "G1 Z1 F300",
]

def loop(d, speed):
    """Closed loop inset by d, counterclockwise, starting mid-cut at the rear left."""
    c = CUT + d * (sqrt(2) - 1)
    a, b = (X0 + d, Y1 - c), (X0 + c, Y1 - d)
    start = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    pts = [start, a, (X0 + d, Y0 + d), (X1 - d, Y0 + d), (X1 - d, Y1 - d), b, start]
    out.append(f"G1 X{start[0]:.3f} Y{start[1]:.3f} F7200")
    if not loop.primed:
        out.extend([f"G1 Z{H} F300", "G1 E0.8 F1800"])
        loop.primed = True
    for p, q in zip(pts, pts[1:]):
        out.append(f"G1 X{q[0]:.3f} Y{q[1]:.3f} E{hypot(q[0]-p[0], q[1]-p[1])*E:.5f} F{speed*60}")
loop.primed = False

per_band = round(BAND / H)
for i in range(per_band * len(ACCELS)):
    if i == 0:
        for k in [5, 4, 3, 2, 1, 0, -1, -2, -3, -4, -5]:   # walls plus brim on both sides
            loop(W / 2 + k * W, SLOW)
    else:
        out.append(f"G1 Z{(i + 1) * H:.1f} F300")
        if i == 1:
            out.append("M106 S128")
        if i == 2:
            out.append("M106 S255")
    if i % per_band == 0:
        accel = ACCELS[i // per_band]
        out += [f"M117 Accel {accel}", f"SET_VELOCITY_LIMIT ACCEL={accel}"]
    if i:
        loop(W * 1.5, SPEED)
        loop(W / 2, SPEED)
top = BAND * len(ACCELS)
out += ["G1 E-0.8 F1800", f"SET_VELOCITY_LIMIT ACCEL={MAX_ACCEL} MINIMUM_CRUISE_RATIO={CRUISE_RATIO}",
        f"G1 Z{top + 20} F300", "TURN_OFF_HEATERS", "G1 X10 Y200 F6000", "M107", "M84 X Y E"]
print("\n".join(out))
