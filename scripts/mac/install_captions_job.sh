#!/bin/bash
# Daily job on the church Mac: fetch sermon captions at 9:00 AM (and on wake if the Mac was asleep at 9).
# Install:   bash scripts/mac/install_captions_job.sh
# Remove:    launchctl bootout gui/$(id -u)/org.vacentral.captions; rm ~/Library/LaunchAgents/org.vacentral.captions.plist
set -euo pipefail
HOME_DIR="$HOME/Library/Application Support/VACentral"
REPO="$HOME_DIR/vacentral-app"
PLIST="$HOME/Library/LaunchAgents/org.vacentral.captions.plist"
mkdir -p "$HOME_DIR" "$HOME/Library/LaunchAgents"
[ -d "$REPO/.git" ] || git clone -q https://github.com/osalifu/vacentral-app.git "$REPO"
PY=$(command -v python3)
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>org.vacentral.captions</string>
  <key>ProgramArguments</key><array><string>$PY</string><string>$REPO/scripts/fetch_captions.py</string></array>
  <key>EnvironmentVariables</key><dict><key>PATH</key><string>/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin</string></dict>
  <key>StartCalendarInterval</key><array>
    <dict><key>Hour</key><integer>9</integer><key>Minute</key><integer>0</integer></dict>
    <dict><key>Hour</key><integer>15</integer><key>Minute</key><integer>0</integer></dict>
  </array>
  <key>StandardOutPath</key><string>$HOME_DIR/captions.log</string>
  <key>StandardErrorPath</key><string>$HOME_DIR/captions.log</string>
</dict></plist>
PL
launchctl bootout "gui/$(id -u)/org.vacentral.captions" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "Installed. Runs daily at 9:00 and 15:00. Log: $HOME_DIR/captions.log"
