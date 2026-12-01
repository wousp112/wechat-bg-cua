---
name: wechat-cua
description: 用 Cua Driver 在 Mac 宿主机后台操控微信（WeChat for Mac 4.1.8）：点开会话、翻聊天记录、往当前会话的输入框打字或粘贴、用前台键盘搜索联系人。用户要 agent 在 Mac 微信里打开某个聊天、看聊天记录、起草一条微信消息，或问怎么不抢前台地操作微信时使用。需要本机已装 Cua Driver 并授予辅助功能和屏幕录制权限。不用于 Windows 微信，不用于群发或自动回复。
---

# wechat-cua：后台操控 Mac 微信

用 Cua Driver 的工具操控 Mac 微信。点开会话、滚动、打字都能在后台做，不抢前台、不动鼠标。搜索和核对结果要让微信到前台一下。

只在 Mac 微信 4.1.8 上验证过。证据在仓库的 `docs/FINDINGS.md`。

## 硬规则

1. **默认不发送。** 打字只填输入框。不按回车，不点「发送」。只有用户在本次对话里明确说「发出去」，并且你已经让用户看过会话标题和输入框内容，才可以发送。发送这一步没有测试过。
2. **打字前确认会话标题。** 后台打字只进**当前打开的会话**的输入框，不进搜索框，也不进你刚点的别的控件。打字前先切前台截图，读出会话标题，和用户要的会话对上，才打字。
3. **每步前后跑 `wx_state.sh`。** pid 变了、崩溃文件数变多，立刻停下，告诉用户，不重试。
4. **截图里是用户的聊天内容。** 只看完成任务需要的部分。不把聊天内容写进日志、文件或外部服务。
5. 不群发，不自动回复，不批量加好友。

## 状态检查脚本

脚本在本 skill 目录下：`scripts/wx_state.sh`（相对本文件）。装好后的绝对路径通常是 `~/.claude/skills/wechat-cua/scripts/wx_state.sh` 或 `~/.agents/skills/wechat-cua/scripts/wx_state.sh`。

```shell
$ sh scripts/wx_state.sh
20:25:14 pid=4242 dumps=6 front=Terminal
```

四项依次是：时间、微信 pid、崩溃文件数、前台程序。第一次跑的结果记为基线。之后每次操作前后各跑一次，和基线比。

## 第 0 步：准备

1. `check_permissions`：确认 Cua Driver 有辅助功能和屏幕录制权限。没有就停下，请用户去系统设置里打开。
2. 跑 `wx_state.sh`。`pid=none` 说明微信没开，请用户自己打开并登录。不替用户扫码登录。
3. 找主窗口，记下 `pid` 和 `window_id`：

```js
list_windows({app: "WeChat"})
```

下面例子里 `pid: 4242`、`window_id: 12345` 都是占位，换成实际值。x、y 是上一张截图里的像素坐标，不是屏幕坐标。

## 看画面（核对结果）

微信在后台时常常不重绘。后台截图可能是旧画面：后台滚动、打字之后截图「没变」，其实已经生效。所以要核对结果时，先切前台再截图：

```js
bring_to_front({pid: 4242, window_id: 12345})
get_window_state({pid: 4242, window_id: 12345, include_accessibility_tree: false})
```

`bring_to_front` 不会自动切回去。看完用 `bring_to_front({pid: <原程序 pid>})` 把用户原来的前台程序切回来（`wx_state.sh` 的 `front=` 记着是哪个，`list_apps` 查它的 pid）。切前台前告诉用户一声，因为窗口会闪一下。

## 点开一个会话（后台）

会话已经在左侧列表里能看到时用这个。微信认事件里的坐标，不认真鼠标的位置。

```js
run_steps({pid: 4242, window_id: 12345, delivery_mode: "background",
  steps: [{tool: "click", args: {x: 300, y: 387}}]})
```

点完切前台截图，读会话标题，确认打开的是对的会话。

注意：实验里有两次后台点击没打开会话（窗口变活动，但会话没切换），原因没查清。没打开就再点一次；还不行就切前台再点。

## 翻聊天记录（后台）

鼠标位置放在聊天区中间。`amount` 一次 10 格。

```js
scroll({pid: 4242, window_id: 12345, x: 750, y: 460, direction: "up", amount: 10})
```

后台截图不会变。翻完切前台截图才能看到更早的消息。

## 搜索并打开会话（前台）

会话不在列表里时用搜索。搜索框只认前台键盘：后台 `type_text` 会进当前会话的输入框，不进搜索框。

1. 先告诉用户：微信要到前台几秒。
2. 切前台，点搜索框，用前台键盘输入：

```js
bring_to_front({pid: 4242, window_id: 12345})
run_steps({pid: 4242, window_id: 12345, delivery_mode: "foreground", steps: [
  {tool: "click", args: {x: 140, y: 18}},
  {tool: "type_text", args: {text: "文件传输助手", delivery_mode: "foreground", delay_ms: 30}}
]})
```

3. 结果在一个单独的弹出窗口里。用 `list_windows({app: "WeChat"})` 找到它，截图，后台点结果行。
4. 切前台截图，确认会话标题。

验证过的条件是「当前没有打开会话」时搜索。已经打开了一个会话时，前台键盘先进哪里没测过：输入后截图看字进了搜索框还是聊天输入框。进了聊天输入框就用退格删干净再说。

## 往当前会话打字（后台）

先做完「看画面」，确认会话标题对。然后：

```js
type_text({pid: 4242, window_id: 12345, text: "你好"})
```

中文长文本也可以用剪贴板粘贴，后台 `cmd+v` 验证过：

```js
clipboard_read({include_text: true})      // 先存下用户原来的剪贴板
clipboard_write({text: "要粘贴的内容"})
clipboard_read({include_text: true})      // 确认剪贴板里是要粘贴的内容
hotkey({pid: 4242, window_id: 12345, keys: ["cmd", "v"]})
clipboard_write({text: "<原来的内容>"})    // 用完还原
```

打完切前台截图，把会话标题和输入框内容给用户看，然后停下等用户决定。用户要改，就删掉重打。用户要清空，用退格删，截图确认输入框是空的。

## 发送

默认不做。只有同时满足下面三条才可以按回车：

1. 用户在本次对话里明确说要发出这一条。
2. 你刚切前台截图，会话标题和输入框内容都和用户确认的一致。
3. `wx_state.sh` 的 pid 和崩溃文件数和基线一样。

发完切前台截图确认消息出现在聊天里，再跑一次 `wx_state.sh`。

## 风险

- 微信能读出输入事件来自哪个进程（导入了 `CGEventTapCreateForPid`、`proc_pidpath`）。社区反馈里，电脑操控 agent 被强制退出重登，多发生在打字的时候。本仓库测试里后台点击、滚动、打字、粘贴都没触发掉线，但样本小。
- 自动化操作个人微信可能违反微信服务条款，账号可能被限制。操作频率放慢，像人一样。
- 微信更新后这些结论可能失效。版本不是 4.1.8 时先告诉用户。

## 结束

做完调用 Cua Driver 的 `end_session`（如果开了 session），把前台还给用户原来的程序，最后跑一次 `wx_state.sh`。
