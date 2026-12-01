中文 | [English](README.en.md)

# wechat-bg-cua  （适用 Mac 微信 4.1.8）

### 欢迎指出bug，欢迎pull requests

Mac 微信客户端后台操控的实测笔记：用 [Cua Driver](https://github.com/trycua/cua) 在**宿主机后台**点开会话、截图读消息，不抢前台、不动鼠标、不用虚拟机。

**目前确定能用的只有后台点击。** 后台滚动做不到，后台打字会进错输入框，详见[注意事项](#注意事项)。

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

| 能力 | 结果 | 依据 |
| :--- | :--- | :--- |
| 后台点开会话 | ✅ 能用 | 6 次里 4 次一次生效（失败的是最早 2 次），全程 0 次掉线 |
| 读消息 | ✅ 只能截图 | 微信 4.x 是 Qt 写的，辅助功能树里没有聊天内容 |
| 后台滚动 | ❌ 做不到 | 微信在后台时滚轮不起作用；在前台、真鼠标在聊天区时才能滚 |
| 后台打字 | ⚠️ 别用 | 实测字进了「当前打开的聊天」的输入框，没进刚点过的搜索框 |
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

// 截图读消息（微信的辅助功能树没有聊天内容，只看截图）
get_window_state({pid: 4242, window_id: 12345, include_accessibility_tree: false})

// 后台点开一个会话：x、y 是上一张截图里那一行的像素坐标
run_steps({
  pid: 4242, window_id: 12345, delivery_mode: "background",
  steps: [{tool: "click", args: {x: 300, y: 387}}],
  observe: {include_screenshot: true, include_accessibility_tree: false}
})
// 驱动会回「effect not verified」，属正常。一定看返回的截图确认，没打开就再点一次
```

## 原理

**微信为什么踢自动化工具。** 微信的主程序库导入了 `CGEventTapCreateForPid`、`CGEventGetIntegerValueField`、`proc_pidpath`。它能监听发给自己的输入事件，读出事件的来源进程，再查出来源程序的路径。社区反馈：有些电脑操控 Agent 操作微信会被强制退出重登，打字那一下最容易触发。

**后台点击为什么能用。** Cua Driver 的后台点击分两步：
1. 让微信「以为自己是活动窗口」，但不把窗口提到最前（左上角红黄绿按钮会从灰变彩色）。
2. 把鼠标事件直接投给微信进程，不经过真鼠标，所以你的鼠标不动。

腾讯 WorkBuddy 的电脑操控插件（MIT 协议）也是这一类做法。实测微信认的是事件里的坐标，不是真鼠标位置：真鼠标停在 A 行，后台点 B 行，打开的是 B。

**滚动为什么不行。** 微信在后台时，Cua Driver 的滚轮事件不起作用；先后台点一下让窗口变活动，再滚也一样。微信在前台、真鼠标在聊天区时，同样的事件能滚。关键是「前台」还是「真鼠标位置」，还没分开。

WorkBuddy 给微信单独做了「分阶段滚动」（像触控板那样分开始、进行、结束三段）。我们照它写了 `scripts/phased_scroll.py`，但它连微信在前台时都滚不动，可能是脚本有 bug，也可能是微信不认这种事件，还没查清。WorkBuddy 自己的记录也没有证明它能在后台滚动微信。

## 为什么不需要虚拟机

另一种做法是把微信放进 macOS 虚拟机（Tart），Agent 通过 VNC 截图、点击、滚动、粘贴来操作（[原文](https://github.com/lycfyi/yskills/blob/main/docs/vnc-agent-desktop.md)）。

| | 宿主机后台（本仓库） | 虚拟机 + VNC |
| :--- | :--- | :--- |
| 资源 | 不额外占用 | 一台虚拟机（原文 4 核 / 8 GB；X 上讨论称首次镜像约 25 GB，原文未写） |
| 打扰 | 不抢前台、不动鼠标，你照常用电脑 | 完全隔离，宿主机不受影响 |
| 登录 | 用你平时那个微信 | 同一个号只能一处桌面登录，虚拟机里登录会把宿主机上的挤下线 |
| 点击 | 多数一次生效，需截图确认 | 原文：20 个只读任务读对 19 个 |
| 滚动 | 后台做不到 | 能用但慢：一格约 1 像素，要几百格分批滚 |
| 打字 | 会进当前聊天，风险高 | 剪贴板粘贴中文；回车要人确认 |

说实话：宿主机后台目前只能「点开会话 + 读当前这一屏」。在这个范围内它更轻，不用另开虚拟机，也不用换登录设备。要翻历史、要打字、或想和日常微信完全隔离，虚拟机更完整。两种都不能保证不被风控。

## 常见问题

**Q：能自动回复、群发吗？**
A：不能，也不建议。后台打字的落点不可靠，多一个回车就可能发给错误的人。

**Q：能翻聊天记录吗？**
A：后台不行，因为滚不动。只能读当前这一屏；看最新消息可以点「N 条新消息」按钮，或重新点开会话回到底部。

**Q：会被封号吗？**
A：我们测试期间没掉线，但次数很少，不能说明长期安全。先用小号试。

**Q：`phased_scroll.py` 跑了没反应？**
A：先确认启动它的终端或 IDE 有「辅助功能」权限，否则系统会静默丢掉事件（脚本会先检查）。有权限也不动，就是上面说的未解决问题，欢迎 PR。

**Q：Windows 微信能用吗？**
A：不能。本仓库只针对 Mac 微信 4.1.8。

## 注意事项
目前只在一台 Mac、一个微信版本（4.1.8）上测过，测试次数很少，微信更新后可能失效。

- **后台打字会进错地方。** 实测：后台点了搜索框（截图显示它已获得焦点），接着后台打字，字却进了当前打开的聊天的输入框。不要用后台打字做搜索或导航，更不要让 Agent 自己按回车。
- **后台滚动做不到。** 见上文「原理」。
- **点击偶尔不生效。** 最早两次后台点击没反应，原因没查清。每次都要截图确认。
- **读消息只能截图。** 截图里是你的聊天内容，发给云端模型前想清楚。

## 交流

有问题或新发现，欢迎提 [Issue](https://github.com/wousp112/wechat-bg-cua/issues)。

## 最后
如果对您有帮助，希望可以帮忙点个Star，如果您正在研究同样的问题，可以将右上角的 Unwatch 点为 Watching，以便在我更新实验结论后及时收到通知，感谢您的支持！

## 免责声明
代码仅用于对 macOS 后台输入技术的交流学习使用，禁止用于实际生产项目，请勿用于非法用途和商业用途！自动化操作个人微信可能违反微信服务条款，导致账号被限制或封禁，风险由使用者自行承担。如因此产生任何法律纠纷，均与作者无关！
