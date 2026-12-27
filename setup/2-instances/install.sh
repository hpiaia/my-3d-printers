#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"; H=/home/ender
chmod 755 $H   # nginx must reach /home/ender/mainsail
mk(){ n=$1; port=$2; label=$3; D=$H/printer_${n}_data
 sudo -u ender mkdir -p $D/{config,logs,gcodes,comms,systemd,database,certs,misc}
 install -o ender -g ender -m 644 ../../configs/$n/printer.cfg $D/config/printer.cfg
 sudo -u ender ln -sfn $H/mainsail-config/mainsail.cfg $D/config/mainsail.cfg
 cat > $D/config/moonraker.conf <<C
[server]
host: 0.0.0.0
port: $port
klippy_uds_address: $D/comms/klippy.sock

[authorization]
trusted_clients:
    127.0.0.0/8
    10.0.0.0/8
    172.16.0.0/12
    192.168.0.0/16
    169.254.0.0/16
    FE80::/10
    ::1/128
cors_domains:
    *.lan
    *.local
    *://localhost
    *://localhost:*
    *://my.mainsail.xyz

[octoprint_compat]

[history]

[update_manager]
channel: dev
refresh_interval: 168
enable_system_updates: False

[update_manager mainsail]
type: web
channel: stable
repo: mainsail-crew/mainsail
path: $H/mainsail
persistent_files:
    config.json

[update_manager mainsail-config]
type: git_repo
primary_branch: master
path: $H/mainsail-config
origin: https://github.com/mainsail-crew/mainsail-config.git
managed_services: klipper
C
 echo "KLIPPER_ARGS=\"$H/klipper/klippy/klippy.py $D/config/printer.cfg -I $D/comms/klippy.serial -l $D/logs/klippy.log -a $D/comms/klippy.sock\"" > $D/systemd/klipper.env
 echo "MOONRAKER_ARGS=\"$H/moonraker/moonraker/moonraker.py -d $D\"" > $D/systemd/moonraker.env
 chown -R ender:ender $D
 cat > /etc/systemd/system/klipper-$n.service <<C
[Unit]
Description=Klipper ($label)
Documentation=https://www.klipper3d.org/
After=network-online.target
Wants=udev.target

[Install]
WantedBy=multi-user.target

[Service]
Type=simple
User=ender
RemainAfterExit=yes
WorkingDirectory=$H/klipper
EnvironmentFile=$D/systemd/klipper.env
ExecStart=$H/klippy-env/bin/python \$KLIPPER_ARGS
Restart=always
RestartSec=10
C
 cat > /etc/systemd/system/moonraker-$n.service <<C
[Unit]
Description=Moonraker ($label)
Documentation=https://moonraker.readthedocs.io/
Requires=network-online.target
After=network-online.target

[Install]
WantedBy=multi-user.target

[Service]
Type=simple
User=ender
SupplementaryGroups=moonraker-admin
RemainAfterExit=yes
WorkingDirectory=$H/moonraker
EnvironmentFile=$D/systemd/moonraker.env
ExecStart=$H/moonraker-env/bin/python \$MOONRAKER_ARGS
Restart=always
RestartSec=10
C
}
mk ender3s1 7125 "Ender 3 S1"; mk ender3v2 7126 "Ender 3 V2"
cat > /etc/polkit-1/rules.d/moonraker.rules <<'C'
// Allow Moonraker (user ender) to manage units, power and packages
polkit.addRule(function(action, subject) {
  if ((action.id == "org.freedesktop.systemd1.manage-units" ||
       action.id == "org.freedesktop.login1.power-off" ||
       action.id == "org.freedesktop.login1.power-off-multiple-sessions" ||
       action.id == "org.freedesktop.login1.reboot" ||
       action.id == "org.freedesktop.login1.reboot-multiple-sessions" ||
       action.id == "org.freedesktop.login1.halt" ||
       action.id == "org.freedesktop.login1.halt-multiple-sessions") &&
      subject.user == "ender") {
    return polkit.Result.YES;
  }
});
C
cat > $H/mainsail/config.json <<'C'
{
    "defaultLocale": "en",
    "defaultMode": "dark",
    "defaultTheme": "mainsail",
    "hostname": null,
    "port": null,
    "path": null,
    "instancesDB": "json",
    "instances": [
        { "hostname": "ender.local", "port": 7125 },
        { "hostname": "ender.local", "port": 7126 }
    ]
}
C
chown ender:ender $H/mainsail/config.json
install -m644 nginx-mainsail /etc/nginx/sites-available/mainsail
install -m644 common_vars.conf upstreams.conf /etc/nginx/conf.d/
rm -f /etc/nginx/sites-enabled/default; ln -sfn /etc/nginx/sites-available/mainsail /etc/nginx/sites-enabled/mainsail
install -m644 nginx-printers /etc/nginx/sites-available/printers; ln -sfn /etc/nginx/sites-available/printers /etc/nginx/sites-enabled/printers
nginx -t; systemctl enable -q nginx; systemctl restart nginx polkit
systemctl daemon-reload
systemctl enable -q --now moonraker-ender3s1 moonraker-ender3v2
systemctl enable -q klipper-ender3s1 klipper-ender3v2   # started separately, after checking USB
echo "INSTANCES-OK (Klipper is enabled but not started)"
