[中文](README.md) | English

# wechat-bg-cua  (for WeChat for Mac 4.1.8)

### Bug reports and pull requests are welcome

Drive WeChat for Mac **in the background on the host** with [Cua Driver](https://github.com/trycua/cua): open chats and read messages from screenshots, without taking the foreground, moving your mouse, or running a VM. To read chat history, bring WeChat to the front and scroll.

**In the background, only opening chats is confirmed to work.** Scrolling needs the foreground, and typing goes into the current chat's input box. Testing was very limited; see [Notes](#notes).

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
| Python | [![Python](https://img.shields.io/badge/Python-3.X-blue?logo=python&logoColor=white)](https://www.python.org/) **(only for the experimental script; needs pyobjc)** |

## What it can do

| Capability | Condition | Evidence |
| :--- | :--- | :--- |
| Open a chat | ✅ Background | 4 of 6 landed on the first try (the 2 misses were the earliest); real pointer on row A, background click on row B opens B |
| Read messages | ✅ Screenshot | WeChat 4.x is built with Qt; chat content is not in the accessibility tree |
| Scroll chat history | ⚠️ Foreground only | With WeChat in the background it does not move (4 tries); with WeChat in front and the real pointer over the chat, `scroll` works (2 tries). Switching the foreground and moving the real pointer is no longer background |
| Type | ⚠️ Don't | Single test: after a background click on the search box, typed text went into the open chat's input box |
| Forced logout | 0 during testing | Small sample; not proof of long-term safety |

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

**Scroll chat history**: bring WeChat to the front, rest the real pointer over the chat, then scroll:

```js
scroll({pid: 4242, window_id: 12345, x: 750, y: 460, direction: "up", amount: 3})
```

## How it works

**How WeChat detects automation.** WeChat's main library imports `CGEventTapCreateForPid`, `CGEventGetIntegerValueField` and `proc_pidpath`: it can tap input events sent to itself, read each event's source process, and look up that program's path. In community reports, WeChat force-quits computer-use agents and logs them out mostly at the moment they type.

**How the background click works.** A Cua Driver background click has two parts:
1. Make WeChat believe its window is active without raising it (the traffic-light buttons turn from grey to colored).
2. Post the mouse events straight to WeChat's process (`SLEventPostToPid`), not through the real pointer, so your mouse does not move.

Tencent's WorkBuddy computer-use plugin (MIT licensed) does the same kind of thing; its log calls it "FS bare delivery": `SLPSSetFrontProcessWithOptions` + `CGEventPostToPid`, with the target pid and window number written into the event.

**Why scrolling needs the foreground.** After a background click makes the window active, the same wheel events still do nothing; with WeChat in front and the real pointer over the chat, they scroll. WeChat is stricter about wheel events than about clicks.

WorkBuddy has a separate "phased scroll" for WeChat (trackpad-style: began, changed, ended). `scripts/phased_scroll.py` follows its disassembly; so far it does not scroll even in the foreground, see the [experiment log](docs/FINDINGS.md).

**Why typing goes to the current chat.** Our guess (unverified): every background action makes the window active again, and when the WeChat window becomes active it gives focus back to the current chat's input box. Tested once; do not rely on it.

## Why you don't need a VM

The other approach puts WeChat inside a macOS VM (Tart) and lets the agent take screenshots, click, scroll and paste over VNC ([source](https://github.com/lycfyi/yskills/blob/main/docs/vnc-agent-desktop.md)).

| | Host (this repo) | VM + VNC |
| :--- | :--- | :--- |
| Resources | Nothing extra | A VM (the source uses 4 cores / 8 GB) |
| Disruption | Clicks and reading do not take the foreground or move the mouse; scrolling needs the foreground | Fully isolated; the host is untouched |
| Login | Your everyday WeChat | One account, one desktop login: signing in inside the VM logs the host out |
| Scrolling | Works in the foreground | Works but slowly: the source says one notch is about 1 px |
| Typing | Current chat only | Pastes Chinese from the clipboard |

To open chats and read the current screen, the host is lighter: no extra VM, no second login. To read history in the background, type, or fully isolate your everyday WeChat, a VM is more complete. Neither approach guarantees you will not be flagged.

## FAQ

**Q: Can it read chat history?**
A: Not in the background. Bring WeChat to the front with the real pointer over the chat, then scroll; see [Examples](#examples). To jump to the latest messages you can also background-click the "N new messages" button, or reopen the chat to return to the bottom.

**Q: Can it auto-reply or mass-message?**
A: Not recommended. Background typing does not land reliably; one extra Return can send text to the wrong person. To send a message, confirm the chat from a screenshot and let a human press Send.

**Q: Will my account get banned?**
A: We saw no logouts during testing, but the sample is small and proves nothing long-term. Try a secondary account first.

**Q: `phased_scroll.py` does nothing?**
A: First make sure the terminal or IDE that launches it has Accessibility permission; otherwise macOS silently drops the events (the script checks this). If it still does nothing, that is an open problem; PRs welcome.

**Q: Does it work with WeChat for Windows?**
A: No. This repo targets WeChat for Mac 4.1.8 only.

## Notes
- **Confirm the current chat before typing.** Do not use background typing for search or navigation, and never let an agent press Return.
- **Check the screenshot after each click.** The driver does not verify clicks; click again if the chat did not open.
- **Screenshots contain your chats.** Think before sending them to a cloud model.
- **Very limited testing.** One Mac, one WeChat version (4.1.8): 6 chat opens, 6 scrolls, 1 typing test. A WeChat update may break this.
- **Our first two background clicks did nothing, cause unknown.**

## Contact

Questions or new findings: open an [Issue](https://github.com/wousp112/wechat-bg-cua/issues).

## Finally
If this helps you, please give it a Star. If you are researching the same problem, switch Unwatch to Watching (top right) to get notified when the findings are updated. Thank you!

## Disclaimer
This code is for learning and discussing macOS background input techniques only. Do not use it in production, for illegal purposes or commercially. Automating a personal WeChat account may violate WeChat's terms of service and get the account restricted or banned; you bear the risk. The author is not responsible for any legal disputes arising from its use.
