# Third-party notices

## Controller implementation

The files in `peripherals/gamepad/` are derived from the MechAbode gamepad companion implementation and retain the MIT license shipped at `peripherals/gamepad/LICENSE`.

## QR Code Generator for JavaScript

`assets/vendor/qrcode-generator.js` is by Kazuhiko Arase and is distributed under the MIT license. Its copyright and license notice are preserved in the source file.

## Android SDK Platform-Tools

The ADB executable and companion DLLs in `assets/vendor/platform-tools/` are from Android SDK Platform-Tools for Windows. The accompanying upstream `NOTICE.txt` is included in the same directory. The USB feature is optional and does not run ADB unless the user explicitly clicks the USB connection action.

## Electron

Electron is distributed under its upstream license. A portable package contains Electron binaries under the licenses and notices supplied by the Electron project. See <https://github.com/electron/electron/blob/main/LICENSE>.

## Python

The Electron portable package uses the official CPython embeddable distribution. The Python GUI edition is frozen with CPython 3.8.10. CPython licensing terms are available at <https://docs.python.org/3/license.html> and the redistributable package includes the Python license text.

## Python GUI dependencies

The Python GUI edition uses PyInstaller 4.10 and the Python `qrcode` package 7.4.2. Their license texts, along with notices for packaged Python build dependencies, are included in the portable archive under `THIRD_PARTY_LICENSES/`. PyInstaller is distributed under its GPL license with an exception for applications built by PyInstaller. The Python `qrcode` package is MIT-licensed.
