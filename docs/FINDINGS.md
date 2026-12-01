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

## 3. 后台打字 / Background typing

| # | 方式 / Method | 结果 / Result |
|---|---|---|
| 1 | 后台点搜索框（截图显示已获得焦点），再 `type_text` 6 个汉字 / Background click on the search box (focus visible), then `type_text` with 6 CJK characters | 字进了**当前打开的聊天**的输入框，没进搜索框。没按回车，没发送；立即用 6 次退格清空 / Text went into the **open chat's** input box, not the search box. No Return, nothing sent; cleared with 6 backspaces |
| 2 | 微信在前台，点搜索框，搜索框有光标，再 `type_text` 6 个汉字 / WeChat in front, click the search box (caret visible there), then `type_text` with 6 CJK characters | 字仍进了当前聊天的输入框。没按回车，没发送；立即用 6 次退格清空，截图确认为空 / Text still went into the open chat's input box. No Return, nothing sent; cleared with 6 backspaces, screenshot confirms empty |

打字测试到此停止。按进程投递的 12 个键盘事件没有导致掉线，但样本只有一次。

Typing tests stopped here. The 12 per-process key events did not cause a logout, but this is a single sample.
