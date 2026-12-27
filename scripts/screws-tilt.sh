#!/bin/bash
# Heat the bed, home and measure the bed screws. Heaters are turned off on exit.
# Usage: screws-tilt.sh [moonraker port, default 7125] [bed temperature, default 60]
# Someone must be next to the printer, with the bed clear.
HOST=${PRINTER_HOST:-ender.local}; PORT=${1:-7125}; BED=${2:-60}
URL="http://$HOST:$PORT"
g() { curl -sS --fail-with-body -m "${2:-30}" -X POST -H 'Content-Type: application/json' -d "{\"script\":\"$1\"}" "$URL/printer/gcode/script"; echo; }
query() { curl -sS -m 10 "$URL/printer/objects/query?print_stats&webhooks&heater_bed" | python3 -c "import json,sys; s=json.load(sys.stdin)['result']['status']; print($1)"; }

state=$(query "s['webhooks']['state'],s['print_stats']['state']") || exit 1
case "$state" in "ready standby"|"ready complete"|"ready cancelled") ;; *) echo "Not idle: $state"; exit 1;; esac

trap 'g TURN_OFF_HEATERS 120' EXIT
trap 'exit 1' INT TERM
g TURN_OFF_HEATERS || exit 1
g "M140 S$BED" || exit 1
ok=
for _ in $(seq 72); do
  t=$(query "int(s['heater_bed']['temperature']>=$BED-0.5)") || exit 1
  [ "$t" = 1 ] && { ok=1; break; }
  sleep 5
done
[ "$ok" ] || { echo "Bed did not reach $BED C"; exit 1; }
sleep 30
start=$(date +%s)
g G28 120 | tee /dev/stderr | grep -q '"ok"' || exit 1
g SCREWS_TILT_CALCULATE 180
curl -sS "$URL/server/gcode_store?count=100" | python3 -c "
import json,sys
for m in json.load(sys.stdin)['result']['gcode_store']:
    if m['time']>=$start and not m['message'].startswith('B:'): print(m['message'])"
