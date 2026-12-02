// focusmon: log system focus / activation / input-source events (no keystroke content).
// build: swiftc -O focusmon.swift -o focusmon
// usage: focusmon <target_pid> [ime_pid] [mark_file]
// Writes one line per change to stdout. Write a line into mark_file to label an experiment step.
import Cocoa
import ApplicationServices
import Carbon

setvbuf(stdout, nil, _IOLBF, 0)
let args = CommandLine.arguments
let targetPid = pid_t(args.count > 1 ? Int32(args[1])! : 0)
let imePid = pid_t(args.count > 2 ? Int32(args[2])! : 0)
let t0 = Date()
func log(_ s: String) { print(String(format: "%8.3f ", Date().timeIntervalSince(t0)) + s) }

func appName(_ pid: pid_t) -> String { NSRunningApplication(processIdentifier: pid)?.localizedName ?? "pid\(pid)" }
func inputSource() -> String {
    let src = TISCopyCurrentKeyboardInputSource().takeRetainedValue()
    if let p = TISGetInputSourceProperty(src, kTISPropertyInputSourceID) {
        return Unmanaged<CFString>.fromOpaque(p).takeUnretainedValue() as String
    }
    return "?"
}
func axAttr(_ el: AXUIElement, _ a: String) -> AnyObject? {
    var v: AnyObject?; return AXUIElementCopyAttributeValue(el, a as CFString, &v) == .success ? v : nil
}
func elDesc(_ el: AXUIElement?) -> String {
    guard let el = el else { return "nil" }
    let role = axAttr(el, kAXRoleAttribute) as? String ?? "?"
    var pid: pid_t = 0; AXUIElementGetPid(el, &pid)
    return "\(appName(pid)):\(role)#\(CFHash(el))"
}
let sys = AXUIElementCreateSystemWide()
func focusedApp() -> pid_t {
    guard let a = axAttr(sys, kAXFocusedApplicationAttribute) else { return 0 }
    var pid: pid_t = 0; AXUIElementGetPid(a as! AXUIElement, &pid); return pid
}
func frontPid() -> pid_t { NSWorkspace.shared.frontmostApplication?.processIdentifier ?? 0 }
func focusedElement(of pid: pid_t) -> AXUIElement? {
    let app = AXUIElementCreateApplication(pid)
    if let e = axAttr(app, kAXFocusedUIElementAttribute) { return (e as! AXUIElement) }
    return nil
}
func focusedWindow(of pid: pid_t) -> AXUIElement? {
    let app = AXUIElementCreateApplication(pid)
    if let e = axAttr(app, kAXFocusedWindowAttribute) { return (e as! AXUIElement) }
    return nil
}
func imeWindowsOnScreen() -> String {
    guard imePid > 0, let list = CGWindowListCopyWindowInfo([.optionOnScreenOnly], kCGNullWindowID) as? [[String: Any]] else { return "-" }
    let w = list.filter { ($0[kCGWindowOwnerPID as String] as? Int32) == imePid }
    return w.map { d -> String in
        let b = d[kCGWindowBounds as String] as? [String: Any] ?? [:]
        return "\(d[kCGWindowNumber as String] ?? 0)@\(b["Width"] ?? 0)x\(b["Height"] ?? 0)"
    }.joined(separator: ",")
}

// state polling
var last: [String: String] = [:]
func check(_ k: String, _ v: String) { if last[k] != v { log("STATE \(k): \(last[k] ?? "init") -> \(v)"); last[k] = v } }
var tick = 0
let userFront = frontPid()
log("start front=\(appName(userFront)) target=\(appName(targetPid)) ime=\(imePid)")
Timer.scheduledTimer(withTimeInterval: 0.004, repeats: true) { _ in
    tick += 1
    check("frontmost", appName(frontPid()))
    check("axFocusedApp", appName(focusedApp()))
    check("inputSource", inputSource())
    let fp = frontPid()
    check("frontFocusedEl", elDesc(focusedElement(of: fp)))
    check("frontFocusedWin", elDesc(focusedWindow(of: fp)))
    if targetPid > 0 {
        check("targetFocusedWin", elDesc(focusedWindow(of: targetPid)))
        check("targetFocusedEl", elDesc(focusedElement(of: targetPid)))
    }
    if tick % 10 == 0 { check("imeOnScreen", imeWindowsOnScreen()) }
}

// workspace notifications
let wnc = NSWorkspace.shared.notificationCenter
for n in [NSWorkspace.didActivateApplicationNotification, NSWorkspace.didDeactivateApplicationNotification] {
    wnc.addObserver(forName: n, object: nil, queue: .main) { note in
        let app = note.userInfo?[NSWorkspace.applicationUserInfoKey] as? NSRunningApplication
        log("WS \(n.rawValue) \(app?.localizedName ?? "?")")
    }
}
// distributed notifications about input sources / TSM
DistributedNotificationCenter.default().addObserver(forName: nil, object: nil, queue: .main) { note in
    let n = note.name.rawValue
    if n.contains("TIS") || n.contains("TSM") || n.contains("nput") || n.contains("Keyboard") || n.lowercased().contains("doubao") || n.contains("IMK") {
        log("DIST \(n) obj=\(note.object ?? "")")
    }
}
// AX observers on user's front app and target app
let axNotes = [kAXFocusedUIElementChangedNotification, kAXFocusedWindowChangedNotification, kAXMainWindowChangedNotification,
               kAXApplicationActivatedNotification, kAXApplicationDeactivatedNotification, kAXWindowCreatedNotification]
var observers: [AXObserver] = []
for pid in Set([userFront, targetPid]) where pid > 0 {
    var obs: AXObserver?
    let cb: AXObserverCallback = { _, el, note, refcon in
        let p = Int32(Int(bitPattern: refcon))
        log("AX[\(appName(p))] \(note) el=\(elDesc(el))")
    }
    guard AXObserverCreate(pid, cb, &obs) == .success, let o = obs else { log("observer fail \(pid)"); continue }
    let app = AXUIElementCreateApplication(pid)
    for n in axNotes { AXObserverAddNotification(o, app, n as CFString, UnsafeMutableRawPointer(bitPattern: Int(pid))) }
    CFRunLoopAddSource(CFRunLoopGetMain(), AXObserverGetRunLoopSource(o), .defaultMode)
    observers.append(o)
}
// marker file: write a line into it to mark experiment phases in the log
if args.count > 3 {
    let markPath = args[3]
    var lastMark = ""
    Timer.scheduledTimer(withTimeInterval: 0.05, repeats: true) { _ in
        if let m = try? String(contentsOfFile: markPath, encoding: .utf8), m != lastMark { lastMark = m; log("MARK \(m.trimmingCharacters(in: .whitespacesAndNewlines))") }
    }
}
RunLoop.main.run()
