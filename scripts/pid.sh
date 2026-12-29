#!/bin/bash
# PID-tune the nozzle (part fan on) and then the bed. Does NOT save: check the values, then send SAVE_CONFIG.
# Heaters and fan are turned off on exit. Someone must be next to the printer, nozzle clean and bed clear.
# A running PID_CALIBRATE cannot be interrupted by Ctrl+C: the turn-off waits for it. In an emergency use M112 or cut the power.
# Usage: pid.sh [moonraker port, default 7125] [nozzle temperature, default 210] [bed temperature, default 60]
HOST=${PRINTER_HOST:-ender.local}; PORT=${1:-7125}; NOZZLE=${2:-210}; BED=${3:-60}
URL="http://$HOST:$PORT"
g() { curl -sS --fail-with-body -m "${2:-30}" -X POST -H 'Content-Type: application/json' -d "{\"script\":\"$1\"}" "$URL/printer/gcode/script"; echo; }
query() { curl -sS -m 10 "$URL/printer/objects/query?print_stats&webhooks" | python3 -c "import json,sys; s=json.load(sys.stdin)['result']['status']; print($1)"; }

state=$(query "s['webhooks']['state'],s['print_stats']['state']") || exit 1
case "$state" in "ready standby"|"ready complete"|"ready cancelled") ;; *) echo "Not idle: $state"; exit 1;; esac

trap 'g "TURN_OFF_HEATERS\nM107" 1500' EXIT
trap 'exit 1' INT TERM
start=$(curl -sS -m 10 "$URL/server/info" >/dev/null && ssh -o BatchMode=yes "root@$HOST" date +%s) || exit 1
g "M106 S255" || exit 1
g "PID_CALIBRATE HEATER=extruder TARGET=$NOZZLE" 900 || exit 1
g "M107" || exit 1
g "PID_CALIBRATE HEATER=heater_bed TARGET=$BED" 1500 || exit 1
curl -sS "$URL/server/gcode_store?count=1000" | python3 -c "
import json,sys
for m in json.load(sys.stdin)['result']['gcode_store']:
    if m['time']>=$start and 'PID' in m['message']: print(m['message'])"
