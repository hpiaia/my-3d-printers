#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
step(){ echo "### $(date +%T) $*"; }
step base
apt-mark hold linux-image-current-rockchip linux-dtb-current-rockchip linux-u-boot-rk322x-box-current
timedatectl set-timezone America/Sao_Paulo
hostnamectl set-hostname ender
sed -i 's/\brk322x-box\b/ender/g' /etc/hosts; grep -qw ender /etc/hosts || echo "127.0.1.1 ender" >> /etc/hosts
getent group moonraker-admin >/dev/null || groupadd -r moonraker-admin
id ender >/dev/null 2>&1 || adduser --disabled-password --gecos "" ender
usermod -aG sudo,dialout,tty,video,plugdev,netdev,moonraker-admin ender
rm -f /root/.not_logged_in_yet
step apt
apt-get update -q
apt-get install -y -q --no-install-recommends git curl unzip nginx-light avahi-daemon libnss-mdns python3-venv python3-virtualenv virtualenv python3-dev libffi-dev build-essential pkg-config zlib1g-dev libjpeg-dev libopenjp2-7 libtiff6 libxcb1 libsodium-dev iproute2 polkitd rsync vim-tiny ca-certificates
systemctl enable --now avahi-daemon
step clone
cd /home/ender
c(){ [ -d "$2" ] || sudo -u ender git clone -q "$1" "$2"; }
c https://github.com/Klipper3d/klipper klipper & a=$!
c https://github.com/Arksine/moonraker moonraker & b=$!
c https://github.com/mainsail-crew/mainsail-config.git mainsail-config & d=$!
c https://github.com/dw-0/kiauh.git kiauh & e=$!
( [ -f mainsail/index.html ] || { sudo -u ender mkdir -p mainsail; sudo -u ender curl -fsSL --retry 5 -o /tmp/mainsail.zip https://github.com/mainsail-crew/mainsail/releases/latest/download/mainsail.zip; sudo -u ender unzip -qo /tmp/mainsail.zip -d mainsail; } ) & f=$!
for p in $a $b $d $e $f; do wait $p; done
step venvs
v(){ sudo -u ender -H python3 -m venv "$1"; sudo -u ender -H "$1/bin/pip" install -q --prefer-binary --extra-index-url https://www.piwheels.org/simple -U pip wheel setuptools; sudo -u ender -H "$1/bin/pip" install -q --prefer-binary --extra-index-url https://www.piwheels.org/simple -r "$2"; }
v klippy-env klipper/scripts/klippy-requirements.txt
step klippy-env ok
v moonraker-env moonraker/scripts/moonraker-requirements.txt
step BASE-OK
