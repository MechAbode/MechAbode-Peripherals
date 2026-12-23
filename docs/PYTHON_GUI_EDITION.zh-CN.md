# Python GUI 版本说明

## 版本定位

MechAbode Peripherals 1.1.0 新增 Tkinter 原生桌面界面，继续复用项目现有的 Python 手机鼠标、XInput 手柄和配对服务。Electron 版保持独立，原有浏览器端手机控制页也继续使用。

Python 版目前提供手机鼠标服务启停、配对码及二维码、地址复制、浏览器打开、USB 打开，以及 Xbox 手柄扫描、桌面控制启停、按键映射和配置导入导出。更细的灵敏度、漂移测试和震动设置仍在 Electron 版中。

两种桌面版共享本机用户配置目录 `%LOCALAPPDATA%\MechAbode\Peripherals`，手柄配置和手机配对记录可以共用。手机浏览器仍访问电脑端提供的本地网页。

## Python GUI 是否更小

Tkinter 使用 Python 自带的 Tcl/Tk GUI 组件，应用不需要 Electron/Chromium。发布包采用 PyInstaller 单文件形式。实际体积会在构建后记入 `CHANGELOG.md` 和 GitHub Release，体积取决于 Python/Tk 运行库、二维码和 ADB 组件，Python GUI 并非天然保证更小。

## Windows 兼容范围

| 系统 | 状态 | 说明 |
| --- | --- | --- |
| Windows 8 / 8.1 | 目标支持 | 使用 Python 3.8.10 和 PyInstaller 4.10 构建 |
| Windows 7 SP1 | 实验目标 | Python 3.8 支持 Windows 7；PyInstaller 文档称 Windows 7 应可运行，但未列为正式支持平台。本项目尚未在真实 Win7 设备验证 |
| Windows Vista | 不支持 | 需要更旧的运行时及打包工具，未纳入此版本 |
| Windows XP | 不支持 | 需要已停止维护的旧 Python 和旧打包链，当前项目没有进行该移植 |
| Windows 10 / 11 | 支持 | 当前开发机完成构建与基本测试 |

Python 3.8.10 已停止安全更新。旧系统与旧运行时可能存在安全和兼容风险。旧版 Windows 仅建议用于受控环境。当前构建在 Windows 10 开发机完成，Windows 8 目标支持仍需目标设备实测。Windows 7 结果还需实测启动、USB、局域网和手柄输入。Windows 7/8 设备可能需要 Microsoft Universal CRT 更新组件。

## 体积对比

本次构建的 Python GUI ZIP 约 15.1 MB，Electron 1.0.0 ZIP 为 173.6 MB，压缩包约小 91%。这是当前这两个构建产物的对比，不代表所有 Python GUI 都会有同样的体积优势。

## 源码运行

```powershell
py -3.8 -m pip install -r python_gui\requirements.txt
py -3.8 python_gui\app.py
```

## 构建便携包

安装含 Tk 的 Python 3.8 后设置环境变量并运行：

```powershell
$env:MECHABODE_PYTHON38 = 'C:\Path\To\Python38\python.exe'
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build-python-gui.ps1
```

生成包在 `release\MechAbode-Peripherals-1.1.0-python-win-x64-portable.zip`。解压后运行 `MechAbode Peripherals.exe`，无需安装 Electron 或 Python。
