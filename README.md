# wechat-bg-cua

English | [中文](README.zh-CN.md)

Drive the macOS WeChat desktop app **in the background on the host** with [Cua Driver](https://github.com/trycua/cua): click and read via screenshots, without taking the foreground and without moving the real pointer. This repo is a set of tested notes plus a few small scripts, not a finished tool.

> **Status: draft.** Background clicking and reading are verified on a real machine. Background scrolling **does not work yet**. Background typing is **not recommended** (see Known limitations).

## Results at a glance

| Capability | Result | Evidence |
|---|---|---|
| Background click (open a chat) | ✅ Works, usually on the first try | 6 background clicks to open chats, 4 landed (the 2 misses were the earliest); 0 logouts overall |
| Read messages | ✅ Screenshots only | WeChat 4.x is built with Qt; chat content is not in the accessibility tree |
| Background scroll (Cua Driver wheel) | ❌ Ignored by WeChat | No movement, whether or not the window is "active" |
| Background scroll (phased, trackpad-style) | ❓ Inconclusive | `scripts/phased_scroll.py` fails even with WeChat in front, where Cua Driver succeeds. Either the script has a bug or WeChat rejects these events; not yet separated |
| Foreground scroll (WeChat in front, real pointer over the chat) | ✅ Cua Driver's scroll works | But that is no longer background |
| Background typing | ⚠️ Text lands in the **currently open chat's** input box | One test: the search box was clicked, but the text went into the chat input |
| Forced logout | 0 during testing | Small sample; not proof of long-term safety |

Test setup: macOS 27, WeChat for Mac 4.1.8, Cua Driver (shared daemon, called over MCP).

## How it works

### Why WeChat kicks automation tools out

WeChat's main library imports `CGEventTapCreateForPid`, `CGEventGetIntegerValueField` and `proc_pidpath`. So it can tap input events sent to itself, read their fields (one of them is the source process), and look up the source executable's path. Users report that some computer-use agents get WeChat force-quit and logged out, **most often at the moment they type**.

### What a Cua Driver background click does

A Cua Driver background pixel click has two parts:

1. **Focus without raise.** WeChat is made to believe its window is active, but the window is not brought to the front and keyboard focus is not stolen. You can see it: the traffic-light buttons turn from grey to colored.
2. **Per-process delivery.** The mouse events are posted straight to WeChat's process (`SLEventPostToPid`), not through the real pointer, so the user's mouse does not move.

Tencent's WorkBuddy computer-use plugin (MIT licensed) uses the same family of techniques; its log calls it "FS bare delivery": `SLPSSetFrontProcessWithOptions` + `CGEventPostToPid`, plus target-pid and window-number fields.

We verified that WeChat uses the **coordinates in the event**, not the real pointer position: with the real pointer resting on row A, a background click on row B opened B.

### Why scrolling is different

Cua Driver's scroll posts plain mouse-wheel events with no phase. With WeChat in the background they are ignored, even right after a background click has made the window active. With WeChat in front and the real pointer over the chat, the same events scroll fine, so the event type alone is not the problem.

WorkBuddy has a separate "phased scroll" path for WeChat (WeChat is the only app on its scroll allow-list). From its binary:

1. Post one mouse-moved event to the process at the target point.
2. Split the delta into chunks and post pixel-unit wheel events one by one. Field 88 = 1 (continuous), field 99 = phase (1 began for the first chunk, 2 changed after that), field 123 = 0 (no momentum).
3. Finish with an empty event whose phase is 4 (ended).

`scripts/phased_scroll.py` is a standalone script following that recipe. **For now it does not scroll WeChat even with WeChat in front, while Cua Driver does in the same state. Two explanations are not yet separated: a bug in the script, or WeChat rejecting continuous phased events.** It differs from Cua Driver in the posting API (`CGEventPostToPid` vs SkyLight's `SLEventPostToPid`) and in the leading mouse-moved event; not yet investigated. In WorkBuddy's own session log, each of its scrolls either came right after it brought WeChat to the foreground or has no screenshot proving it moved anything, so it does not prove background scrolling works either.

## Why you don't need a virtual machine

Another approach in the community puts WeChat inside a macOS VM (Tart) and lets the agent drive it over VNC: screenshots, clicks, scrolling, paste ([source](https://github.com/lycfyi/yskills/blob/main/docs/vnc-agent-desktop.md)). Both approaches have trade-offs:

| | Host, background (this repo) | VM + VNC |
|---|---|---|
| Resources | Nothing extra | A full VM (the source uses 4 cores / 8 GB; discussion on X puts the first image download at about 25 GB, not stated in the source) |
| Disruption to the user | Does not take the foreground or move the mouse; you keep using the computer | Fully isolated; the host is untouched |
| Login | Your everyday WeChat | One account, one desktop login: signing in inside the VM logs the host WeChat out |
| Click reliability | Usually first try; confirm with a screenshot | The source reports 19 of 20 read-only tasks read correctly |
| Scrolling | Not possible in the background; works with WeChat in front | Works, but slowly: the source says one wheel notch is about 1 px, so it takes hundreds of notches with pauses |
| Typing | Lands in the current chat; high risk | The source pastes Chinese from the clipboard; Return only through a send tool that asks a human every time |
| Detection | WeChat can see the events' source process | (Inference) VM input comes from the screen-sharing service, not an agent process; the source still warns to keep volume low and confirm outgoing messages |

Our take: today the host-background approach can only "open a chat and read the current screen". Reading history needs scrolling, and background scrolling does not work yet. Within that scope it is lighter: no second machine and no second login. To read history, type, or fully isolate your everyday WeChat, a VM is more complete. Neither approach guarantees you will not be flagged.

## Usage

Prerequisite: Cua Driver installed, with Accessibility and Screen Recording granted. Examples use MCP tool names; the CLI takes the same arguments.

1. Find the window: `list_windows({app: "WeChat"})`. Note the `pid` and the main window's `window_id`.
2. Read messages from a screenshot: `get_window_state({pid, window_id, include_accessibility_tree: false})`. The accessibility tree is empty for chat content.
3. Open a chat with a background click, using pixel coordinates from that screenshot:

   ```json
   {"tool": "run_steps", "args": {
     "pid": 4242, "window_id": 12345, "delivery_mode": "background",
     "steps": [{"tool": "click", "args": {"x": 300, "y": 387}}],
     "observe": {"include_screenshot": true, "include_accessibility_tree": false}
   }}
   ```

   The driver will say "effect not verified". That is expected. **Always check the returned screenshot**, and click again if the chat did not open.
4. Run `scripts/wx_state.sh` before and after every action. It prints the time, WeChat's pid, the crash-dump count and the frontmost app. If the pid changes or the dump count grows, stop.

## Known limitations

- **Background typing goes to the wrong place.** In our test, a background click on the search box gave it focus (visible in the screenshot), yet the following background typing went into the currently open chat's input box. Our guess: every background action makes the window "active" again, and WeChat hands focus back to the chat input whenever its window becomes active. One extra Return would send the text to the wrong person. **Do not use background typing for search or navigation.**
- **Background scrolling does not work yet.** With WeChat in the background, Cua Driver's scroll is ignored (clicks work); with WeChat in front and the real pointer over the chat, it scrolls. Whether the key is "frontmost" or "real pointer position" is not yet separated. The phased-scroll script fails even in the foreground for an undetermined reason (script bug or WeChat rejecting it), so it is not evidence either way. Workarounds: click the "N new messages" button to jump to the latest; reopen the chat to return to the bottom. The app that launches the script (terminal or IDE) needs Accessibility permission, or macOS silently drops `CGEventPostToPid`; the script checks this first.
- **Clicks occasionally do not land.** Our first two background clicks did nothing, for reasons we did not pin down (candidates: window state left by another tool, a changed window position). Always confirm with a screenshot.
- **Reading is screenshot-only.** For text, run OCR or a vision model yourself. Screenshots contain your private chats; think before sending them to a cloud model.
- Tested on one machine and one WeChat version (4.1.8). A WeChat update may break this.

## Risks

- Automating a personal WeChat account may violate WeChat's terms of service, and the account may be restricted or banned. **Use at your own risk.**
- No logouts during testing does not mean long-term or high-volume use is safe. Do not use this for bulk friend requests, mass messaging or marketing.
- Never let an agent press Return to send. If a message must be sent, check a screenshot and have a human confirm.
- Test with a secondary account first.

## Files

- `scripts/wx_state.sh`: a one-line state snapshot (time, WeChat pid, crash-dump count, frontmost app).
- `scripts/phased_scroll.py`: background trackpad-style phased scroll (experimental: it fails even in the foreground, cause undetermined; investigation welcome).
- `docs/FINDINGS.md`: the sanitized experiment log.

## License

MIT
