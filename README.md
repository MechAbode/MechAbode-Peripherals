# MechAbode Peripherals

**MechAbode Peripherals (美科博得外设)** is a bilingual Windows desktop companion for using an XInput-compatible controller as a mouse and using a phone as a wireless or USB touchpad.

## Features

- XInput controller detection, stick and button mapping, pointer/scroll/key modes, profiles, vibration test, and drift sampling.
- Phone touchpad over the local network, with left/middle/right click, double click, two-finger scrolling, keyboard shortcuts, arrow/Page Up/Page Down keys, and text entry.
- Six-digit, time-limited phone pairing. Paired browser identities are stored as hashes on the PC.
- Optional Android USB connection through ADB reverse. The phone still uses its browser, so no companion APK is required.
- English and Simplified Chinese desktop and phone interfaces.
- Local-only operation. The application does not require an account or send device input to a MechAbode server.

## Requirements

- Windows 10 or later, 64-bit.
- An XInput-compatible controller for gamepad input.
- A phone with a modern browser for phone mouse mode.
- For Wi-Fi, both devices must be able to reach each other on the local network. Guest Wi-Fi isolation can prevent this.
- For USB, enable Android USB debugging and approve the PC. ADB is included in the portable package.

## Run from source

Install Node.js 20 or later and Python 3.12 or later, then run:

```powershell
npm install
npm start
```

If Python is not on the expected path, set `MECHABODE_PYTHON` to the full path of `python.exe` before starting Electron.

## Build the Windows portable package

```powershell
npm install
npm run build:portable
```

The script stages Electron, an official Python embeddable runtime, the application source, and ADB into `release/MechAbode-Peripherals-win-x64/`, then creates a ZIP. The app can be run from the extracted folder and does not need an installer. The build script downloads Python from python.org when its local build cache is empty.

## Python GUI preview

The repository also includes an independent Tkinter desktop edition. See [Python GUI Edition](docs/PYTHON_GUI_EDITION.en.md) for features, compatibility, and build instructions. It reuses the existing Python services and shares local user data with the Electron edition.

This preview uses Python 3.8.10 and targets Windows 8. Windows 7 has not been tested on a physical device. XP and Vista are unsupported. Python 3.8.10 no longer receives security updates.

## Phone connection

1. Open **Phone mouse** in the desktop app and enable the service.
2. Scan the QR code or open the displayed address in the phone browser.
3. Enter the six-digit pairing code if the browser asks for it.
4. Use one finger to move the pointer and two fingers to scroll. The remaining controls are visible below the touchpad.
5. Stop the service on the PC when finished.

The service binds to the local network only while enabled. It prefers port `8767` and uses another available port if that one is occupied. Pairing codes expire after ten minutes and have a limited number of attempts. Treat the code as a temporary access credential.

## Data and privacy

Controller profiles and paired-device hashes are stored under `%LOCALAPPDATA%\MechAbode\Peripherals`. Phone traffic is local HTTP on the selected LAN. The ADB option forwards only the local phone-control page over the authorized USB device. Do not enable USB debugging on a device you do not trust.

For phone text entry, the phone's keyboard can provide its own dictation feature. This app does not record or upload microphone audio.

## Licensing

New application code is provided under Apache-2.0. The extracted controller implementation retains the MIT license in `peripherals/gamepad/LICENSE`. The QR code generator is MIT-licensed, and Android Platform-Tools notices are included beside the bundled ADB files. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Documentation

- [English user guide](docs/USER_GUIDE.en.md)
- [简体中文使用说明](docs/USER_GUIDE.zh-CN.md)
- [中文项目说明](README.zh-CN.md)

