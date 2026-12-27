#!/bin/bash
# Heat the bed, home and probe the bed mesh. Does NOT save it: check it, then send SAVE_CONFIG.
# Heaters are turned off on exit. Someone must be next to the printer, with the bed clear.
# Usage: bed-mesh.sh [moonraker port, default 7125] [bed temperature, default 60] [waits, default 30]
# "waits" is a list of seconds, one mesh after each: "30 240 240" shows how the mesh drifts as the
# plate warms through. Keep each wait below the 600 s idle timeout, which turns the heaters off.
HOST=${PRINTER_HOST:-ender.local}; PORT=${1:-7125}; BED=${2:-60}; WAITS=${3:-30}
URL="http://$HOST:$PORT"
g() { curl -sS --fail-with-body -m "${2:-30}" -X POST -H 'Content-Type: application/json' -d "{\"script\":\"$1\"}" "$URL/printer/gcode/script"; echo; }
query() { curl -sS -m 10 "$URL/printer/objects/query?print_stats&webhooks&heater_bed&bed_mesh" | python3 -c "import json,sys; s=json.load(sys.stdin)['result']['status']; print($1)"; }

state=$(query "s['webhooks']['state'],s['print_stats']['state']") || exit 1
case "$state" in "ready standby"|"ready complete"|"ready cancelled") ;; *) echo "Not idle: $state"; exit 1;; esac

trap 'g TURN_OFF_HEATERS 300' EXIT
trap 'exit 1' INT TERM
g TURN_OFF_HEATERS || exit 1
g "M140 S$BED" || exit 1
ok=
for _ in $(seq 180); do
  t=$(query "int(s['heater_bed']['temperature']>=$BED-0.5)") || exit 1
  [ "$t" = 1 ] && { ok=1; break; }
  sleep 2
done
[ "$ok" ] || { echo "Bed did not reach $BED C"; exit 1; }
for w in $WAITS; do
  sleep "$w"   # let the plate settle, or the mesh is measured while it still moves
  g G28 120 || exit 1
  g BED_MESH_CALIBRATE 400 || exit 1
  echo "$(date +%T) after a wait of $w s"
  query "'\n'.join(' '.join('%+.4f'%v for v in r) for r in s['bed_mesh']['probed_matrix'])+'\nrange %.4f mm'%(max(map(max,s['bed_mesh']['probed_matrix']))-min(map(min,s['bed_mesh']['probed_matrix'])))"
done
