[中文](README.md) | English

# wechat-bg-cua  (for WeChat for Mac 4.1.8)

### Bug reports and pull requests are welcome

This is an Agent Skill: once installed, agents such as Claude Code, Codex and Cursor drive WeChat for Mac **in the background on the host** with [Cua Driver](https://github.com/trycua/cua): open chats, scroll chat history and type into the open chat, without taking the foreground, moving your mouse, or running a VM.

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

## Install

Prerequisite: [Cua Driver](https://github.com/trycua/cua) installed on the Mac with Accessibility and Screen Recording granted, and its tools (MCP or CLI) available to your agent.

With the [skills CLI](https://github.com/vercel-labs/skills) (needs Node.js):
```shell
npx skills add wousp112/wechat-bg-cua        # into the current project
npx skills add wousp112/wechat-bg-cua -g     # into your user directory, for all projects
```

Manual: copy the whole `skills/wechat-cua` folder into your agent's skills folder.
```shell
git clone https://github.com/wousp112/wechat-bg-cua.git
cp -R wechat-bg-cua/skills/wechat-cua ~/.claude/skills/    # Claude Code
cp -R wechat-bg-cua/skills/wechat-cua ~/.agents/skills/    # Codex and other agents that read ~/.agents/skills
```

Then ask your agent something like "open File Transfer in WeChat". The playbook is [SKILL.md](skills/wechat-cua/SKILL.md).

## What it can do

| Capability | Condition | Evidence |
| :--- | :--- | :--- |
| Open a chat | ✅ Background | Real pointer on row A, background click on row B opens B: WeChat uses the event's coordinates, not the real pointer |
| Scroll chat history | ✅ Background | Background scroll up 10 notches, then bring WeChat forward: older messages are shown; background scroll down 10, bring forward: back where it was |
| Type into the open chat | ✅ Background | `type_text` and a `cmd+v` paste both went into the open chat's input box |
| Search | ✅ Foreground | With WeChat in front and the caret in the search box, foreground keystrokes went into the search box; background `type_text` went into the open chat's input box |
| Read messages | ⚠️ Screenshot, may be stale | In the background WeChat often does not repaint: after background typing the screenshot showed an empty input box; the text appeared once WeChat came to the front |

## State check
Check state before and after every action (the skill runs this itself):
```shell
$ sh skills/wechat-cua/scripts/wx_state.sh
20:25:14 pid=4242 dumps=6 front=Terminal
```
The fields are time, WeChat pid, crash-dump count and frontmost app. If the pid changes or the dump count grows, stop.

## Examples
> [!NOTE]
> Install Cua Driver and grant it Accessibility and Screen Recording first. These are MCP calls from an agent; the CLI takes the same arguments. x, y are pixel coordinates in the last screenshot.

**Log in to WeChat for Mac first**

```js
// Find the main window; note pid and window_id
list_windows({app: "WeChat"})

// Open a chat in the background
run_steps({pid: 4242, window_id: 12345, delivery_mode: "background",
  steps: [{tool: "click", args: {x: 300, y: 387}}]})

// Scroll chat history in the background
scroll({pid: 4242, window_id: 12345, x: 750, y: 460, direction: "up", amount: 10})

// Type into the open chat in the background (nothing is sent; sending needs Return, leave it to a human)
type_text({pid: 4242, window_id: 12345, text: "hello"})
```

**See the result**: after a background action the screenshot may be stale. Bring WeChat forward for a moment, then take the screenshot:

```js
bring_to_front({pid: 4242, window_id: 12345})
get_window_state({pid: 4242, window_id: 12345, include_accessibility_tree: false})
// then bring_to_front the app that was in front before
```

**Search and open a chat**: the search box only takes foreground keystrokes.

```js
bring_to_front({pid: 4242, window_id: 12345})
run_steps({pid: 4242, window_id: 12345, delivery_mode: "foreground", steps: [
  {tool: "click", args: {x: 140, y: 18}},                              // search box
  {tool: "type_text", args: {text: "File Transfer", delivery_mode: "foreground", delay_ms: 30}}
]})
// Results open in a separate popup window: find it with list_windows, screenshot it, background-click the result row
```

## How it works

**How WeChat detects automation.** WeChat's main library imports `CGEventTapCreateForPid`, `CGEventGetIntegerValueField` and `proc_pidpath`: it can tap input events sent to itself, read each event's source process, and look up that program's path. In community reports, WeChat force-quits computer-use agents and logs them out mostly at the moment they type. In this repo's tests, background clicks, scrolling, typing and pasting did not cause a logout.

**How the background click works.** A Cua Driver background click has two parts:
1. Make WeChat believe its window is active without raising it (the traffic-light buttons turn from grey to colored).
2. Post the mouse events straight to WeChat's process (`SLEventPostToPid`), not through the real pointer, so your mouse does not move.

Tencent's WorkBuddy computer-use plugin (MIT licensed) does the same kind of thing; its log calls it "FS bare delivery": `SLPSSetFrontProcessWithOptions` + `CGEventPostToPid`, with the target pid and window number written into the event. Its typing tool also pastes from the clipboard.

**Why screenshots can be stale.** In the background, WeChat often does not repaint its window, so a screenshot shows the last painted frame. After background scrolling or typing the screenshot looks unchanged even though the action worked. Bringing WeChat forward updates it.

**Why typing goes to the open chat.** Likely cause: keys posted to the process are handed to the open chat's input box, wherever the caret is. Foreground keystrokes take the normal system path to the control that has focus, so they reach the search box.

## Why you don't need a VM

The other approach puts WeChat inside a macOS VM (Tart) and lets the agent take screenshots, click, scroll and paste over VNC ([source](https://github.com/lycfyi/yskills/blob/main/docs/vnc-agent-desktop.md)).

| | Host (this repo) | VM + VNC |
| :--- | :--- | :--- |
| Resources | Nothing extra | A VM (the source uses 4 cores / 8 GB) |
| Disruption | Clicks, scrolling and typing run in the background; checking results and searching bring WeChat forward for a moment | Fully isolated; the host is untouched |
| Login | Your everyday WeChat | One account, one desktop login: signing in inside the VM logs the host out |
| Scrolling | Background, 10 notches at a time | Works but slowly: the source says one notch is about 1 px |
| Typing | Background into the open chat; search with foreground keys | Pastes Chinese from the clipboard |

For everyday use the host is lighter: no extra VM, no second login. To fully isolate your everyday WeChat, use a VM.

## FAQ

**Q: The screenshot did not change after a background scroll or typing?**
A: It most likely worked and WeChat did not repaint. `bring_to_front` WeChat and take the screenshot again.

**Q: Can it auto-reply or mass-message?**
A: Not recommended. Typing only fills the input box; sending needs Return. Confirm the chat title from a screenshot and let a human press Send.

**Q: Does it work with WeChat for Windows?**
A: No. This repo targets WeChat for Mac 4.1.8 only.

## Notes
- **Confirm the open chat before typing.** Background typing goes into the open chat, not the search box you just clicked.
- **Never let an agent press Return.**
- **Screenshots contain your chats.** Think before sending them to a cloud model.
- Tested only on WeChat for Mac 4.1.8; a WeChat update may break this.

## Contact

Questions or new findings: open an [Issue](https://github.com/wousp112/wechat-bg-cua/issues).

## Finally
If this helps you, please give it a Star. If you are researching the same problem, switch Unwatch to Watching (top right) to get notified when the findings are updated. Thank you!

## Disclaimer
This code is for learning and discussing macOS background input techniques only. Do not use it in production, for illegal purposes or commercially. Automating a personal WeChat account may violate WeChat's terms of service and get the account restricted or banned; you bear the risk. The author is not responsible for any legal disputes arising from its use.
