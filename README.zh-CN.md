# 美科博得外设 · MechAbode Peripherals

**美科博得外设（MechAbode Peripherals）** 是独立的 Windows 桌面外设工具，采用 Electron + Python 架构，提供 Xbox/XInput 手柄桌面控制和手机鼠标两项功能。界面支持简体中文与英文。

## 功能

- 检测 XInput 手柄，配置摇杆、按键、鼠标/滚轮/方向键映射，保存、导入和导出配置，测试震动与摇杆漂移。
- 手机浏览器通过局域网连接电脑，支持单指移动指针、双指滚动、鼠标左/中/右键、左键双击、快捷键、方向键、翻页键和文字输入。
- 使用六位短时配对码连接手机，电脑本地只保存手机设备凭据的哈希值。
- 可选 Android USB 转发，使用 ADB 在手机浏览器打开控制页，不需要安装 Companion APK。
- 中英文桌面界面和手机端界面。
- 输入控制在本机运行，无需账户，也不会把按键或鼠标事件发送到 MechAbode 服务器。

## 系统要求

- Windows 10 或更高版本，64 位。
- 手柄功能需要兼容 XInput 的控制器。
- 手机鼠标需要现代手机浏览器。
- Wi-Fi 模式下手机与电脑必须能在局域网中互相访问。访客网络隔离可能阻止连接。
- USB 模式需要启用 Android USB 调试并授权电脑。免安装包中已包含 ADB。

## 从源码运行

安装 Node.js 20 或更新版本，以及 Python 3.12 或更新版本，然后执行：

```powershell
npm install
npm start
```

如果 Python 不在默认位置，可以先把 `MECHABODE_PYTHON` 设置为 `python.exe` 的完整路径。

## 制作 Windows 免安装包

```powershell
npm install
npm run build:portable
```

脚本会把 Electron、Python 官方嵌入式运行时、应用源码和 ADB 放入 `release/MechAbode-Peripherals-win-x64/`，并创建 ZIP。解压后直接运行，不需要安装程序。构建缓存没有 Python 时，脚本会从 python.org 下载。

## Python GUI 预览版

项目还提供一个独立的 Tkinter 桌面版，可从[Python GUI 版本说明](docs/PYTHON_GUI_EDITION.zh-CN.md)了解功能、兼容范围和构建方式。它复用现有 Python 服务，与 Electron 版共享本机用户配置。

此预览使用 Python 3.8.10，目标为 Windows 8，Windows 7 尚未进行实体设备测试。XP 和 Vista 不支持。Python 3.8.10 已停止安全更新。

## 手机连接

1. 在电脑端打开“手机鼠标”，启用服务。
2. 用手机扫描二维码，或在手机浏览器打开电脑显示的地址。
3. 浏览器要求配对时，输入电脑端显示的六位配对码。
4. 单指移动指针，双指上下滑动滚动。触控板下方提供鼠标按键和键盘快捷键。
5. 使用完毕后，在电脑端停止服务。

服务只在启用时监听局域网，优先使用 `8767` 端口，若被占用则自动选择其他可用端口。配对码十分钟后过期，且输错次数有限。请把配对码视为临时访问凭据。

## 数据与隐私

手柄配置和配对设备哈希保存在 `%LOCALAPPDATA%\MechAbode\Peripherals`。手机流量通过局域网内的 HTTP 连接。USB 模式只通过已授权的 ADB 设备转发本地控制页。请勿对不信任的设备启用 USB 调试。

输入文字时可以使用手机键盘自带的语音听写。应用本身不会录制或上传麦克风音频。

## 开源许可

新编写的应用代码采用 Apache-2.0。迁移的手柄实现保留其目录内 MIT 许可。二维码库使用 MIT 许可，Android Platform-Tools 的声明随 ADB 文件一并提供。详情见 [第三方许可说明](THIRD_PARTY_NOTICES.md)。

## 使用说明

- [English user guide](docs/USER_GUIDE.en.md)
- [简体中文使用说明](docs/USER_GUIDE.zh-CN.md)

