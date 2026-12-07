#!/usr/bin/env bash
# One-command setup on Raspberry Pi OS Bookworm:  bash App/install.sh
# Installs the packages, makes the Python environment, flashes the Pico if one is plugged in
set -euo pipefail
cd "$(dirname "$0")"

echo "== 1/4 System packages"
sudo apt update
sudo apt install -y python3-picamera2 python3-opencv python3-numpy python3-venv ffmpeg

echo "== 2/4 Python environment"
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -q -r requirements.txt mpremote

echo "== 3/4 Pico firmware"
if ls /dev/ttyACM* >/dev/null 2>&1; then
  F=../Firmware
  .venv/bin/mpremote cp "$F/protocol.py" "$F/motion.py" "$F/pins.py" : \
    && .venv/bin/mpremote cp "$F/main.py" :main.py \
    && .venv/bin/mpremote reset \
    && echo "Pico flashed." \
    || echo "Could not flash the Pico (is MicroPython installed on it?). Skipping."
else
  echo "No Pico on USB. Plug it in and run this script again, or flash by hand (Firmware/README.md)."
fi

echo "== 4/4 Start on boot (optional)"
read -r -p "Run the scanner automatically at boot? [y/N] " yn
if [[ "$yn" =~ ^[Yy] ]]; then
  sudo tee /etc/systemd/system/super8.service >/dev/null <<UNIT
[Unit]
Description=Super 8 scanner web app
After=network.target

[Service]
User=$USER
WorkingDirectory=$PWD
ExecStart=$PWD/.venv/bin/python -m app
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
  sudo systemctl daemon-reload
  sudo systemctl enable --now super8.service
  echo "Started. Log: journalctl -u super8 -f"
fi

echo
echo "Done. Check the hardware:   cd App && .venv/bin/python tools/check.py"
echo "Then open:                  http://$(hostname).local:8000"
