#!/bin/sh
# Print a one-line safety snapshot before/after every WeChat action:
# time, WeChat pid, crash-dump count, frontmost app.
# If the pid changes or the dump count grows, stop.
CRASH_DIR="$HOME/Library/Containers/com.tencent.xinWeChat/Data/Documents/app_data/crashinfo/completed"
PID=$(pgrep -f "WeChat.app/Contents/MacOS/WeChat$" | head -1)
DUMPS=$(ls "$CRASH_DIR" 2>/dev/null | wc -l | tr -d ' ')
# lsappinfo does not need Automation permission (osascript may hang on a prompt).
FRONT=$(lsappinfo info -only name "$(lsappinfo front)" | head -1 | cut -d'"' -f2)
echo "$(date '+%H:%M:%S') pid=${PID:-none} dumps=$DUMPS front=$FRONT"
