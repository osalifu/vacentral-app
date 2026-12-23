#!/bin/bash
# Shows a Mac notification every Saturday at 9:00 AM: time to do the week's
# push messages with Claude (open Claude Code and say "weekly batch").
set -e
PLIST=~/Library/LaunchAgents/org.vacentral.weeklybatch.plist
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>org.vacentral.weeklybatch</string>
  <key>ProgramArguments</key><array>
    <string>/usr/bin/osascript</string><string>-e</string>
    <string>display notification "Open Claude Code and say: weekly batch. Chrome must be open and signed in to ChMeetings." with title "VA Central: this week's push messages" sound name "Glass"</string>
  </array>
  <key>StartCalendarInterval</key><dict>
    <key>Weekday</key><integer>6</integer><key>Hour</key><integer>9</integer><key>Minute</key><integer>0</integer>
  </dict>
</dict></plist>
PL
launchctl bootout gui/$(id -u) "$PLIST" 2>/dev/null || true
launchctl bootstrap gui/$(id -u) "$PLIST"
echo "Saturday 9 AM reminder installed."
