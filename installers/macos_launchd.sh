#!/usr/bin/env bash
# Install J.A.R.V.I.S. 2.0 as a silent macOS LaunchAgent
set -e
JARVIS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="$(which python3)"
PLIST=~/Library/LaunchAgents/com.jarvis.daemon.plist

mkdir -p ~/Library/LaunchAgents
cat > "${PLIST}" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>com.jarvis.daemon</string>
  <key>ProgramArguments</key>
  <array>
    <string>${PYTHON_BIN}</string>
    <string>${JARVIS_DIR}/main.py</string>
  </array>
  <key>WorkingDirectory</key><string>${JARVIS_DIR}</string>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
</dict>
</plist>
EOF

launchctl unload "${PLIST}" 2>/dev/null || true
launchctl load "${PLIST}"
echo "J.A.R.V.I.S. 2.0 is now running silently on macOS."
