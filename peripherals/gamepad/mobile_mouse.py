"""On-demand remote mouse control for a paired phone browser."""

# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import hmac
import hashlib
import json
import math
import os
import secrets
import threading
import time
from pathlib import Path
from typing import Any



def _app_data_dir() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    base = Path(local_app_data) if local_app_data else Path.home() / "AppData" / "Local"
    return base / "MechAbode" / "Peripherals"


class MobileMouseController:
    """Injects a small, allow-listed set of mouse events without scanning devices."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._input: Any = None
        self._token = ""
        self._enabled = False
        self._pair_code = ""
        self._pair_code_expires_at = 0.0
        self._pair_attempts = 0
        self._pairing_path = _app_data_dir() / "mobile_mouse_devices.json"
        self._paired_devices = self._load_paired_devices()

    def _load_paired_devices(self) -> set[str]:
        try:
            data = json.loads(self._pairing_path.read_text(encoding="utf-8"))
            devices = data.get("devices", []) if isinstance(data, dict) else []
            return {value for value in devices
                    if isinstance(value, str) and len(value) == 64
                    and all(char in "0123456789abcdef" for char in value)}
        except (OSError, json.JSONDecodeError, TypeError):
            return set()

    def _save_paired_devices(self) -> None:
        self._pairing_path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self._pairing_path.with_suffix(".tmp")
        temporary.write_text(json.dumps({"version": 1,
                                         "devices": sorted(self._paired_devices)},
                                        ensure_ascii=False), encoding="utf-8")
        temporary.replace(self._pairing_path)

    def enable(self) -> str:
        if os.name != "nt":
            raise RuntimeError("Phone mouse input currently requires Windows.")
        with self._lock:
            if self._input is None:
                from .win_input import WinInput

                self._input = WinInput()
            self._token = secrets.token_urlsafe(24)
            self._pair_code = f"{secrets.randbelow(1_000_000):06d}"
            self._pair_code_expires_at = time.monotonic() + 600
            self._pair_attempts = 0
            self._enabled = True
            return self._token

    def disable(self) -> dict[str, Any]:
        with self._lock:
            self._enabled = False
            self._token = ""
            self._pair_code = ""
            self._pair_code_expires_at = 0.0
            input_api, self._input = self._input, None
            if input_api is not None:
                input_api.close()
            return {"enabled": False}

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {"enabled": self._enabled}

    def current_token(self) -> str:
        with self._lock:
            return self._token if self._enabled else ""

    def pairing_status(self) -> dict[str, Any]:
        with self._lock:
            code = (self._pair_code if self._enabled
                    and time.monotonic() < self._pair_code_expires_at
                    and self._pair_attempts < 5 else "")
            return {"pair_code": code, "paired_devices": len(self._paired_devices)}

    def refresh_pairing_code(self) -> dict[str, Any]:
        with self._lock:
            if not self._enabled:
                raise RuntimeError("Enable phone mouse control first.")
            self._pair_code = f"{secrets.randbelow(1_000_000):06d}"
            self._pair_code_expires_at = time.monotonic() + 600
            self._pair_attempts = 0
            return self.pairing_status()

    def unpair_devices(self) -> dict[str, Any]:
        with self._lock:
            self._paired_devices.clear()
            self._save_paired_devices()
            # Invalidate any currently open phone page before another pairing.
            if self._enabled:
                self._token = secrets.token_urlsafe(24)
            return {"enabled": self._enabled, "paired_devices": 0}

    def _handshake(self, operation: str, payload: dict[str, Any]) -> dict[str, Any]:
        if not self._enabled or not self._token:
            raise PermissionError("请先在美科博得外设中启用手机鼠标")
        device_secret = str(payload.get("device_secret") or "")
        if not 40 <= len(device_secret) <= 80:
            raise PermissionError("手机设备凭据无效，请重新配对")
        try:
            secret_bytes = device_secret.encode("ascii")
        except UnicodeEncodeError as error:
            raise PermissionError("手机设备凭据无效，请重新配对") from error
        digest = hashlib.sha256(secret_bytes).hexdigest()
        if operation == "handshake":
            if not any(hmac.compare_digest(digest, known)
                       for known in self._paired_devices):
                raise PermissionError("此浏览器尚未配对，请输入电脑端显示的配对码")
            return {"ok": True, "token": self._token}

        code = str(payload.get("code") or "")
        if (not self._pair_code or time.monotonic() >= self._pair_code_expires_at
                or self._pair_attempts >= 5):
            raise PermissionError("配对码已失效，请在电脑端刷新手机鼠标配对码")
        if not hmac.compare_digest(code, self._pair_code):
            self._pair_attempts += 1
            raise PermissionError("配对码不正确")
        if digest not in self._paired_devices:
            if len(self._paired_devices) >= 8:
                raise PermissionError("已达到 8 台手机的配对上限，请先重置配对")
            self._paired_devices.add(digest)
            self._save_paired_devices()
        return {"ok": True, "token": self._token,
                "paired_devices": len(self._paired_devices)}

    def handle_http(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            operation = str(payload.get("op") or "")
            if operation in {"pair", "handshake"}:
                return self._handshake(operation, payload)
            token = str(payload.get("token") or "")
            if not self._enabled or not self._token:
                raise PermissionError("Enable phone mouse control first.")
            if not hmac.compare_digest(token, self._token):
                raise PermissionError("手机控制链接已失效，请重新启用手机鼠标")
            if operation == "state":
                return {"ok": True, "enabled": True}
            if self._input is None:
                raise PermissionError("手机鼠标已停止")
            if operation == "move":
                dx = self._bounded_number(payload.get("dx"), 300)
                dy = self._bounded_number(payload.get("dy"), 300)
                self._input.move_mouse(dx, dy)
            elif operation == "click":
                button = str(payload.get("button") or "")
                if button not in {"left", "middle", "right"}:
                    raise ValueError("鼠标按键无效")
                count = int(payload.get("count", 1))
                if count not in {1, 2} or (count == 2 and button != "left"):
                    raise ValueError("只有左键支持双击")
                for _ in range(count):
                    self._input.mouse_button(button, True)
                    try:
                        self._input.mouse_button(button, False)
                    except Exception:
                        # Retry release after an injected error so a button cannot remain held.
                        self._input.mouse_button(button, False)
                        raise
            elif operation == "shortcut":
                name = str(payload.get("name") or "")
                combos = {
                    "copy": [(0x11, False), (0x43, False)],
                    "paste": [(0x11, False), (0x56, False)],
                    "select_all": [(0x11, False), (0x41, False)],
                    "undo": [(0x11, False), (0x5A, False)],
                    "show_desktop": [(0x5B, True), (0x44, False)],
                }
                keys = combos.get(name)
                if not keys:
                    raise ValueError("快捷键不可用")
                pressed: list[tuple[int, bool]] = []
                try:
                    for key, extended in keys:
                        self._input.key(key, True, extended=extended)
                        pressed.append((key, extended))
                    for key, extended in reversed(pressed):
                        self._input.key(key, False, extended=extended)
                    pressed.clear()
                finally:
                    for key, extended in reversed(pressed):
                        self._input.key(key, False, extended=extended)
            elif operation == "key":
                key = str(payload.get("key") or "")
                key_codes = {
                    "up": 0x26,
                    "down": 0x28,
                    "left": 0x25,
                    "right": 0x27,
                    "page_up": 0x21,
                    "page_down": 0x22,
                }
                virtual_key = key_codes.get(key)
                if virtual_key is None:
                    raise ValueError("手机键盘按键不可用")
                self._input.key(virtual_key, True, extended=True)
                try:
                    self._input.key(virtual_key, False, extended=True)
                except Exception:
                    self._input.key(virtual_key, False, extended=True)
                    raise
            elif operation == "text":
                text = str(payload.get("text") or "")
                if not text.strip():
                    raise ValueError("请输入要发送到电脑的文字")
                if len(text) > 1000 or "\x00" in text:
                    raise ValueError("一次最多发送 1000 个字符")
                self._input.send_text(text)
                if bool(payload.get("submit")):
                    self._input.key(0x0D, True)
                    self._input.key(0x0D, False)
            elif operation == "wheel":
                delta = self._bounded_number(payload.get("delta"), 1200)
                delta = int(round(delta / 120)) * 120
                if delta:
                    self._input.scroll(vertical=delta)
            elif operation == "batch":
                events = payload.get("events")
                if not isinstance(events, list) or len(events) > 4:
                    raise ValueError("手机鼠标事件批次无效")
                for event in events:
                    if not isinstance(event, dict):
                        raise ValueError("手机鼠标事件无效")
                    if event.get("op") == "move":
                        dx = self._bounded_number(event.get("dx"), 300)
                        dy = self._bounded_number(event.get("dy"), 300)
                        self._input.move_mouse(dx, dy)
                    elif event.get("op") == "wheel":
                        delta = self._bounded_number(event.get("delta"), 1200)
                        delta = int(round(delta / 120)) * 120
                        if delta:
                            self._input.scroll(vertical=delta)
                    else:
                        raise ValueError("手机鼠标批次仅支持移动和滚轮")
            else:
                raise ValueError("手机鼠标操作无效")
            return {"ok": True}

    @staticmethod
    def _bounded_number(value: Any, limit: int) -> int:
        try:
            number = float(value)
        except (TypeError, ValueError) as error:
            raise ValueError("鼠标输入值无效") from error
        if not math.isfinite(number):
            raise ValueError("鼠标输入值无效")
        return max(-limit, min(limit, int(round(number))))
