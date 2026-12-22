from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from peripherals.gamepad.gamepad_service import GamepadService  # noqa: E402
from peripherals.gamepad.mobile_mouse import MobileMouseController  # noqa: E402
from peripherals.server.phone_server import PhoneMouseServer  # noqa: E402


_stdout_lock = threading.Lock()
_controller = MobileMouseController()
_phone_server = PhoneMouseServer(_controller, ROOT / "renderer")


def _write_message(payload: dict[str, Any]) -> None:
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    with _stdout_lock:
        sys.stdout.write(encoded + "\n")
        sys.stdout.flush()


def _emit(event: str, data: Any) -> None:
    _write_message({"type": "event", "event": event, "data": data})


_gamepad = GamepadService(_emit)


def _adb_path() -> Path | None:
    candidates = [
        ROOT / "assets" / "vendor" / "platform-tools" / "adb.exe",
        Path(os.environ.get("ANDROID_SDK_ROOT", "")) / "platform-tools" / "adb.exe",
        Path(os.environ.get("ANDROID_HOME", "")) / "platform-tools" / "adb.exe",
    ]
    for candidate in candidates:
        if str(candidate) not in {".", ""} and candidate.is_file():
            return candidate
    return None


def _run_adb(args: list[str], timeout: float = 8.0) -> subprocess.CompletedProcess[str]:
    executable = _adb_path()
    if not executable:
        raise RuntimeError("Android Platform Tools (adb) was not found. Install it or set ANDROID_SDK_ROOT.")
    startupinfo = None
    creationflags = 0
    if os.name == "nt":
        startupinfo = subprocess.STARTUPINFO()
        startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        creationflags = subprocess.CREATE_NO_WINDOW
    return subprocess.run([str(executable), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=timeout,
                          check=False, startupinfo=startupinfo, creationflags=creationflags)


def _phone_status() -> dict[str, Any]:
    server_state = _phone_server.snapshot()
    controller_state = _controller.snapshot()
    pairing = _controller.pairing_status()
    return {**controller_state, **pairing, **server_state,
            "enabled": bool(controller_state.get("enabled"))}


def _open_phone_over_usb() -> dict[str, Any]:
    server_state = _phone_server.start()
    result = _run_adb(["devices"])
    if result.returncode != 0:
        raise RuntimeError((result.stderr or result.stdout or "adb devices failed").strip())
    rows = [line.strip().split()[0] for line in result.stdout.splitlines()[1:]
            if line.strip() and "\tdevice" in line]
    if not rows:
        raise RuntimeError("No authorized USB Android device was found. Enable USB debugging and approve the computer.")
    if len(rows) > 1:
        raise RuntimeError("More than one Android device is connected. Leave one device connected and retry.")
    serial = rows[0]
    reverse = _run_adb(["-s", serial, "reverse", f"tcp:{server_state['port']}",
                        f"tcp:{server_state['port']}"])
    if reverse.returncode != 0:
        raise RuntimeError((reverse.stderr or reverse.stdout or "Could not configure ADB reverse.").strip())
    pair_code = str(_controller.pairing_status().get("pair_code") or "")
    query = f"?{urlencode({'pair': pair_code})}" if pair_code else ""
    local_url = f"http://127.0.0.1:{server_state['port']}/mouse{query}"
    launch = _run_adb(["-s", serial, "shell", "am", "start", "-a",
                       "android.intent.action.VIEW", "-d", local_url])
    if launch.returncode != 0:
        raise RuntimeError((launch.stderr or launch.stdout or "Could not open the phone control page.").strip())
    return {**server_state, "usb_connected": True, "usb_url": local_url,
            "device_serial": serial, "opened": True}


def dispatch(command: str, payload: dict[str, Any]) -> Any:
    if command == "ping":
        return {"ok": True, "app": "MechAbode Peripherals"}
    if command == "gamepad.activate":
        if _controller.snapshot().get("enabled"):
            _controller.disable()
            _phone_server.stop()
        return _gamepad.activate()
    if command == "gamepad.stop":
        return _gamepad.stop_monitoring()
    if command == "gamepad.state":
        return _gamepad.snapshot()
    if command == "gamepad.subscribe":
        return _gamepad.set_subscribed(bool(payload.get("enabled")))
    if command == "gamepad.slot":
        return _gamepad.select_slot(int(payload.get("slot", 0)))
    if command == "gamepad.enabled":
        enabled = bool(payload.get("enabled"))
        if enabled and _controller.snapshot().get("enabled"):
            _controller.disable()
            _phone_server.stop()
        return _gamepad.set_enabled(enabled, payload.get("auto_enable"))
    if command == "gamepad.auto_enable":
        return _gamepad.set_auto_enable(bool(payload.get("enabled")))
    if command == "gamepad.profile.select":
        return _gamepad.select_profile(str(payload.get("name") or ""))
    if command == "gamepad.profile.save":
        return _gamepad.save_profile()
    if command == "gamepad.profile.save_as":
        return _gamepad.save_as_profile(str(payload.get("name") or ""), bool(payload.get("overwrite")))
    if command == "gamepad.profile.delete":
        return _gamepad.delete_profile()
    if command == "gamepad.profile.import":
        return _gamepad.import_profile(str(payload.get("path") or ""))
    if command == "gamepad.profile.export":
        return _gamepad.export_profile(str(payload.get("path") or ""))
    if command == "gamepad.binding":
        return _gamepad.set_binding(str(payload.get("control") or ""), str(payload.get("action") or "none"))
    if command == "gamepad.settings":
        return _gamepad.update_settings(dict(payload.get("values") or {}))
    if command == "gamepad.drift.start":
        return _gamepad.start_drift_test()
    if command == "gamepad.rumble":
        return _gamepad.rumble(str(payload.get("mode") or "stop"),
                               int(payload.get("left", 60)), int(payload.get("right", 60)))
    if command == "mobile_mouse.state":
        return _phone_status()
    if command == "mobile_mouse.enable":
        if _gamepad.snapshot().get("enabled") or _gamepad.auto_enable:
            _gamepad.set_enabled(False, auto_enable=False)
        _phone_server.start()
        try:
            _controller.enable()
        except Exception:
            _phone_server.stop()
            raise
        return _phone_status()
    if command == "mobile_mouse.disable":
        result = _controller.disable()
        _phone_server.stop()
        return {**result, **_phone_status()}
    if command == "mobile_mouse.refresh_pairing":
        result = _controller.refresh_pairing_code()
        return {**_phone_status(), **result}
    if command == "mobile_mouse.unpair":
        result = _controller.unpair_devices()
        return {**_phone_status(), **result}
    if command == "mobile_mouse.open_usb":
        if not _controller.snapshot().get("enabled"):
            raise RuntimeError("Enable phone mouse control before opening it over USB.")
        return _open_phone_over_usb()
    if command == "app.close":
        _controller.disable()
        _phone_server.stop()
        _gamepad.close()
        return {"ok": True}
    raise ValueError(f"Unknown command: {command}")


def main() -> None:
    for raw in sys.stdin:
        request: Any = {}
        try:
            request = json.loads(raw)
            if not isinstance(request, dict):
                raise ValueError("Request must be an object.")
            request_id = str(request.get("id") or "")
            command = str(request.get("command") or "")
            payload = request.get("payload")
            if not isinstance(payload, dict):
                payload = {}
            result = dispatch(command, payload)
            _write_message({"type": "response", "id": request_id,
                            "ok": True, "result": result})
        except Exception as error:  # noqa: BLE001
            _write_message({"type": "response", "id": str(request.get("id") or "")
                            if isinstance(request, dict) else "",
                            "ok": False, "error": str(error) or error.__class__.__name__})
    try:
        _controller.disable()
        _phone_server.stop()
        _gamepad.close()
    except Exception:
        pass


if __name__ == "__main__":
    main()
