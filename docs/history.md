# History

## 2026-12-26: the host stopped responding
After an `apt upgrade` and a reboot, the host disappeared from the network. The upgrade had replaced the kernel (6.18.64 → 7.3.11), DTB and u-boot. Nothing was written to the card after the reboot, so it probably failed very early in the boot.

**Cause not confirmed.** Kernel 7.3.11 itself works on this box: the new install runs it. Main suspect: the old card still had a boot script from February alongside the new kernel and u-boot.

## 2026-12-27: clean reinstall
- Backed up the old card and flashed Armbian 26.11.0-trunk.181 (Debian 13 minimal, kernel 7.3.11). An upgrade to trunk.182 with a reboot worked.
- Installed Klipper v0.14.0-20, Moonraker v0.11.0-35, Mainsail v2.20.0 and KIAUH.
- Only the two `printer.cfg` files came from the old install, by choice.
- Added ports 8001 and 8002 so the slicer can tell the printers apart.
- Tailscale was on the old install and was **not** reinstalled.
- Verified: full reboot, both printers connected, homing and BLTouch on both.
- Started calibrating, S1 first.

## 2026-12-29: one place for everything
- First parts modelled with the ClassCAD MCP, sliced from the command line and printed on the S1 in PETG.
- The S1 got a textured PEI sheet and the V2 a new bed. See [calibration.md](calibration.md).
- Moonraker read no metadata or thumbnails from G-code because `libtiff6` and `libxcb1` were missing on the host. Installed, and added to `setup/1-base.sh`.
- Slicer profiles, `slice.py`, `send-to-printer.py` and the modelling and printing guides were added here. With the same part, `slice.py` gives the same moves as the G-code of the first good print on the PEI sheet.
