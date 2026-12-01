#!/usr/bin/env python3
"""Background trackpad-style (phased) scroll to one process, modeled on
WorkBuddy Computer Use's ScrollEvents.postPhasedToPid.

Usage: python3 -I phased_scroll.py <pid> <window_id> <screen_x> <screen_y> <dy_pixels> [chunks]
  screen_x/screen_y: global screen points (top-left origin) inside the target window.
  dy_pixels > 0 scrolls up (older content), < 0 scrolls down.

Only posts events with CGEventPostToPid. It never moves the real pointer,
never activates the app, never sends keys.
"""
import sys
import time

import Quartz as Q

F_TARGET_PID = 40          # kCGEventTargetUnixProcessID
F_WINDOW_NUMBER = 51       # window number (undocumented, written by WorkBuddy)
F_WIN_UNDER = 91           # kCGMouseEventWindowUnderMousePointer
F_WIN_CAN_HANDLE = 92      # kCGMouseEventWindowUnderMousePointerThatCanHandleThisEvent
F_IS_CONTINUOUS = 88       # kCGScrollWheelEventIsContinuous
F_SCROLL_PHASE = 99        # kCGScrollWheelEventScrollPhase: 1 began, 2 changed, 4 ended
F_SCROLL_COUNT = 100       # kCGScrollWheelEventScrollCount
F_MOMENTUM_PHASE = 123     # kCGScrollWheelEventMomentumPhase: 0 none

PHASE_BEGAN, PHASE_CHANGED, PHASE_ENDED = 1, 2, 4


def target(ev, pid, wid, pt):
    Q.CGEventSetLocation(ev, pt)
    Q.CGEventSetIntegerValueField(ev, F_TARGET_PID, pid)
    for f in (F_WINDOW_NUMBER, F_WIN_UNDER, F_WIN_CAN_HANDLE):
        Q.CGEventSetIntegerValueField(ev, f, wid)


def scroll_event(dy, phase, count):
    ev = Q.CGEventCreateScrollWheelEvent(None, Q.kCGScrollEventUnitPixel, 2, int(dy), 0)
    Q.CGEventSetIntegerValueField(ev, F_IS_CONTINUOUS, 1)
    Q.CGEventSetIntegerValueField(ev, F_SCROLL_PHASE, phase)
    Q.CGEventSetIntegerValueField(ev, F_SCROLL_COUNT, count)
    Q.CGEventSetIntegerValueField(ev, F_MOMENTUM_PHASE, 0)
    return ev


def main():
    if not Q.CGPreflightPostEventAccess():
        sys.exit("error: this process may not post events (grant Accessibility to the app that launched it)")
    pid, wid = int(sys.argv[1]), int(sys.argv[2])
    pt = Q.CGPointMake(float(sys.argv[3]), float(sys.argv[4]))
    dy = int(sys.argv[5])
    chunks = int(sys.argv[6]) if len(sys.argv) > 6 else 10

    # 1) "prime" mouse-moved event at the target point, posted to the pid only
    #    (WorkBuddy's postPrimeMove), so the app's hover target is the scroll view.
    mv = Q.CGEventCreateMouseEvent(None, Q.kCGEventMouseMoved, pt, Q.kCGMouseButtonLeft)
    target(mv, pid, wid, pt)
    Q.CGEventPostToPid(pid, mv)
    time.sleep(0.03)

    # 2) began / changed... with the delta split into chunks
    step = dy / chunks
    sent = 0
    for i in range(chunks):
        d = round(step * (i + 1)) - sent
        sent += d
        ev = scroll_event(d, PHASE_BEGAN if i == 0 else PHASE_CHANGED, i + 1)
        target(ev, pid, wid, pt)
        Q.CGEventPostToPid(pid, ev)
        time.sleep(0.016)

    # 3) ended, zero delta
    ev = scroll_event(0, PHASE_ENDED, chunks + 1)
    target(ev, pid, wid, pt)
    Q.CGEventPostToPid(pid, ev)
    print(f"posted phased scroll pid={pid} wid={wid} at=({pt.x},{pt.y}) dy={dy} chunks={chunks}")


if __name__ == "__main__":
    main()
