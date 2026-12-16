#!/usr/bin/env bash
# Install J.A.R.V.I.S. 2.0 as a silent background systemd user service (Linux / Raspberry Pi OS)
set -e
JARVIS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="$(which python3)"

mkdir -p ~/.config/systemd/user
cat > ~/.config/systemd/user/jarvis.service <<EOF
[Unit]
Description=J.A.R.V.I.S. 2.0 Silent AI Daemon
After=network-online.target sound.target

[Service]
Type=simple
WorkingDirectory=${JARVIS_DIR}
ExecStart=${PYTHON_BIN} ${JARVIS_DIR}/main.py
Restart=always
RestartSec=3

[Install]
WantedBy=default.target
EOF

systemctl --user daemon-reload
systemctl --user enable --now jarvis.service
echo "J.A.R.V.I.S. 2.0 is now running silently in the background."
