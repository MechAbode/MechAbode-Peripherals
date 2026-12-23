# Python GUI Edition

## Scope

Version 1.1.0 adds a native Tkinter desktop interface while reusing the existing Python phone-mouse, XInput controller, and pairing services. The Electron edition remains separate, and the existing browser phone-control page is still used.

The Python edition currently includes phone-mouse service controls, pairing code and QR display, URL copy/open, USB launch, Xbox controller scanning, desktop-control toggles, button mappings, and profile import/export. Advanced sensitivity, drift-test, and vibration controls remain in the Electron edition.

Both desktop editions use the same per-user data directory at `%LOCALAPPDATA%\MechAbode\Peripherals`. Controller profiles and paired-phone records can be shared. The phone browser continues to connect to the local web page served by the PC.

## Does Python make it smaller?

Tkinter uses Python's Tcl/Tk GUI components and does not require Electron/Chromium. The release uses a PyInstaller one-file executable. The built archive size is recorded in `CHANGELOG.md` and the GitHub release. Actual size depends on the Python/Tk runtime, QR support, and ADB components, so Python does not guarantee a smaller package by itself.

## Windows compatibility

| Windows version | Status | Notes |
| --- | --- | --- |
| Windows 8 / 8.1 | Target | Built with Python 3.8.10 and PyInstaller 4.10 |
| Windows 7 SP1 | Experimental target | Python 3.8 supports Windows 7. PyInstaller says Windows 7 should work but is not officially supported. This project has not been tested on a real Windows 7 device |
| Windows Vista | Unsupported | Requires an older runtime and packaging toolchain outside this edition |
| Windows XP | Unsupported | Would require an unmaintained legacy Python and packaging stack, which this project has not ported |
| Windows 10 / 11 | Supported | Build and basic tests completed on the development machine |

Python 3.8.10 no longer receives security updates. Legacy Windows and runtimes carry security and compatibility risks. Use them only in controlled environments. This build was produced on the Windows 10 development machine. The Windows 8 target still needs device testing. Windows 7 needs testing for launch, USB, LAN, and controller input. Windows 7/8 may require Microsoft's Universal C Runtime updates.

## Package size comparison

The Python GUI ZIP is about 15.1 MB. The Electron 1.0.0 ZIP is 173.6 MB, so this archive is about 91% smaller in this comparison. This applies to these two build artifacts and does not mean every Python GUI will have the same size advantage.

## Run from source

```powershell
py -3.8 -m pip install -r python_gui\requirements.txt
py -3.8 python_gui\app.py
```

## Build the portable package

Install Python 3.8 with Tk support, set its executable path, and run:

```powershell
$env:MECHABODE_PYTHON38 = 'C:\Path\To\Python38\python.exe'
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\build-python-gui.ps1
```

The archive is written to `release\MechAbode-Peripherals-1.1.0-python-win-x64-portable.zip`. Extract it and run `MechAbode Peripherals.exe`. Python and Electron do not need to be installed on the target PC.
