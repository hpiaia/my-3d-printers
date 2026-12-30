#!/usr/bin/env python3
"""Compare the profiles in slicer/ with the ones in the OrcaSlicer window, or install them there.

slicer/ is the source. The default only compares. --install backs up the
OrcaSlicer user folder outside the repository, then writes the profiles that are
missing or different. It never deletes or renames a profile, and refuses to run
while OrcaSlicer is open, because OrcaSlicer would overwrite the files.

Usage: orca-profiles.py [--install]
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DATA = Path.home() / ".config/OrcaSlicer"
BACKUPS = Path.home() / "backup-orcaslicer"
KINDS = ("machine", "filament", "process")


def user_folder():
    text = (DATA / "OrcaSlicer.conf").read_text()
    conf = json.loads(text[:text.rindex("}") + 1])  # a checksum line follows the JSON
    return DATA / "user" / (conf["app"].get("preset_folder") or "default")


def orca_is_open():
    return subprocess.run(["pgrep", "-if", "orca-slicer|orcaslicer.*appimage"],
                          capture_output=True).returncode == 0


def values(path):
    # "type" is optional and OrcaSlicer drops it when it saves.
    return {k: v for k, v in json.loads(path.read_text()).items() if k != "type"}


def mark_for_upload(info):
    """Do what OrcaSlicer does when a synced profile is saved, so the cloud copy gets the change too."""
    lines = info.read_text().splitlines()
    info.write_text("\n".join("sync_info = update" if x.startswith("sync_info") else x for x in lines) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--install", action="store_true")
    a = p.parse_args()
    user = user_folder()
    pending = []
    for kind in KINDS:
        ours = {f.name: f for f in (REPO / "slicer" / kind).glob("*.json")}
        theirs = {f.name: f for f in (user / kind).glob("*.json")}
        for name in sorted(ours.keys() | theirs.keys()):
            label = f"{kind}/{name[:-5]}"
            if name not in ours:
                print(f"only in OrcaSlicer  {label}")
                continue
            if name not in theirs:
                print(f"missing             {label}")
            else:
                new, old = values(ours[name]), values(theirs[name])
                keys = sorted(k for k in new.keys() | old.keys() if new.get(k) != old.get(k))
                if not keys:
                    print(f"same                {label}")
                    continue
                print(f"different           {label}: {', '.join(keys)}")
            pending.append((ours[name], user / kind / name))
    if not a.install or not pending:
        sys.exit(1 if pending else 0)

    if orca_is_open():
        sys.exit("OrcaSlicer is open. Close it and run again. Nothing changed.")
    backup = BACKUPS / time.strftime("%Y-%m-%d-%H%M%S")
    shutil.copytree(DATA / "user", backup / "user")
    print("Backup:", backup)
    for source, target in pending:
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(source, target)
        info = target.with_suffix(".info")
        # A new profile gets no .info: OrcaSlicer creates it on the next start.
        if info.exists():
            mark_for_upload(info)
        print("Installed:", target.parent.name + "/" + target.stem)


if __name__ == "__main__":
    main()
