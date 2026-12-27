#!/bin/bash
# Copy the live configs from the host into configs/ (read-only on the host).
set -euo pipefail
cd "$(dirname "$0")/.."
HOST=${PRINTER_HOST:-ender.local}
for n in ender3s1 ender3v2; do
  mkdir -p "configs/$n"
  for f in printer.cfg moonraker.conf; do
    scp -q "root@$HOST:/home/ender/printer_${n}_data/config/$f" "configs/$n/$f"
  done
done
git diff --stat -- configs 2>/dev/null || true
