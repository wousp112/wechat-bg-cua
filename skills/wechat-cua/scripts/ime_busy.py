#!/usr/bin/env python3
"""Detect whether the user is typing or dictating with an input method right now.

Reads only public on/off signals, no text and no user dictionary:
  - keyboard idle time (seconds since the last key press, system-wide)
  - on-screen windows of the input method process (candidate bar / voice panel)
  - whether the input method process is recording from the microphone
  - the ID of the current keyboard input source

Usage:
  python3 ime_busy.py                    # print one JSON status, exit 0 idle / 1 busy
  python3 ime_busy.py --wait             # block until idle, exit 0; exit 2 on timeout
  python3 ime_busy.py --wait --quiet 3 --timeout 120 --ime DoubaoIme

Only system python3 (ctypes) is needed.
"""
import argparse
import ctypes
import ctypes.util
import json
import subprocess
import sys
import time

cf = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreFoundation"))
cg = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreGraphics"))
ca = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreAudio"))
carbon = ctypes.cdll.LoadLibrary(ctypes.util.find_library("Carbon"))

vp = ctypes.c_void_p
cf.CFArrayGetCount.restype = ctypes.c_long
cf.CFArrayGetCount.argtypes = [vp]
cf.CFArrayGetValueAtIndex.restype = vp
cf.CFArrayGetValueAtIndex.argtypes = [vp, ctypes.c_long]
cf.CFDictionaryGetValue.restype = vp
cf.CFDictionaryGetValue.argtypes = [vp, vp]
cf.CFStringCreateWithCString.restype = vp
cf.CFStringCreateWithCString.argtypes = [vp, ctypes.c_char_p, ctypes.c_uint32]
cf.CFStringGetCString.restype = ctypes.c_bool
cf.CFStringGetCString.argtypes = [vp, ctypes.c_char_p, ctypes.c_long, ctypes.c_uint32]
cf.CFNumberGetValue.restype = ctypes.c_bool
cf.CFNumberGetValue.argtypes = [vp, ctypes.c_int, vp]
cf.CFRelease.argtypes = [vp]
cg.CGWindowListCopyWindowInfo.restype = vp
cg.CGWindowListCopyWindowInfo.argtypes = [ctypes.c_uint32, ctypes.c_uint32]
cg.CGEventSourceSecondsSinceLastEventType.restype = ctypes.c_double
cg.CGEventSourceSecondsSinceLastEventType.argtypes = [ctypes.c_int, ctypes.c_uint32]
carbon.TISCopyCurrentKeyboardInputSource.restype = vp
carbon.TISGetInputSourceProperty.restype = vp
carbon.TISGetInputSourceProperty.argtypes = [vp, vp]

UTF8 = 0x08000100
kCFNumberSInt64Type = 4
kCFNumberDoubleType = 13


def cfstr(s):
    return cf.CFStringCreateWithCString(None, s.encode(), UTF8)


def pystr(ref):
    if not ref:
        return None
    buf = ctypes.create_string_buffer(1024)
    return buf.value.decode() if cf.CFStringGetCString(ref, buf, 1024, UTF8) else None


def pynum(ref, kind=kCFNumberSInt64Type):
    if not ref:
        return None
    out = ctypes.c_double() if kind == kCFNumberDoubleType else ctypes.c_int64()
    return out.value if cf.CFNumberGetValue(ref, kind, ctypes.byref(out)) else None


K_PID, K_NUM, K_LAYER, K_BOUNDS = cfstr("kCGWindowOwnerPID"), cfstr("kCGWindowNumber"), cfstr("kCGWindowLayer"), cfstr("kCGWindowBounds")
K_W, K_H = cfstr("Width"), cfstr("Height")


def keyboard_idle():
    # kCGEventSourceStateHIDSystemState=1; kCGEventKeyDown=10, kCGEventFlagsChanged=12.
    # Meant to count the user's own key presses. Whether keys a Cua Driver posts to one pid
    # also reset it has not been tested.
    return min(cg.CGEventSourceSecondsSinceLastEventType(1, 10),
               cg.CGEventSourceSecondsSinceLastEventType(1, 12))


def onscreen_windows(pid):
    arr = cg.CGWindowListCopyWindowInfo(1, 0)  # kCGWindowListOptionOnScreenOnly
    out = []
    if not arr:
        return out
    for i in range(cf.CFArrayGetCount(arr)):
        d = cf.CFArrayGetValueAtIndex(arr, i)
        if pynum(cf.CFDictionaryGetValue(d, K_PID)) != pid:
            continue
        b = cf.CFDictionaryGetValue(d, K_BOUNDS)
        out.append({
            "window_id": pynum(cf.CFDictionaryGetValue(d, K_NUM)),
            "layer": pynum(cf.CFDictionaryGetValue(d, K_LAYER)),
            "w": pynum(cf.CFDictionaryGetValue(b, K_W), kCFNumberDoubleType),
            "h": pynum(cf.CFDictionaryGetValue(b, K_H), kCFNumberDoubleType),
        })
    cf.CFRelease(arr)
    return out


class Addr(ctypes.Structure):
    _fields_ = [("selector", ctypes.c_uint32), ("scope", ctypes.c_uint32), ("element", ctypes.c_uint32)]


def fourcc(s):
    return int.from_bytes(s.encode(), "big")


ca.AudioObjectGetPropertyDataSize.argtypes = [ctypes.c_uint32, ctypes.POINTER(Addr), ctypes.c_uint32, vp, ctypes.POINTER(ctypes.c_uint32)]
ca.AudioObjectGetPropertyData.argtypes = [ctypes.c_uint32, ctypes.POINTER(Addr), ctypes.c_uint32, vp, ctypes.POINTER(ctypes.c_uint32), vp]
GLOB = fourcc("glob")


def mic_pids():
    """PIDs of processes recording from an input device right now (macOS 14+)."""
    addr = Addr(fourcc("prs#"), GLOB, 0)
    size = ctypes.c_uint32(0)
    if ca.AudioObjectGetPropertyDataSize(1, ctypes.byref(addr), 0, None, ctypes.byref(size)) != 0:
        return None
    n = size.value // 4
    objs = (ctypes.c_uint32 * n)()
    if ca.AudioObjectGetPropertyData(1, ctypes.byref(addr), 0, None, ctypes.byref(size), objs) != 0:
        return None
    pids = []
    for o in objs:
        running = ctypes.c_uint32(0)
        sz = ctypes.c_uint32(4)
        a = Addr(fourcc("piri"), GLOB, 0)
        if ca.AudioObjectGetPropertyData(o, ctypes.byref(a), 0, None, ctypes.byref(sz), ctypes.byref(running)) != 0 or not running.value:
            continue
        pid = ctypes.c_int32(0)
        sz = ctypes.c_uint32(4)
        a = Addr(fourcc("ppid"), GLOB, 0)
        if ca.AudioObjectGetPropertyData(o, ctypes.byref(a), 0, None, ctypes.byref(sz), ctypes.byref(pid)) == 0:
            pids.append(pid.value)
    return pids


def input_source():
    src = carbon.TISCopyCurrentKeyboardInputSource()
    if not src:
        return None
    key = vp.in_dll(carbon, "kTISPropertyInputSourceID")
    sid = pystr(carbon.TISGetInputSourceProperty(src, key))
    cf.CFRelease(src)
    return sid


def ime_pid(name):
    r = subprocess.run(["pgrep", "-x", name], capture_output=True, text=True)
    pids = [int(p) for p in r.stdout.split()]
    return pids[0] if pids else None


def status(ime, quiet, min_side):
    pid = ime_pid(ime)
    idle = keyboard_idle()
    panels = [w for w in onscreen_windows(pid) if (w["w"] or 0) >= min_side and (w["h"] or 0) >= min_side] if pid else []
    mics = mic_pids()
    reasons = []
    if idle < quiet:
        reasons.append(f"key pressed {idle:.1f}s ago")
    if panels:
        reasons.append(f"{ime} window on screen")
    if pid and mics and pid in mics:
        reasons.append(f"{ime} is recording from the microphone")
    return {
        "busy": bool(reasons),
        "reasons": reasons,
        "keyboard_idle_s": round(idle, 2),
        "ime_pid": pid,
        "ime_windows_on_screen": panels,
        "ime_recording": bool(pid and mics and pid in mics),
        "input_source": input_source(),
        "time": time.strftime("%H:%M:%S"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ime", default="DoubaoIme", help="input method process name (pgrep -x)")
    ap.add_argument("--quiet", type=float, default=3.0, help="seconds without a key press that count as idle")
    ap.add_argument("--min-side", type=float, default=8.0, help="ignore IME windows smaller than this (points)")
    ap.add_argument("--wait", action="store_true", help="block until idle")
    ap.add_argument("--timeout", type=float, default=120.0)
    a = ap.parse_args()
    if not a.wait:
        s = status(a.ime, a.quiet, a.min_side)
        print(json.dumps(s, ensure_ascii=False))
        sys.exit(1 if s["busy"] else 0)
    deadline = time.time() + a.timeout
    while True:
        s = status(a.ime, a.quiet, a.min_side)
        if not s["busy"]:
            # confirm once more after a short pause, so a pause between two words is not taken as idle
            time.sleep(0.5)
            s = status(a.ime, a.quiet, a.min_side)
            if not s["busy"]:
                print(json.dumps(s, ensure_ascii=False))
                sys.exit(0)
        if time.time() > deadline:
            s["timeout"] = True
            print(json.dumps(s, ensure_ascii=False))
            sys.exit(2)
        time.sleep(0.25)


if __name__ == "__main__":
    main()
