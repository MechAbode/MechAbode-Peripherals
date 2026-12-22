# MechAbode Peripherals — User Guide

## 1. Overview

MechAbode Peripherals is a Windows desktop app with two independent modules: **Xbox controller** and **Phone mouse**. They are opt-in and do not inject input until enabled. Use the language button in the top-right corner to switch between English and Simplified Chinese.

## 2. Xbox controller

1. Connect an XInput-compatible controller.
2. Open the Xbox controller tab and select **Start monitoring**. The app checks the four XInput slots and shows live buttons, stick axes, and triggers.
3. Select a controller slot if more than one device is connected.
4. Choose **Enable desktop control** to begin sending mapped input to Windows. Press `F8` to toggle control when the hotkey is available.
5. To stop scanning, select **Stop monitoring**. This releases held keys and mouse buttons and closes the input monitor.

### Stick settings

Each stick can control the pointer, scroll, send arrow keys, or remain off. Adjust pointer speed, scroll speed, dead zone, response curve, trigger threshold, and vertical inversion to suit the controller.

### Button mappings and profiles

Choose the action for each controller button in the mapping list. Use **Save** to update the current profile, **Save as** for a named profile, **Import** to load a profile JSON file, and **Export** to save the active profile. The built-in default profile cannot be deleted.

### Vibration and drift test

The vibration test is available only if the connected controller and XInput driver expose vibration. Run the drift test with the controller resting on a flat surface and do not touch the sticks during the three-second sample.

## 3. Phone mouse

1. Open the Phone mouse tab and select **Enable phone mouse**.
2. Scan the QR code or open the LAN address on the phone. If the same phone was paired before, it can reconnect automatically while its browser retains local storage.
3. Enter the six-digit pairing code if prompted. Codes expire after ten minutes. A maximum of eight phone browser identities can be paired.
4. Use one finger to move the pointer. Use two fingers for vertical scrolling. The buttons below the touchpad provide left, middle, right, and double click, common shortcuts, arrow keys, Page Up/Page Down, and text input.
5. Select **Stop phone mouse** on the PC to close the web server.

The phone server uses port `8767` when available. If another program already uses that port, the app chooses an available port and updates the address and QR code. Wi-Fi isolation, firewall rules, or a VPN can block the phone from reaching the computer.

### USB connection

Connect an Android phone by USB, enable USB debugging, and approve the computer on the phone. With phone mouse mode enabled, select **Open on connected Android device**. The app uses the included ADB tool to reverse the local port and open the control page in the phone's browser. Revoke USB debugging authorization in Android settings if the computer should no longer be trusted.

## 4. Text and voice entry

Open **Text input**, type a message, and choose whether Enter should be sent after it. The phone's system keyboard can offer its own dictation button. This application does not capture microphone audio itself.

## 5. Data storage

Profile settings and hashed phone-pairing identities are stored in:

```text
%LOCALAPPDATA%\MechAbode\Peripherals\
```

No conversation history, recordings, or cloud account data are created by this application.

## 6. Troubleshooting

- **No controller detected** — check that the controller is visible to Windows as an XInput device, reconnect it, and try another controller slot.
- **The controller is detected but desktop control is unavailable** — run the portable app on Windows 10 or later. A controller driver or system policy may block synthetic input.
- **The phone cannot open the address** — check the address and port, allow the app through Windows Firewall on a trusted private network, and confirm that both devices are on the same reachable LAN. Disable guest isolation or VPN routing for the test.
- **Pairing code rejected** — refresh the code on the PC. It expires after ten minutes and has a limited number of attempts.
- **USB device is missing** — approve the USB debugging prompt, reconnect the cable, and check that only one Android device is connected.
- **A phone reconnects to an old computer** — use **Reset pairing** on the PC and forget the saved browser connection on the phone.

## 7. Safety

Only enable desktop control when you intend to use it. The phone service is exposed to the local network while enabled, so use it on a trusted network and stop it after use. The pairing code is a temporary credential. Do not share it or scan a QR code from an untrusted PC.
