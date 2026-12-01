# 实验记录（脱敏）/ Experiment log (sanitized)

所有测试都在作者本人的真实微信账号上进行，只做无害操作：点已有会话、截图、滚动、在搜索框里点一下。会话名、联系人和截图都已去掉。时间是本地时间。

Every test ran on the author's own WeChat account and used only harmless actions: opening existing chats, screenshots, scrolling. Chat names, contacts and screenshots are removed. Times are local.

每次操作前后都记录：微信 pid、崩溃文件数、前台程序。全程 pid 没变，崩溃文件数没变，微信没有退出或要求重新登录。

Before and after every action we recorded WeChat's pid, crash-dump count and frontmost app. The pid and dump count never changed; WeChat never quit or asked to log in again.

## 1. 后台像素点击 / Background pixel click

| # | 条件 / Condition | 结果 / Result |
|---|---|---|
| 1 | 微信在后台约 20 分钟；之前另一个电脑操控工具刚操作过微信 / WeChat backgrounded ~20 min; another computer-use tool had just driven it | 没打开；红黄绿按钮变彩色 / Not opened; traffic lights turned colored |
| 2 | 同上，带准星调试图，确认坐标落在目标行正中 / Same, with crosshair debug image confirming the target row | 没打开 / Not opened |
| 3 | 真鼠标停在目标行上 / Real pointer resting on the target row | 打开 / Opened |
| 4 | 真鼠标停在 A 行，后台点 B 行 / Real pointer on row A, click row B | 打开 B：微信认坐标，不认真鼠标 / Opened B: WeChat uses event coordinates |
| 5 | 真鼠标在微信窗口外 / Real pointer outside the window | 打开 / Opened |
| 6 | 隔 22 分钟不碰微信后 / After 22 minutes untouched | 打开 / Opened |

第 1、2 次失败的原因没有查清。/ The cause of misses 1–2 is unresolved.

## 2. 滚动 / Scrolling

> **更正 / Correction (12-01 22:37)：** 微信在后台时常常不重绘，下表 1–8、12 行的「不动」都是看后台截图得出的，不可靠。第 14–15 行在切到前台后核对，后台滚动有效。`wx_scroll.py` 已删除：Cua 的后台滚动就够用。
> Rows 1–8 and 12 judged "no movement" from background screenshots, which WeChat often does not repaint, so they are unreliable. Rows 14–15 were checked after bringing WeChat forward: background scrolling works. `wx_scroll.py` was removed; Cua's background scroll is enough.

| # | 方式 / Method | 结果 / Result |
|---|---|---|
| 1 | Cua Driver `scroll`，background，聊天区上滚 3 格 / up × 3 in chat area | 不动 / No movement |
| 2 | 先后台点已选中的行（窗口变活动），再同样滚动 / Background click on the selected row first (window becomes active), then the same scroll | 窗口变活动，聊天区仍不动 → 排除「窗口没激活」 / Window active, still no movement → rules out "window not active" |
| 3 | 分阶段滚动脚本（照 WorkBuddy 反汇编写，已删除）/ phased-scroll script (from WorkBuddy's disassembly, removed)，无权限 / without permission | 不算数：系统丢掉了事件 / Void: macOS dropped the events |
| 4 | 分阶段滚动脚本（照 WorkBuddy 反汇编写，已删除）/ phased-scroll script (from WorkBuddy's disassembly, removed)，有权限，窗口活动 / with permission, window active | 不动 / No movement |
| 5 | 分阶段滚动脚本（照 WorkBuddy 反汇编写，已删除）/ phased-scroll script (from WorkBuddy's disassembly, removed)，微信在前台，真鼠标在聊天区 / WeChat in front, real pointer over chat | 不动：脚本 bug 或微信不认这种事件，未分开 / No movement: script bug or WeChat rejects these events, not separated |
| 6 | Cua Driver `scroll`，同上状态 / same state | 滚动了 / Scrolled |
| 7 | 微信在后台，真鼠标停在聊天区（被别的窗口盖着），Cua `scroll` background / WeChat in background, real pointer over the chat (covered by another window) | 不动 / No movement |
| 8 | 微信在前台，真鼠标在屏幕左下角，Cua `scroll` background / WeChat in front, real pointer in the bottom-left corner | 滚动了 → 关键是前台，不是鼠标 / Scrolled → foreground is the key, not the pointer |
| 9 | 微信在后台，Cua `scroll` `delivery_mode:"foreground"` | 滚动了；微信在前台 0.31 秒后切回，真鼠标没动 / Scrolled; WeChat in front for 0.31 s, then restored; pointer did not move |
| 10 | `wx_scroll.py`：切前台 + `CGEventPostToPid` / activate + per-pid wheel | 不动 / No movement |
| 11 | `wx_scroll.py`：切前台 + `kCGSessionEventTap` 带坐标 / activate + session-tap wheel with location | 滚动了；真鼠标跳到坐标点，脚本再放回 / Scrolled; the pointer jumps to the point and the script puts it back |
| 12 | 左侧会话列表，Cua `scroll` `delivery_mode:"foreground"`，25 格 / session list, Cua foreground scroll | 不动 / No movement |
| 13 | 左侧会话列表，`wx_scroll.py` / session list, `wx_scroll.py` | 滚动了，一直滚到列表底部 / Scrolled, down to the end of the list |
| 14 | 文件传输助手，前台是别的程序，Cua `scroll` background 上滚 10 格 / File Transfer chat, another app in front, background scroll up 10 | 后台截图没变；切到前台后看到更早的消息 / Background screenshot unchanged; after bringing WeChat forward, older messages shown |
| 15 | 同上，下滚 10 格 / same, scroll down 10 | 切到前台后回到原处 / Back where it was after bringing WeChat forward |

## 3. 打字 / Typing

| # | 方式 / Method | 结果 / Result |
|---|---|---|
| 1 | 后台点搜索框（截图显示已获得焦点），再 `type_text` 6 个汉字 / Background click on the search box (focus visible), then `type_text` with 6 CJK characters | 字进了**当前打开的聊天**的输入框，没进搜索框。没按回车，没发送；立即用 6 次退格清空 / Text went into the **open chat's** input box, not the search box. No Return, nothing sent; cleared with 6 backspaces |
| 2 | 微信在前台，点搜索框，搜索框有光标，再 `type_text` 6 个汉字 / WeChat in front, click the search box (caret visible there), then `type_text` with 6 CJK characters | 字仍进了当前聊天的输入框。没按回车，没发送；立即用 6 次退格清空，截图确认为空 / Text still went into the open chat's input box. No Return, nothing sent; cleared with 6 backspaces, screenshot confirms empty |
| 3 | 当前没有打开会话，微信在前台，光标在搜索框，前台键盘（`delivery_mode:"foreground"`）输入 6 个汉字 / No chat open, WeChat in front, caret in the search box, foreground keystrokes | 进了搜索框，结果出现在单独的弹出窗口；后台点结果行打开了会话 / Went into the search box; results in a separate popup window; a background click on the result row opened the chat |
| 4 | 文件传输助手，微信在前台，后台 `type_text` / File Transfer chat, WeChat in front, background `type_text` | 进了输入框 / Went into the input box |
| 5 | 文件传输助手，前台是别的程序，后台 `type_text` / another app in front, background `type_text` | 后台截图里输入框是空的；切到前台后字在输入框里 / Background screenshot showed an empty box; the text was there after bringing WeChat forward |
| 6 | 文件传输助手，前台键盘 / foreground keystrokes | 进了输入框 / Went into the input box |
| 7 | 文件传输助手，前台是别的程序，后台 `cmd+v` 粘贴 / another app in front, background `cmd+v` | 切到前台后粘贴的字在输入框里 / The pasted text was there after bringing WeChat forward |

每次都没按回车、没发送；做完清空，截图确认输入框为空；剪贴板用完已还原。pid 和崩溃文件数全程不变。
Return was never pressed and nothing was sent; the box was cleared and checked empty after each test; the clipboard was restored. The pid and crash-dump count never changed.


