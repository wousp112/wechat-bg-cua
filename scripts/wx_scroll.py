#!/usr/bin/env python3
"""Scroll the WeChat chat area with a short foreground switch.

WeChat for Mac only accepts wheel events while it is the active app.
This script activates WeChat for a moment, posts wheel events at a screen
point inside its window, then gives the foreground back to the app
that had it. The real pointer jumps to the point for a moment and is put back.

Usage: wx_scroll.py X Y [LINES]
  X, Y   screen point (points, top-left origin) inside the chat area;
         WeChat must be the top window at that point once it is active
  LINES  positive = show older messages, negative = newer (default 5)
Needs Accessibility permission for the app that runs it.
"""
import sys, time
from AppKit import NSWorkspace, NSRunningApplication, NSApplicationActivateIgnoringOtherApps
from Quartz import (CGPreflightPostEventAccess, CGEventCreateScrollWheelEvent,
                    kCGScrollEventUnitLine, CGEventSetLocation, CGEventPost,
                    kCGSessionEventTap, CGEventCreate, CGEventGetLocation,
                    CGWarpMouseCursorPosition, CGAssociateMouseAndMouseCursorPosition)

BUNDLE = "com.tencent.xinWeChat"

def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    x, y = float(sys.argv[1]), float(sys.argv[2])
    lines = int(sys.argv[3]) if len(sys.argv) > 3 else 5
    if not CGPreflightPostEventAccess():
        sys.exit("No Accessibility permission: macOS would drop the events.")
    apps = NSRunningApplication.runningApplicationsWithBundleIdentifier_(BUNDLE)
    if not apps:
        sys.exit("WeChat is not running.")
    wx = apps[0]
    prev = NSWorkspace.sharedWorkspace().frontmostApplication()
    switched = prev.processIdentifier() != wx.processIdentifier()
    if switched:
        wx.activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
        for _ in range(40):  # wait up to 1 s for activation
            if NSWorkspace.sharedWorkspace().frontmostApplication().processIdentifier() == wx.processIdentifier():
                break
            time.sleep(0.025)
        time.sleep(0.1)
    pointer = CGEventGetLocation(CGEventCreate(None))
    step = 1 if lines > 0 else -1
    for _ in range(abs(lines)):
        ev = CGEventCreateScrollWheelEvent(None, kCGScrollEventUnitLine, 1, step)
        CGEventSetLocation(ev, (x, y))
        # Session tap with an explicit location: the wheel goes to the window
        # at (x, y). It also moves the real pointer there, so the pointer is
        # put back below. Posting the same event to the pid
        # (CGEventPostToPid) does not scroll WeChat.
        CGEventPost(kCGSessionEventTap, ev)
        time.sleep(0.03)
    CGWarpMouseCursorPosition(pointer)
    CGAssociateMouseAndMouseCursorPosition(True)
    if switched:
        time.sleep(0.15)
        prev.activateWithOptions_(NSApplicationActivateIgnoringOtherApps)
    print(f"scrolled {lines} line(s) at ({x:.0f},{y:.0f}); foreground switched={switched}")

if __name__ == "__main__":
    main()
