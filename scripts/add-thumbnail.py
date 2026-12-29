#!/usr/bin/env python3
"""Embed a PNG/JPG as thumbnails in a G-code file, for Mainsail.

OrcaSlicer only writes thumbnails when slicing from its window, not from the
command line. Needs ImageMagick. Replaces thumbnails that are already there.

Usage: add-thumbnail.py part.gcode image.png
"""
import base64
import re
import subprocess
import sys

SIZES = (48, 300)  # same sizes as the OrcaSlicer printer profile


def block(image, size):
    png = subprocess.run(
        ["magick", image, "-trim", "+repage", "-resize", f"{size}x{size}",
         "-gravity", "center", "-background", "white", "-extent", f"{size}x{size}",
         "-strip", "png:-"],
        check=True, capture_output=True).stdout
    data = base64.b64encode(png).decode()
    lines = [f"; {data[i:i + 78]}" for i in range(0, len(data), 78)]
    return "\n".join(["; THUMBNAIL_BLOCK_START", "",
                      f"; thumbnail begin {size}x{size} {len(data)}", *lines,
                      "; thumbnail end", "; THUMBNAIL_BLOCK_END", ""])


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    gcode, image = sys.argv[1:]
    with open(gcode, encoding="utf-8", newline="") as f:
        text = f.read()
    text = re.sub(r"; THUMBNAIL_BLOCK_START.*?; THUMBNAIL_BLOCK_END\n+", "", text, flags=re.S)
    marker = "; HEADER_BLOCK_END\n"
    if marker not in text:
        sys.exit("No '; HEADER_BLOCK_END' found: not an OrcaSlicer G-code file?")
    thumbs = "\n".join(block(image, s) for s in SIZES)
    text = text.replace(marker, f"{marker}\n{thumbs}", 1)
    with open(gcode, "w", encoding="utf-8", newline="") as f:
        f.write(text)


if __name__ == "__main__":
    main()
