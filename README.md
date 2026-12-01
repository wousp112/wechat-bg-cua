中文 | [English](README.en.md)

# wechat-bg-cua  （适用 Mac 微信 4.1.8）

### 欢迎指出bug，欢迎pull requests

这是一个 Agent Skill：装上后，Claude Code、Codex、Cursor 等 agent 会用 [Cua Driver](https://github.com/trycua/cua) 在**宿主机后台**操控 Mac 微信：点开会话、翻聊天记录、往当前会话里打字，不抢前台、不动鼠标、不用虚拟机。

**Cua Driver 下载**：
[点击前往](https://github.com/trycua/cua)

**文档**：
[实验记录](docs/FINDINGS.md) |
[English README](README.en.md)

|  环境  | 版本 |
| :----: | :--: |
|   OS   | [![macOS](https://img.shields.io/badge/macOS-27-white?logo=apple&logoColor=white)](https://www.apple.com/macos/) |
|  微信  | [![Wechat](https://img.shields.io/badge/%E5%BE%AE%E4%BF%A1-4.1.8-07c160?logo=wechat&logoColor=white)](https://mac.weixin.qq.com/) |
| Cua Driver | [![Cua Driver](https://img.shields.io/badge/Cua%20Driver-MCP-black)](https://github.com/trycua/cua) |

## 安装

前置条件：Mac 上装好 [Cua Driver](https://github.com/trycua/cua)，并给它「辅助功能」和「屏幕录制」权限；agent 里能调用 Cua Driver 的工具（MCP 或 CLI）。

用 [skills CLI](https://github.com/vercel-labs/skills)（需要 Node.js）：
```shell
npx skills add wousp112/wechat-bg-cua        # 装到当前项目
npx skills add wousp112/wechat-bg-cua -g     # 装到用户目录，所有项目可用
```

手动安装：把 `skills/wechat-cua` 整个目录复制到 agent 的 skills 目录。
```shell
git clone https://github.com/wousp112/wechat-bg-cua.git
cp -R wechat-bg-cua/skills/wechat-cua ~/.claude/skills/    # Claude Code
cp -R wechat-bg-cua/skills/wechat-cua ~/.agents/skills/    # Codex 等读 ~/.agents/skills 的 agent
```

装好后对 agent 说「在微信里打开文件传输助手」这类话即可触发。操作手册在 [SKILL.md](skills/wechat-cua/SKILL.md)。

## 能做什么

| 能力 | 条件 | 依据 |
| :--- | :--- | :--- |
| 点开会话 | ✅ 后台 | 真鼠标停在 A 行，后台点 B 行，打开的是 B：微信认事件坐标，不认真鼠标 |
| 翻聊天记录 | ✅ 后台 | 后台上滚 10 格，切到前台看到更早的消息；再后台下滚 10 格，切到前台回到原处 |
| 往当前会话打字 | ✅ 后台 | `type_text` 和 `cmd+v` 粘贴都进了当前会话的输入框 |
| 搜索 | ✅ 前台 | 微信在前台、光标在搜索框时，前台键盘输入进了搜索框；后台 `type_text` 进的是当前会话的输入框 |
| 读消息 | ⚠️ 截图，可能是旧画面 | 微信在后台时窗口常常不重绘：后台打字后截图里输入框是空的，切到前台后字才出现 |

## 状态检查
每次操作前后看一眼状态（skill 会自动跑）：
```shell
$ sh skills/wechat-cua/scripts/wx_state.sh
20:25:14 pid=4242 dumps=6 front=Terminal
```
四项依次是时间、微信 pid、崩溃文件数、前台程序。pid 变了或崩溃文件变多，立刻停下。

## 示例
> [!NOTE]
> 需要先装好 Cua Driver，并给它「辅助功能」和「屏幕录制」权限。下面是 Agent 里的 MCP 调用，CLI 参数相同。x、y 是上一张截图里的像素坐标。

**请先登录 Mac 微信客户端**

```js
// 找到微信主窗口，记下 pid 和 window_id
list_windows({app: "WeChat"})

// 后台点开一个会话
run_steps({pid: 4242, window_id: 12345, delivery_mode: "background",
  steps: [{tool: "click", args: {x: 300, y: 387}}]})

// 后台翻聊天记录
scroll({pid: 4242, window_id: 12345, x: 750, y: 460, direction: "up", amount: 10})

// 后台往当前会话打字（不会发送；发送要回车，交给人）
type_text({pid: 4242, window_id: 12345, text: "你好"})
```

**看结果**：后台操作后，截图可能还是旧画面。让微信到前台一下再截图：

```js
bring_to_front({pid: 4242, window_id: 12345})
get_window_state({pid: 4242, window_id: 12345, include_accessibility_tree: false})
// 看完用 bring_to_front 把原来的程序切回来
```

**搜索并打开一个会话**：搜索框只认前台键盘。

```js
bring_to_front({pid: 4242, window_id: 12345})
run_steps({pid: 4242, window_id: 12345, delivery_mode: "foreground", steps: [
  {tool: "click", args: {x: 140, y: 18}},                              // 搜索框
  {tool: "type_text", args: {text: "文件传输助手", delivery_mode: "foreground", delay_ms: 30}}
]})
// 结果在一个单独的弹出窗口里：list_windows 找到它，截图，后台点结果行
```

## 原理

**微信怎么发现自动化。** 微信主程序库导入了 `CGEventTapCreateForPid`、`CGEventGetIntegerValueField`、`proc_pidpath`：它能监听发给自己的输入事件，读出事件的来源进程，再查出来源程序的路径。社区反馈里，电脑操控 Agent 被微信强制退出重登，多发生在打字那一下。本仓库的测试里，后台点击、滚动、打字、粘贴都没有触发掉线。

**后台点击怎么做到。** Cua Driver 的后台点击分两步：
1. 让微信「以为自己是活动窗口」，但不把窗口提到最前（左上角红黄绿按钮从灰变彩色）。
2. 把鼠标事件直接投给微信进程（`SLEventPostToPid`），不经过真鼠标，所以你的鼠标不动。

腾讯 WorkBuddy 的电脑操控插件（MIT 协议）是同一类做法，日志里叫「FS 裸投递」：`SLPSSetFrontProcessWithOptions` + `CGEventPostToPid`，事件里写目标 pid 和窗口号。它的打字工具也是剪贴板粘贴。

**截图为什么会是旧的。** 微信在后台时，窗口内容常常不重绘，截图停在上一次重绘的画面。所以后台滚动、打字之后，截图看起来「没反应」，其实已经生效。切到前台一下，画面就更新了。

**打字为什么进当前会话。** 推测：`type_text` 按进程投递按键时，微信把按键交给当前会话的输入框，不管搜索框里有没有光标。前台键盘事件走系统的正常路径，交给真正有焦点的控件，所以能进搜索框。

## 为什么不需要虚拟机

另一种做法是把微信放进 macOS 虚拟机（Tart），Agent 通过 VNC 截图、点击、滚动、粘贴来操作（[原文](https://github.com/lycfyi/yskills/blob/main/docs/vnc-agent-desktop.md)）。

| | 宿主机（本仓库） | 虚拟机 + VNC |
| :--- | :--- | :--- |
| 资源 | 不额外占用 | 一台虚拟机（原文 4 核 / 8 GB） |
| 打扰 | 点击、滚动、打字都在后台；看结果和搜索时微信要到前台一下 | 完全隔离，宿主机不受影响 |
| 登录 | 用你平时那个微信 | 同一个号只能一处桌面登录，虚拟机里登录会把宿主机上的挤下线 |
| 滚动 | 后台，一次 10 格 | 能滚但慢：原文说一格约 1 像素 |
| 打字 | 后台进当前会话；搜索用前台键盘 | 剪贴板粘贴中文 |

日常用：宿主机更轻，不另开虚拟机，不换登录设备。要和日常微信完全隔离，用虚拟机。

## 常见问题

**Q：后台滚动 / 打字之后截图没变？**
A：多半已经生效，只是微信没重绘。`bring_to_front` 微信再截图。

**Q：能自动回复、群发吗？**
A：不建议。打字只到输入框，发送要回车；先截图确认会话标题，再由人按发送。

**Q：Windows 微信能用吗？**
A：不能。本仓库只针对 Mac 微信 4.1.8。

## 注意事项
- **打字前确认当前会话。** 后台打字进的是当前打开的会话，不是你刚点的搜索框。
- **不要让 Agent 按回车。**
- **截图里是你的聊天内容。** 发给云端模型前想清楚。
- 只在 Mac 微信 4.1.8 上测过，微信更新后可能失效。

## 交流

有问题或新发现，欢迎提 [Issue](https://github.com/wousp112/wechat-bg-cua/issues)。

## 最后
如果对您有帮助，希望可以帮忙点个Star，如果您正在研究同样的问题，可以将右上角的 Unwatch 点为 Watching，以便在我更新实验结论后及时收到通知，感谢您的支持！

## 免责声明
代码仅用于对 macOS 后台输入技术的交流学习使用，禁止用于实际生产项目，请勿用于非法用途和商业用途！自动化操作个人微信可能违反微信服务条款，导致账号被限制或封禁，风险由使用者自行承担。如因此产生任何法律纠纷，均与作者无关！
