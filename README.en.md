[中文](README.md) | English

# wechat-bg-cua  (for WeChat for Mac 4.1.8)

### Bug reports and pull requests are welcome

Drive WeChat for Mac **in the background on the host** with [Cua Driver](https://github.com/trycua/cua): open chats and read messages from screenshots, without taking the foreground, moving your mouse, or running a VM. To read chat history, WeChat comes to the front for about 0.3 s and the previous app is restored.

**Cua Driver**:
[Get it here](https://github.com/trycua/cua)

**Docs**:
[Experiment log](docs/FINDINGS.md) |
[中文 README](README.md)

| Environment | Version |
| :----: | :--: |
|   OS   | [![macOS](https://img.shields.io/badge/macOS-27-white?logo=apple&logoColor=white)](https://www.apple.com/macos/) |
| WeChat | [![Wechat](https://img.shields.io/badge/WeChat-4.1.8-07c160?logo=wechat&logoColor=white)](https://mac.weixin.qq.com/) |
| Cua Driver | [![Cua Driver](https://img.shields.io/badge/Cua%20Driver-MCP-black)](https://github.com/trycua/cua) |
| Python | [![Python](https://img.shields.io/badge/Python-3.X-blue?logo=python&logoColor=white)](https://www.python.org/) **(only for `wx_scroll.py`; needs pyobjc)** |

## What it can do

| Capability | Condition | Evidence |
| :--- | :--- | :--- |
| Open a chat | ✅ Background | Real pointer on row A, background click on row B opens B: WeChat uses the event's coordinates, not the real pointer |
| Read messages | ✅ Screenshot | WeChat 4.x is built with Qt; chat content is not in the accessibility tree |
| Scroll chat history | ✅ Brief foreground | With WeChat in the background, wheel events do nothing even with the real pointer over the chat; with WeChat in front, they scroll even with the pointer in a far corner. Foreground is the key, not the pointer |
| Type | ⚠️ Current chat only | With WeChat in front and the caret in the search box, `type_text` still went into the open chat's input box; same with WeChat in the background |

## Get wechat-bg-cua
Terminal:
```shell
git clone https://github.com/wousp112/wechat-bg-cua.git
cd wechat-bg-cua
```
Check state before and after every action:
```shell
$ scripts/wx_state.sh
20:25:14 pid=4242 dumps=6 front=Terminal
```
The fields are time, WeChat pid, crash-dump count and frontmost app. If the pid changes or the dump count grows, stop.

## Examples
> [!NOTE]
> Install Cua Driver and grant it Accessibility and Screen Recording first. These are MCP calls from an agent; the CLI takes the same arguments.

**Log in to WeChat for Mac first**

```js
// Find the main window; note pid and window_id
list_windows({app: "WeChat"})

// Read messages from a screenshot
get_window_state({pid: 4242, window_id: 12345, include_accessibility_tree: false})

// Open a chat with a background click: x, y are pixel coordinates of the row in the last screenshot
run_steps({
  pid: 4242, window_id: 12345, delivery_mode: "background",
  steps: [{tool: "click", args: {x: 300, y: 387}}],
  observe: {include_screenshot: true, include_accessibility_tree: false}
})
// The driver replies "effect not verified". Check the returned screenshot; click again if the chat did not open
```

**Scroll chat history**: `delivery_mode: "foreground"` keeps WeChat in front for about 0.3 s, then restores the previous app; the real pointer does not move:

```js
scroll({pid: 4242, window_id: 12345, x: 750, y: 460, direction: "up", amount: 5, delivery_mode: "foreground"})
```

Without Cua Driver, use the script (x, y is a screen point in the chat area, in points; positive shows older messages):

```shell
python3 scripts/wx_scroll.py 1116 262 5
```

The script keeps WeChat in front for about 1.5 s; the real pointer jumps to (x, y) and is put back.

## How it works

**How WeChat detects automation.** WeChat's main library imports `CGEventTapCreateForPid`, `CGEventGetIntegerValueField` and `proc_pidpath`: it can tap input events sent to itself, read each event's source process, and look up that program's path. In community reports, WeChat force-quits computer-use agents and logs them out mostly at the moment they type.

**How the background click works.** A Cua Driver background click has two parts:
1. Make WeChat believe its window is active without raising it (the traffic-light buttons turn from grey to colored).
2. Post the mouse events straight to WeChat's process (`SLEventPostToPid`), not through the real pointer, so your mouse does not move.

Tencent's WorkBuddy computer-use plugin (MIT licensed) does the same kind of thing; its log calls it "FS bare delivery": `SLPSSetFrontProcessWithOptions` + `CGEventPostToPid`, with the target pid and window number written into the event.

**Why scrolling needs the foreground.** WeChat handles wheel events only while it is the frontmost app. Making its window believe it is active, as the background click does, is not enough.

The delivery route matters too: with WeChat in front, wheel events posted to its process (`CGEventPostToPid`) do nothing, while wheel events posted to the session event stream (`kCGSessionEventTap`) with a location scroll. Cua Driver's `scroll` in foreground mode also works.

WorkBuddy's scroll tool calls itself "background only" and picks per app between setting an AX value, per-process delivery and phased scrolling. But in its 30 November session, every scroll that provably worked came right after it ran `open -b com.tencent.xinWeChat` to bring WeChat to the front.

**Why typing goes to the current chat.** Likely cause: before posting keys to the process, `type_text` makes the window believe it is active, and when the WeChat window becomes active it gives focus back to the current chat's input box. This happens with WeChat in front too. So `type_text` only types into the chat that is open; it cannot be used for search.

## Why you don't need a VM

The other approach puts WeChat inside a macOS VM (Tart) and lets the agent take screenshots, click, scroll and paste over VNC ([source](https://github.com/lycfyi/yskills/blob/main/docs/vnc-agent-desktop.md)).

| | Host (this repo) | VM + VNC |
| :--- | :--- | :--- |
| Resources | Nothing extra | A VM (the source uses 4 cores / 8 GB) |
| Disruption | Clicks and reading do not take the foreground or move the mouse; scrolling puts WeChat in front for about 0.3 s | Fully isolated; the host is untouched |
| Login | Your everyday WeChat | One account, one desktop login: signing in inside the VM logs the host out |
| Scrolling | Brief foreground, 5 notches at a time | Works but slowly: the source says one notch is about 1 px |
| Typing | Current chat only | Pastes Chinese from the clipboard |

To read messages and open chats, the host is lighter: no extra VM, no second login. To fully isolate your everyday WeChat, use a VM.

## FAQ

**Q: Can it read chat history?**
A: Yes; see [Examples](#examples). To jump to the latest messages you can also background-click the "N new messages" button, or reopen the chat to return to the bottom.

**Q: Can it auto-reply or mass-message?**
A: Not recommended. Background typing goes into the current chat, and one extra Return sends it. To send a message, confirm the chat from a screenshot and let a human press Send.

**Q: `wx_scroll.py` does nothing?**
A: The terminal or IDE that launches it needs Accessibility permission, or macOS silently drops the events; the script checks this first. Also make sure (x, y) is inside the WeChat window and no other window covers that point once WeChat is in front.

**Q: Does it work with WeChat for Windows?**
A: No. This repo targets WeChat for Mac 4.1.8 only.

## Notes
- **Confirm the current chat before typing.** Do not use background typing for search or navigation, and never let an agent press Return.
- **Check the screenshot after each click.** The driver does not verify clicks; click again if the chat did not open.
- **Screenshots contain your chats.** Think before sending them to a cloud model.
- Tested only on WeChat for Mac 4.1.8; a WeChat update may break this.

## Contact

Questions or new findings: open an [Issue](https://github.com/wousp112/wechat-bg-cua/issues).

## Finally
If this helps you, please give it a Star. If you are researching the same problem, switch Unwatch to Watching (top right) to get notified when the findings are updated. Thank you!

## Disclaimer
This code is for learning and discussing macOS background input techniques only. Do not use it in production, for illegal purposes or commercially. Automating a personal WeChat account may violate WeChat's terms of service and get the account restricted or banned; you bear the risk. The author is not responsible for any legal disputes arising from its use.
