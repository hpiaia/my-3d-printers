#!/usr/bin/env python3
"""Slice an STL with the profiles in slicer/ and check the G-code.

Writes <part>-<printer>-<material>.gcode next to the STL, with a thumbnail.
Nothing is sent to a printer: use send-to-printer.py for that. OrcaSlicer runs
on a temporary copy of its data folder, so its own settings are not touched.

Usage:   slice.py s1|v2 petg|pla part.stl image.png [--set key=value ...]
Example: slice.py s1 petg models/knob/knob.stl knob.png --set wall_loops=5
--set changes a process setting for this slice only.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SYSTEM = Path.home() / ".config/OrcaSlicer/system"
# (printer, material): (machine, filament, process) preset names
PRESETS = {
    ("s1", "petg"): ("Ender-3 S1", "PETG S1 textured PEI", "0.20mm S1 PETG textured PEI"),
    ("s1", "pla"): ("Ender-3 S1 PLA", "PLA S1 textured PEI", "0.20mm S1"),
    ("v2", "petg"): ("Ender-3 V2", "PETG", "0.20mm V2"),
    ("v2", "pla"): ("Ender-3 V2", "PLA V2", "0.20mm V2"),
}


def run_orca(tmp, names, stl, overrides):
    if not SYSTEM.is_dir():
        sys.exit(f"{SYSTEM} not found: open OrcaSlicer once to create it")
    shutil.copytree(SYSTEM, tmp / "data/system")
    paths = []
    # The command line only finds presets inside user/default of its data folder.
    for kind, name in zip(("machine", "filament", "process"), names):
        preset = json.loads((REPO / "slicer" / kind / f"{name}.json").read_text())
        if kind == "process":
            preset.update(overrides)
            # Only for the OrcaSlicer window: the command line rejects a process tied to a user printer.
            preset.pop("compatible_printers", None)
        path = tmp / "data/user/default" / kind / f"{name}.json"
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(preset))
        paths.append(path)
    machine, filament, process = paths
    out = tmp / "out"
    done = subprocess.run(
        ["orca-slicer", "--datadir", tmp / "data",
         "--load-settings", f"{machine};{process}", "--load-filaments", filament,
         "--curr-bed-type", "High Temp Plate", "--arrange", "1", "--orient", "0",
         "--slice", "0", "--outputdir", out, stl],
        cwd=tmp, capture_output=True, text=True, timeout=600)
    plates = sorted(out.glob("plate_*.gcode"))
    if done.returncode or len(plates) != 1:
        sys.exit(f"Slicing failed ({len(plates)} plates):\n{(done.stdout + done.stderr)[-2000:]}")
    for plate in json.loads((out / "result.json").read_text()).get("sliced_plates", []):
        if plate.get("warning_message"):
            print("WARNING from OrcaSlicer:", plate["warning_message"])
    return plates[0]


def check(text, names, overrides):
    """Print what matters in the G-code. Returns the problems found."""
    config = dict(re.findall(r"^; (\w+) = (.*)$", text, re.M))
    body = text.split("; CONFIG_BLOCK_START")[0]
    problems = []
    for key, name in zip(("printer_settings_id", "filament_settings_id", "print_settings_id"), names):
        if config.get(key, "").strip('"') != name:
            problems.append(f"{key} is {config.get(key)!r}, expected {name!r}")
    for key, value in overrides.items():
        if config.get(key, "").rstrip("%") != value.rstrip("%"):
            problems.append(f"{key} is {config.get(key)!r}, expected {value!r}")
    if not re.search(r"^BED_MESH_PROFILE LOAD=", body, re.M):
        print("WARNING: the start G-code does not load the bed mesh")
    print("Presets: ", " | ".join(names))
    print("Heating: ", ", ".join(re.findall(r"^(M1(?:04|09|40|90) S\d+)", body, re.M)))
    for key in ("estimated printing time (normal mode)", "total filament used [g]", "filament used [g]"):
        if key in text:
            print(f"{key}:", re.search(re.escape(key) + r" = (.*)", text)[1])
    return problems


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("printer", choices=("s1", "v2"))
    p.add_argument("material", choices=("petg", "pla"))
    p.add_argument("stl", type=Path)
    p.add_argument("image", type=Path, help="render of the part, for the thumbnail")
    p.add_argument("--set", action="append", default=[], metavar="key=value")
    a = p.parse_args()
    for f in (a.stl, a.image):
        if not f.is_file():
            sys.exit(f"{f} not found")
    if any("=" not in s for s in a.set):
        p.error("--set needs key=value")
    overrides = dict(s.split("=", 1) for s in a.set)
    names = PRESETS[a.printer, a.material]
    target = a.stl.resolve().with_name(f"{a.stl.stem}-{a.printer}-{a.material}.gcode")
    with tempfile.TemporaryDirectory() as tmp:
        plate = run_orca(Path(tmp), names, a.stl.resolve(), overrides)
        problems = check(plate.read_text(), names, overrides)
        if problems:
            sys.exit("Not saved:\n" + "\n".join(problems))
        subprocess.run([REPO / "scripts/add-thumbnail.py", plate, a.image], check=True)
        shutil.copyfile(plate, target)
    print("Saved:   ", target)


if __name__ == "__main__":
    main()
