#!/usr/bin/env python3
"""Upload a G-code file to a printer and, only with --start, print it.

Refuses a file sliced for the other printer or without a thumbnail. --start
moves and heats the printer: use it only after the owner has confirmed that they
are next to it, that the bed is clear and which filament is loaded.

Usage: send-to-printer.py s1|v2 part.gcode [--start]
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

HOST = os.environ.get("PRINTER_HOST", "ender.local")
# Port and the OrcaSlicer machine presets of each printer; the first is its name in the messages.
PRINTERS = {"s1": (7125, ("Ender-3 S1", "Ender-3 S1 PLA")), "v2": (7126, ("Ender-3 V2",))}


def call(url, data=None, headers={}, timeout=90):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"{url}: HTTP {e.code} {e.read().decode(errors='replace')[:500]}")
    except OSError as e:
        sys.exit(f"{url}: {e}")


def result(raw):
    data = json.loads(raw)
    return data.get("result", data)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("printer", choices=PRINTERS)
    p.add_argument("gcode", type=Path)
    p.add_argument("--start", action="store_true")
    a = p.parse_args()
    port, machines = PRINTERS[a.printer]
    model = machines[0]
    base, name = f"http://{HOST}:{port}", a.gcode.name
    content = a.gcode.read_bytes()

    sliced_for = re.search(rb"^; printer_settings_id = (.*)$", content, re.M)
    sliced_for = sliced_for[1].decode().strip('" \r') if sliced_for else None
    if sliced_for not in machines:
        sys.exit(f"Sliced for {sliced_for}, not for {model}. Nothing sent.")
    if b"; thumbnail begin" not in content:
        sys.exit("No thumbnail: run scripts/add-thumbnail.py first. Nothing sent.")

    status = result(call(f"{base}/printer/objects/query?webhooks=state&print_stats=state,filename"))["status"]
    klipper, job = status["webhooks"]["state"], status["print_stats"]
    print(f"{model}: Klipper {klipper}, {job['state']} {job['filename']}")
    busy = job["state"] in ("printing", "paused")
    if a.start and (busy or klipper != "ready"):
        sys.exit("The printer is not free. Nothing sent.")
    if busy and job["filename"] == name:
        sys.exit("This file is being printed. Nothing sent.")

    boundary = uuid.uuid4().hex
    fields = "".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'
                     for k, v in (("root", "gcodes"), ("print", "false")))
    head = (f'{fields}--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n")
    call(f"{base}/server/files/upload", head.encode() + content + f"\r\n--{boundary}--\r\n".encode(),
         {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    quoted = urllib.parse.quote(name)
    if call(f"{base}/server/files/gcodes/{quoted}") != content:
        sys.exit("The file on the printer differs from the local one. Not started.")
    meta = result(call(f"{base}/server/files/metascan?filename={quoted}", b""))
    print(f"Uploaded {name}: {(meta.get('estimated_time') or 0) / 60:.0f} min, "
          f"{meta.get('filament_weight_total')} g, {len(meta.get('thumbnails') or [])} thumbnails")

    if not a.start:
        print("Not started.")
        return
    call(f"{base}/printer/print/start?filename={quoted}", b"")
    print("Print started. Watch the first layer.")


if __name__ == "__main__":
    main()
