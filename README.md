中文 | [English](README.en.md)

# wechat-bg-cua  （适用 Mac 微信 4.1.8）

### 欢迎指出bug，欢迎pull requests

用 [Cua Driver](https://github.com/trycua/cua) 在**宿主机后台**操控 Mac 微信：点开会话、截图读消息，不抢前台、不动鼠标、不用虚拟机。翻聊天记录时把微信切到前台再滚。

**目前在后台确定能用的只有点开会话。** 滚动要切前台，打字会进当前会话的输入框；测试次数很少，详见[注意事项](#注意事项)。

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
| Python | [![Python](https://img.shields.io/badge/Python-3.X-blue?logo=python&logoColor=white)](https://www.python.org/) **（只有实验脚本需要，要装 pyobjc）** |

## 能做什么

| 能力 | 条件 | 依据 |
| :--- | :--- | :--- |
| 点开会话 | ✅ 后台 | 6 次里 4 次一次生效（失败的是最早 2 次）；真鼠标停在 A 行，后台点 B 行，打开的是 B |
| 读消息 | ✅ 截图 | 微信 4.x 是 Qt 写的，辅助功能树里没有聊天内容 |
| 翻聊天记录 | ⚠️ 只能前台 | 微信在后台时滚不动（4 次）；微信在前台、真鼠标在聊天区时 `scroll` 能滚（2 次）。要切前台、动真鼠标，就不再是后台了 |
| 打字 | ⚠️ 别用 | 唯一一次测试：后台点了搜索框再打字，字进了当前会话的输入框 |
| 被踢下线 | 测试期间 0 次 | 样本小，不代表长期安全 |

## 获取wechat-bg-cua
终端：
```shell
git clone https://github.com/wousp112/wechat-bg-cua.git
cd wechat-bg-cua
```
每次操作前后看一眼状态：
```shell
$ scripts/wx_state.sh
20:25:14 pid=4242 dumps=6 front=Terminal
```
四项依次是时间、微信 pid、崩溃文件数、前台程序。pid 变了或崩溃文件变多，立刻停下。

## 示例
> [!NOTE]
> 需要先装好 Cua Driver，并给它「辅助功能」和「屏幕录制」权限。下面是 Agent 里的 MCP 调用，CLI 参数相同。

**请先登录 Mac 微信客户端**

```js
// 找到微信主窗口，记下 pid 和 window_id
list_windows({app: "WeChat"})

// 截图读消息
get_window_state({pid: 4242, window_id: 12345, include_accessibility_tree: false})

// 后台点开一个会话：x、y 是上一张截图里那一行的像素坐标
run_steps({
  pid: 4242, window_id: 12345, delivery_mode: "background",
  steps: [{tool: "click", args: {x: 300, y: 387}}],
  observe: {include_screenshot: true, include_accessibility_tree: false}
})
// 驱动会回「effect not verified」。看返回的截图，没打开就再点一次
```

**翻聊天记录**：微信切到前台，真鼠标放在聊天区，再滚：

```js
scroll({pid: 4242, window_id: 12345, x: 750, y: 460, direction: "up", amount: 3})
```

## 原理

**微信怎么发现自动化。** 微信主程序库导入了 `CGEventTapCreateForPid`、`CGEventGetIntegerValueField`、`proc_pidpath`：它能监听发给自己的输入事件，读出事件的来源进程，再查出来源程序的路径。社区反馈里，电脑操控 Agent 被微信强制退出重登，多发生在打字那一下。

**后台点击怎么做到。** Cua Driver 的后台点击分两步：
1. 让微信「以为自己是活动窗口」，但不把窗口提到最前（左上角红黄绿按钮从灰变彩色）。
2. 把鼠标事件直接投给微信进程（`SLEventPostToPid`），不经过真鼠标，所以你的鼠标不动。

腾讯 WorkBuddy 的电脑操控插件（MIT 协议）是同一类做法，日志里叫「FS 裸投递」：`SLPSSetFrontProcessWithOptions` + `CGEventPostToPid`，事件里写目标 pid 和窗口号。

**滚动为什么要前台。** 后台点击让窗口变活动之后，同样的滚轮事件仍然不动；微信在前台、真鼠标在聊天区时就能滚。微信对滚轮的要求比点击严。

WorkBuddy 给微信单独做了「分阶段滚动」（像触控板那样分开始、进行、结束三段）。`scripts/phased_scroll.py` 照它的反汇编写成，目前连前台都滚不动，见[实验记录](docs/FINDINGS.md)。

**打字为什么进当前会话。** 我们的推断（未验证）：每次后台动作都让窗口重新变活动，微信窗口一变活动，就把焦点还给当前会话的输入框。只测过一次，不要依赖它。

## 为什么不需要虚拟机

另一种做法是把微信放进 macOS 虚拟机（Tart），Agent 通过 VNC 截图、点击、滚动、粘贴来操作（[原文](https://github.com/lycfyi/yskills/blob/main/docs/vnc-agent-desktop.md)）。

| | 宿主机（本仓库） | 虚拟机 + VNC |
| :--- | :--- | :--- |
| 资源 | 不额外占用 | 一台虚拟机（原文 4 核 / 8 GB） |
| 打扰 | 点击、读消息不抢前台、不动鼠标；滚动要切前台 | 完全隔离，宿主机不受影响 |
| 登录 | 用你平时那个微信 | 同一个号只能一处桌面登录，虚拟机里登录会把宿主机上的挤下线 |
| 滚动 | 前台能滚 | 能滚但慢：原文说一格约 1 像素 |
| 打字 | 只进当前会话 | 剪贴板粘贴中文 |

点开会话、读当前这一屏，宿主机更轻：不另开虚拟机，不换登录设备。要在后台翻历史、要打字、或想和日常微信完全隔离，虚拟机更完整。两种都不能保证不被风控。

## 常见问题

**Q：能翻聊天记录吗？**
A：后台不能。把微信切到前台、真鼠标放在聊天区才能滚，见[示例](#示例)。看最新消息也可以后台点「N 条新消息」按钮，或重新点开会话回到底部。

**Q：能自动回复、群发吗？**
A：不建议。后台打字的落点不可靠，多一个回车就可能发给错误的人。要发消息，先截图确认会话，再由人按发送。

**Q：会被封号吗？**
A：我们测试期间没掉线，但次数很少，不能说明长期安全。先用小号试。

**Q：`phased_scroll.py` 跑了没反应？**
A：先确认启动它的终端或 IDE 有「辅助功能」权限，否则系统会静默丢掉事件（脚本会先检查）。有权限也不动，是未解决问题，欢迎 PR。

**Q：Windows 微信能用吗？**
A：不能。本仓库只针对 Mac 微信 4.1.8。

## 注意事项
- **打字前先确认当前会话。** 不要用后台打字做搜索或导航，不要让 Agent 自己按回车。
- **点完看截图。** 驱动不验证点击结果，没打开就再点一次。
- **截图里是你的聊天内容。** 发给云端模型前想清楚。
- **测试很少。** 只在一台 Mac、一个微信版本（4.1.8）上测过：点开会话 6 次、滚动 6 次、打字 1 次。微信更新后可能失效。
- **最早两次后台点击没反应，原因没查清。**

## 交流

有问题或新发现，欢迎提 [Issue](https://github.com/wousp112/wechat-bg-cua/issues)。

## 最后
如果对您有帮助，希望可以帮忙点个Star，如果您正在研究同样的问题，可以将右上角的 Unwatch 点为 Watching，以便在我更新实验结论后及时收到通知，感谢您的支持！

## 免责声明
代码仅用于对 macOS 后台输入技术的交流学习使用，禁止用于实际生产项目，请勿用于非法用途和商业用途！自动化操作个人微信可能违反微信服务条款，导致账号被限制或封禁，风险由使用者自行承担。如因此产生任何法律纠纷，均与作者无关！
