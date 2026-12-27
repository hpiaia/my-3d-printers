#!/bin/bash
# Show state, temperatures and homed axes of both printers (read-only).
HOST=${PRINTER_HOST:-ender.local}
for x in "S1 7125" "V2 7126"; do set -- $x
curl -s -m 6 "http://$HOST:$2/printer/objects/query?webhooks&extruder=temperature,target&heater_bed=temperature,target&toolhead=homed_axes,position&print_stats=state,filename" | python3 -c "
import json,sys
try: s=json.load(sys.stdin)['result']['status']
except Exception: print('$1: no connection to Klipper'); sys.exit()
if s['webhooks']['state']!='ready': print('$1:',s['webhooks']['state'],'-',s['webhooks']['state_message'].splitlines()[0]); sys.exit()
e,b,t=s['extruder'],s['heater_bed'],s['toolhead']
print('$1: ready | nozzle %s/%s | bed %s/%s | homed: %s | pos %s | %s'%(e['temperature'],e['target'],b['temperature'],b['target'],t['homed_axes'] or 'no',t['position'][:3],s['print_stats']['state']))"
done
