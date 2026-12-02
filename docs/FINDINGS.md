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



## 4. 读画面 / Reading the window (12-02 02:52–03:04)

所有测试都在文件传输助手里，另一个程序的窗口完全盖住微信。「前台核对」= 随后把微信放到前台截图对比。
All tests ran in File Transfer, with another app's window fully covering WeChat. "Foreground check" = bring WeChat forward and compare.

| # | 做法 / Method | 结果 / Result |
|---|---|---|
| 1 | 后台 `type_text` 2 字，直接后台截图 / background type, plain background screenshot | 输入框为空（旧画面）/ Box empty (stale) |
| 2 | `set_window_frame` 宽度 +1 再还原，截图 / resize by 1 pt and back | 仍是旧画面 / Still stale |
| 3 | 窗口下移，底边露出约 40 点，截图 / move window so a strip is uncovered | 字出现了 / Text appears |
| 4 | 保持露边，再打 2 字，截图 / stay uncovered, type again | 新字也出现，持续重绘 / Keeps repainting |
| 5 | 挪回被盖住，再打 2 字，截图 / covered again, type | 旧画面 / Stale |
| 6 | 只露 4 点，截图 / uncover only 4 pt | 字出现了 / Text appears |
| 7 | 对照：被盖住时横移 16 点、仍完全被盖住，截图 / control: move 16 pt but stay fully covered | 旧画面 → 原因是「完全被挡住」，不是「窗口没动」/ Stale → full occlusion is the cause, not lack of movement |
| 8 | `wx_uncover.py` 算出的位置，截图 / frame from `wx_uncover.py` | 字出现，列表里也出现了新到的消息 / Text and a newly arrived message appear |
| 9 | 被盖住时后台上滚 5 格，露边截图，前台核对 / background scroll up 5 while covered, uncover, foreground check | 露边截图与前台截图逐像素比较，只有输入光标处 7×18 像素不同（光标闪烁）/ Pixel diff vs foreground: only a 7×18 px box at the caret |
| 10 | 发出测试消息后露边截图，前台核对 / after the test send, uncover vs foreground | 同上，只有光标处不同 / Same, only the caret differs |
| 11 | 会话列表，被盖住时后台下滚 5 格，露边截图 / session list, background scroll while covered | 列表滚动了；之前「列表后台滚不动」是看了旧画面 / List scrolled; the earlier "list won't scroll" came from stale frames |
| 12 | `wx_ocr.sh`（Vision）识别露边截图 / OCR on an uncovered frame | 原始分辨率逐字正确，约 0.4 秒；缩到 700 宽时「测」识别成「測」/ Exact at native resolution (~0.4 s); one wrong glyph at 700 px |

AX 树只有窗口按钮和菜单栏，没有聊天内容（与之前一致）。/ The AX tree still has only window buttons and the menu bar.

注意：会话列表当时没有滚到顶部（置顶会话不在视野里），所以视野上方还有更新的会话。读新消息前要先把列表滚到顶部。/ Note: the chat list was not scrolled to the top (pinned chats were out of view), so newer chats sat above the view. Scroll the list to the top before checking for new messages.

露边方法只在一台 Mac（单屏、Dock 在底部）、一个窗口布局下测过；露出的那条边落在 Dock 所在的横带里。/ Uncovering was tested on one Mac (single display, Dock at the bottom) with one window layout; the uncovered strip fell in the Dock band.

## 5. 发送 / Sending (12-02 02:58)

文件传输助手，另一个程序在前台，窗口露边。这次发送在 SKILL.md 工作流写成之前做的，会话事先已打开。新画面确认标题和空输入框 → 后台 `type_text` 一条测试消息 → 新画面确认文字 → 后台 `press_key return` **一次** → 新画面：输入框空、聊天区出现绿色气泡、会话排到列表顶部 → 前台核对一致。pid 和崩溃文件数不变。这是本仓库唯一一次发送。
File Transfer, another app in front, window uncovered. This send was done before the SKILL.md workflows were written, with the chat already open. Fresh frame showed the title and an empty box → background `type_text` → fresh frame showed the exact text → one background Return → fresh frame: box empty, green bubble, chat moved to the top → foreground check matched. pid and dump count unchanged. The only send in this repo.

## 6. 粘贴文件和图片（未发送）/ Pasting files and images (not sent)

| # | 剪贴板内容 / Clipboard | 后台 `cmd+v` 结果 / Result |
|---|---|---|
| 1 | `.txt` 文件 URL / file URL | 粘进的是文件里的文字，不是文件卡片 / Inserted the file's text, not a file card |
| 2 | PNG 图片 / image | 图片出现在输入框里 / Image shown in the box |
| 3 | `.zip` 文件 URL / file URL | 文件卡片（文件名 + 大小）/ File card with name and size |

微信在后台时，Cua Driver 把 `cmd+v` 改走菜单「编辑 > 粘贴」（AX）。每次都用退格删掉，新画面确认为空；用户剪贴板先完整保存、用完还原，逐字节一致。
With WeChat in the background, Cua Driver routes `cmd+v` through the Edit > Paste menu item (AX). Each paste was deleted and checked empty; the user's clipboard was saved in full and restored byte for byte.

## 7. 搜索和菜单 / Search and menus

| # | 做法 / Method | 结果 / Result |
|---|---|---|
| 1 | 有会话打开，微信在前台，后台点搜索框，前台键盘输入 / chat open, WeChat in front, background click on search, foreground keys | 进了搜索框，聊天输入框没有字；弹出窗口（layer 3）里后台点结果行打开了会话，弹出窗口关闭 / Went into the search box, chat box untouched; a background click on the popup row opened the chat |
| 2 | 同上，但前台点搜索框 / same, foreground click | 被 Cua Driver 拒绝：屏幕上有系统授权弹窗（universalAccessAuthWarn）/ Refused by Cua Driver: a system consent prompt was on screen |
| 3 | AX 菜单「编辑 > 搜索」，后台 / AX menu Edit > Search, background | 看不出变化，搜索框没有光标；没有接着打字 / No visible change; did not type after it |

菜单栏里还有「显示 > 显示下一个未读会话」「显示下一个/上一个会话」「窗口 > 聊天/通讯录」，这次没测（会打开别的会话）。/ The menu bar also offers "Show next unread chat", "Show next/previous chat", "Window > Chats/Contacts"; untested here because they open other chats.

## 8. 对照 WorkBuddy 的刷新做法 / WorkBuddy-style refresh (12-02 03:14)

WorkBuddy 1.1.416 静态分析显示：它按 pid 发「App 已激活」和窗口焦点事件让后台 App 重绘，再轮询截图。用 Cua 的同类做法复现：
Static analysis of WorkBuddy 1.1.416 shows it posts "app activated" and window-focus events to the pid so a background app repaints, then polls screenshots. Reproduced with Cua's equivalent:

| # | 做法 / Method | 结果 / Result |
|---|---|---|
| 1 | 被完全挡住，后台打 2 字，后台点聊天标题栏空白处（窗口变活动），等 1.5 秒，截图 / fully covered, type, background click on blank title area (window becomes active), wait 1.5 s, screenshot | 旧画面 / Stale |
| 2 | 随后露边截图 / then uncovered screenshot | 字在 / Text present |

WorkBuddy 自己那两个私有事件没有复现（要绕开 Cua Driver 直接注入事件，开源 skill 不这样做）。/ WorkBuddy's two private events were not reproduced (that would mean injecting raw events outside Cua Driver, which this skill avoids).

## 9. 纯后台复测和真鼠标 / Background-only retest and the real pointer (12-02 04:13–04:20)

用户已允许设备控制（之前挡住前台点击的系统弹窗已消失）。全部在文件传输助手里，没有发送。
The system consent prompt was gone. All in File Transfer; nothing sent.

| # | 做法 / Method | 结果 / Result |
|---|---|---|
| 1 | 露边截图读标题和最近消息 / uncovered screenshot, title and latest messages | 通过；`front=` 始终是别的程序 / OK; WeChat never came to the front |
| 2 | 后台 `type_text` 一句英文+中文，露边截图，22 次后台退格 / background type, check, 22 background deletes | 字进了输入框，删后为空 / Text in the box, empty after deleting |
| 3 | 前台 `click` 搜索框 / foreground click on search | 不再被拒；返回信息写明 hardware pointer moved：**这就是真鼠标被拽走的原因** / No longer refused; the result says the hardware pointer moved: **this is what moved the user's pointer** |
| 4 | 前台点击后前台键盘输入 / foreground keys after a foreground click | 一次进了搜索框并出现弹窗（几秒后 agent 的窗口抢回前台，弹窗消失）；一次进了聊天输入框 / Once into search with the popup (closed when the agent's own window took focus); once into the chat box |
| 5 | 命令行 `cua-driver call click` / CLI click | 被拒 `screenshot_context_missing`，随后的前台键盘进了聊天输入框 / Refused; the following keys went into the chat box |
| 6 | 没有会话打开，后台点搜索框 + 后台 `type_text` / no chat open, background click + background type | 一次字进了搜索框，一次没进；两次都没有结果弹窗 / Once into search, once not; never a result popup |
| 7 | 第 6 行之后后台回车 / background Return after row 6 | 搜索框清空，什么也没打开 / Search box cleared, nothing opened |
| 8 | 后台 `scroll`、后台 `click` 前后读指针位置 / pointer position around background scroll and click | 指针没有跳到事件坐标（读数小幅变化是用户自己在动鼠标）/ The pointer did not jump to the event point (small changes were the user moving it) |
| 9 | 后台点已选中的行 → 右侧空白；再后台点一次 → 重新打开 / background click on the selected row, then again | 符合 SKILL.md 的描述 / As SKILL.md says |

聊天输入框里误进的字都用后台退格删掉，露边截图确认为空。
Stray text in the chat box was deleted with background deletes and checked empty.

## 10. 纯后台按名字找人 / Finding a chat by name in the background (12-02 13:05–13:17)

开始时打开的是文件传输助手，输入框为空。主窗口大多时间停在露边位置；`wx_find.py` 被挡住时自己露边，所以截图都是新画面。只搜、只打开文件传输助手，没有发送。
File Transfer was open with an empty input box. The main window mostly stayed in its uncovered position, and `wx_find.py` uncovers it itself when covered, so every screenshot was fresh. Only File Transfer was searched for or opened; nothing was sent.

| # | 做法 / Method | 结果 / Result |
|---|---|---|
| 1 | 后台点左侧栏「通讯录」图标 / background click on the Contacts icon | 切到通讯录页（12-01 「没反应」的结论应是看了旧画面）/ Switched to Contacts (the earlier "no reaction" was most likely a stale frame) |
| 2 | 通讯录页，后台点搜索框，后台 `type_text`「文件传输助手」/ Contacts page, background click on search, background type | 字进了搜索框，搜索框有绿框和光标；这一页没有聊天输入框 / Text in the search box, focus ring and caret; this page has no chat input box |
| 3 | 第 2 行之后 `list_windows({pid})` / after row 2 | 没有结果弹窗；只多了一个屏幕右上角的 layer 8 小窗口（拍不到图，像是通知）/ No result popup; only a small layer-8 window at the top-right corner (not capturable; looks like a notification) |
| 4 | 第 2 行之后后台下方向键 / background Down after row 2 | 没有结果弹窗 / No popup |
| 5 | 后台点「通讯录管理」/ background click on Manage Contacts | 打开一个普通窗口，没有到最前；窗口里的搜索框后台打字后，列表在窗口内过滤（文件传输助手不是联系人，结果为空）/ Opened a normal window, not frontmost; background typing in its search box filtered the list in place (File Transfer is not a contact, so empty) |
| 5b | 「通讯录管理」开着时，主窗口搜索框每字间隔 80 毫秒重打，再后台回车 / with Manage Contacts open: retype in the main search box with 80 ms per key, then background Return | 字在搜索框里，没有弹窗，回车没打开任何东西；开着两个微信窗口，按键落点说不准 / Text in the box, no popup, Return opened nothing; with two WeChat windows open, where keys landed is uncertain |
| 6 | `wx_find.py 文件传输助手`：后台滚到顶，循环截图 + OCR + 滚 5 格 / background scroll to top, loop screenshot + OCR + scroll 5 | 第 4 屏找到，坐标落在那一行上 / Found on screen 4; the point is on the row |
| 7 | 先后台点一次取消选中（右侧空白），再 `wx_find.py --open` ×2（第二次从窗口被完全挡住开始）/ deselect, then `--open` twice (the second starting fully covered) | 两次都打开了文件传输助手，OCR 标题一致；窗口挪回原处。第二次每 0.1 秒采样前台，150 次都是 Chrome；第一次只在前后各看一次，都是 Chrome / Opened both times, title matched; window moved back. Second run: 150 front-app samples at 0.1 s, all Chrome; first run: checked before and after only, Chrome both times |
| 8 | `wx_find.py` 找一个不存在的名字 ×2 / a name that does not exist, twice | 退出码 1，没有点击。第一次 14 屏就停了，结束时打开的会话变成了别人的，原因没查清（这次没有任何点击；期间前台程序从 Chrome 变成 Orca，一直不是微信）；第二次跑满 60 屏，会话没变 / Exit 1, no click. The first run stopped after 14 screens and ended with someone else's chat open, cause unknown (no click was sent; the frontmost app changed from Chrome to Orca and was never WeChat); the second ran all 60 screens and the open chat did not change |
| 9 | 第 8 行第一次之后，别人的会话开着时 `wx_find.py 文件传输助手 --open` / after the first row-8 run, with someone else's chat open | 打开了文件传输助手，标题一致；前后前台都是 Orca / Opened File Transfer, title matched; Orca frontmost before and after |

结论：微信自带搜索的结果弹窗只在微信是前台程序时出现；Cua 后台点击带来的「活动窗口」状态不够。普通窗口里的列表（会话列表、通讯录、通讯录管理）在后台能滚、能过滤、能点，所以按名字找人改用列表 + OCR。
Conclusion: the search result popup appears only while WeChat is the frontmost app; the "active window" state from a Cua background click is not enough. Lists in normal windows (chats, contacts, Manage Contacts) scroll, filter and take clicks in the background, so finding by name now uses the list plus OCR.

没测：通讯录资料卡上的「发消息」（会打开别人的聊天）；菜单「文件 > 发起会话」打开的选人窗口（选错会建群）。
Untested: the "Message" button on a contact's profile card (it would open someone else's chat); the picker from File > New Chat (a wrong pick can create a group).

## 11. 不打断用户的输入法 / Not interrupting the user's input method (12-02 13:10–13:23)

起因：用户在前台用豆包输入法打字或语音时，agent 在后台点了一下别的 App，用户的输入停了。下面分三类写：实测过的、只来自 Cua 文档的、还没测的。
Background: while the user was typing or dictating with the Doubao input method in the front app, an agent clicked another app in the background and the user's input stopped. Results are split into measured, from the Cua docs only, and not run.

方法：一个小监视程序（`tools/focusmon.swift`）每 4 毫秒采样前台程序、系统焦点程序、前台程序的焦点窗口和焦点元素、目标 App 的焦点窗口、当前输入源，并订阅 NSWorkspace 激活通知、AX 焦点通知和输入源分布式通知。目标是 TextEdit 里一个只写着 probe 的测试文档。
Method: a small monitor (`tools/focusmon.swift`) samples every 4 ms the frontmost app, the system focused app, the front app's focused window and element, the target app's focused window and the current input source, and listens to NSWorkspace activation, AX focus and input-source notifications. The target was a TextEdit test document containing only "probe".

**实测 / Measured**

| # | 动作 / Action | 结果 / Result |
|---|---|---|
| 1 | 后台 `set_value` 写 TextEdit 文本框 / background `set_value` on the TextEdit text area | 没有激活通知，前台程序和输入源不变，TextEdit 的焦点窗口不变（1 次）。返回信息说它补发了一次空格加退格 / No activation, frontmost app and input source unchanged, TextEdit's focused window unchanged (1 sample). The result says it also sent a space and a backspace |
| 2 | 对 TextEdit 标题栏的全屏按钮做 AX press（本想测一个无害按钮，选错了）/ AX press on TextEdit's full-screen title-bar button (meant to be a harmless button; wrong pick) | TextEdit 进了全屏，开了一个新桌面，成了前台程序约 4 秒，之后又闪了一次；用户的屏幕被切走。之后用退出 TextEdit 清掉那个桌面，所有界面实验停止 / TextEdit went full screen on a new Space and was frontmost for about 4 s, then flashed again; the user's screen was switched away. TextEdit was quit to remove the Space and all UI experiments stopped |
| 3 | 被动观察用户语音输入（没有任何操作）/ passive observation while the user dictated (no actions) | 豆包有一个 118×32、layer 3 的窗口在屏幕上，同时豆包在用麦克风；这期间键盘可以 30 多秒没有按键。结束时先有一次按键，1–2 秒后窗口消失、录音停止。看到 3 次，规律相同 / Doubao showed a 118×32 layer-3 window on screen while recording from the microphone; the keyboard could stay idle for over 30 s. Each session ended with a key press, then the window and recording stopped within 1–2 s. Seen 3 times, same pattern |

**只来自 Cua 文档 / From the Cua docs only**：后台像素点击先给目标窗口发 focus-without-raise 记录，目标窗口成为它那个 App 的 key 窗口；带 `window_id` 的 `type_text`、`press_key`、`hotkey` 会临时把目标窗口设成 key 再交还；`drag` 同样。文档说用户前台窗口保持 key，没有提输入法。
Background pixel clicks send a focus-without-raise record first and the target window becomes key within its app; `type_text`, `press_key`, `hotkey` with `window_id`, and `drag`, make the window key and hand it back. The docs say the user's front window stays key; they say nothing about input methods.

**没测 / Not run**：后台像素点击、`scroll`、`type_text`、`press_key` 对焦点信号的影响（第 2 行之后按要求停止了所有界面操作）；任何一种动作是否真的让豆包停下；打拼音时候选框是否也被 `ime_busy.py` 判为忙。
Not run: the effect of background pixel click, `scroll`, `type_text` and `press_key` on the focus signals (all UI work stopped after row 2); whether any action actually stops Doubao; whether the pinyin candidate window also reads as busy.

做法：`scripts/ime_busy.py` 把第 3 行的信号做成检查（最近 3 秒有按键，或豆包有窗口在屏幕上，或豆包在录音，就算忙），SKILL.md 硬规则 8 要求会动键盘焦点的动作先 `--wait`。这个办法不依赖上面推测的原因是否成立。
Mitigation: `scripts/ime_busy.py` turns row 3 into a check (busy if a key was pressed in the last 3 s, a Doubao window is on screen, or Doubao is recording), and hard rule 8 in SKILL.md makes every focus-touching action wait for it. It works whether or not the suspected cause is right.
