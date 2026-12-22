"""Headless XInput mapper service for MechAbode Peripherals."""
from __future__ import annotations

import copy
import json
import math
import os
import threading
import time
from pathlib import Path
from typing import Any, Callable

from .profiles import DEFAULT_PROFILE_NAME, ProfileStore, default_profile
from .xinput_reader import BUTTON_MASKS, XInputReader

try:
    from .win_input import WinInput
except (ImportError, OSError):  # pragma: no cover - Windows only
    WinInput = None  # type: ignore[assignment,misc]


KEYS = {
    "esc": 0x1B, "enter": 0x0D, "space": 0x20, "tab": 0x09,
    "backspace": 0x08, "delete": 0x2E, "insert": 0x2D,
    "capslock": 0x14, "printscreen": 0x2C, "pause": 0x13,
    "home": 0x24, "end": 0x23, "pageup": 0x21, "pagedown": 0x22,
    "up": 0x26, "down": 0x28, "left": 0x25, "right": 0x27,
    "shift": 0x10, "ctrl": 0x11, "alt": 0x12, "win": 0x5B,
    **{f"f{i}": 0x70 + i - 1 for i in range(1, 13)},
    **{chr(code + 32): code for code in range(0x41, 0x5B)},
    **{str(i): 0x30 + i for i in range(10)},
    "grave": 0xC0, "minus": 0xBD, "equals": 0xBB,
    "left_bracket": 0xDB, "right_bracket": 0xDD, "backslash": 0xDC,
    "semicolon": 0xBA, "apostrophe": 0xDE, "comma": 0xBC,
    "period": 0xBE, "slash": 0xBF, "scrolllock": 0x91,
    "numlock": 0x90, "numpad_divide": 0x6F, "numpad_multiply": 0x6A,
    "numpad_subtract": 0x6D, "numpad_add": 0x6B, "numpad_decimal": 0x6E,
    "numpad_enter": 0x0D, "left_shift": 0xA0, "right_shift": 0xA1,
    "left_ctrl": 0xA2, "right_ctrl": 0xA3, "left_alt": 0xA4,
    "right_alt": 0xA5, "left_win": 0x5B, "right_win": 0x5C, "apps": 0x5D,
    **{f"numpad{i}": 0x60 + i for i in range(10)},
}
KEY_EXTENDED = {"right_ctrl", "right_alt", "right_win", "apps", "numlock",
                "numpad_divide", "numpad_enter"}
ACTION_CHOICES = (
    "none", "mouse:left", "mouse:right", "mouse:middle",
    "wheel:up", "wheel:down", "wheel:left", "wheel:right", "speed:cycle",
)
MAPPING_ORDER = [
    "LT", "LB", "RT", "RB", "LS", "RS", "LS_UP", "LS_DOWN", "LS_LEFT",
    "LS_RIGHT", "RS_UP", "RS_DOWN", "RS_LEFT", "RS_RIGHT", "DPAD_UP",
    "DPAD_DOWN", "DPAD_LEFT", "DPAD_RIGHT", "BACK", "START",
    "A", "B", "X", "Y",
]
DISPLAY_NAMES = {
    "LT": "左扳机 LT", "RT": "右扳机 RT", "LB": "左肩键 LB", "RB": "右肩键 RB",
    "LS": "左摇杆按下", "RS": "右摇杆按下", "LS_UP": "左摇杆 ↑",
    "LS_DOWN": "左摇杆 ↓", "LS_LEFT": "左摇杆 ←", "LS_RIGHT": "左摇杆 →",
    "RS_UP": "右摇杆 ↑", "RS_DOWN": "右摇杆 ↓", "RS_LEFT": "右摇杆 ←",
    "RS_RIGHT": "右摇杆 →", "DPAD_UP": "十字键 ↑", "DPAD_DOWN": "十字键 ↓",
    "DPAD_LEFT": "十字键 ←", "DPAD_RIGHT": "十字键 →", "BACK": "View / Back",
    "START": "Menu / Start",
    "A": "A", "B": "B", "X": "X", "Y": "Y", "GUIDE": "Xbox Home",
}
PROFILE_EXPORT_FORMAT = "mechabode.peripherals.xinput-profile"
LEGACY_PROFILE_EXPORT_FORMAT = "mechboard.xbox-gamepad-profile"


class GamepadService:
    """Polls XInput in a worker thread and exposes state/actions to the app backend."""

    def __init__(self, emit: Callable[[str, Any], None] | None = None) -> None:
        self.emit = emit or (lambda _event, _data: None)
        self.store = ProfileStore()
        self.data = self.store.load()
        self.data["version"] = 2
        self.profile_name = self.data["current"]
        for profile in self.data["profiles"].values():
            bindings = profile.setdefault("bindings", {})
            for retired in ("O", "T", "GUIDE", "OT_O", "OT_T"):
                bindings.pop(retired, None)
            for control in MAPPING_ORDER:
                bindings.setdefault(control, "none")
            profile.pop("ot_buttons", None)
            if profile.get("keyboard_layout") not in {"ansi104", "ansi87"}:
                profile["keyboard_layout"] = "ansi104"

        # Do not load native input APIs or enumerate devices during app startup.
        # Hardware access begins only after an explicit user activation.
        self.reader = None
        self.reader_error = ""
        self.output = None
        self.lock = threading.RLock()
        self.stop_event = threading.Event()
        self.thread: threading.Thread | None = None
        self.started = False
        self.subscribers = False
        self.hotkey_available = False
        self.slot = 0
        self.enabled = False
        self.auto_enable = bool(self.data.get("auto_enable", False))
        self.current_state = None
        self.last_tick = time.perf_counter()
        self.last_emit = 0.0
        self.last_output = "尚无输出动作"
        self.error_message = self.reader_error
        self.previous_controls: set[str] = set()
        self.visual_controls: set[str] = set()
        self.held_outputs: dict[str, tuple[str, Any]] = {}
        self.key_holds: dict[tuple[int, bool], int] = {}
        self.mouse_holds: dict[str, int] = {}
        self.mouse_remainder_x = 0.0
        self.mouse_remainder_y = 0.0
        self.scroll_remainder_x = 0.0
        self.scroll_remainder_y = 0.0
        self.drift_started: float | None = None
        self.drift_samples: dict[str, list[float]] = {"left": [], "right": []}
        self.drift_status = "将手柄平放后运行 3 秒检测。"
        self.vibration_slot: int | None = None
        self.vibration_continuous = False
        self.vibration_until = 0.0
        self.vibration_status = "准备就绪"

    @property
    def profile(self) -> dict[str, Any]:
        return self.data["profiles"][self.profile_name]

    def start(self) -> None:
        """Start input monitoring. Call only after an explicit user action."""
        with self.lock:
            if not self.started:
                self._initialize_hardware_locked()
                self.started = True
            if not self.thread or not self.thread.is_alive():
                self.stop_event.clear()
                self.thread = threading.Thread(target=self._run, name="MechAbodePeripheralsGamepad", daemon=True)
                self.thread.start()

    def activate(self) -> dict[str, Any]:
        self.start()
        return self.snapshot()

    def _initialize_hardware_locked(self) -> None:
        if os.name != "nt":
            self.reader_error = "手柄桌面操控仅支持 Windows"
        else:
            try:
                self.reader = XInputReader()
            except Exception as exc:  # noqa: BLE001
                self.reader_error = str(exc)
            try:
                self.output = WinInput() if WinInput else None
            except Exception:  # noqa: BLE001
                self.output = None
        self.error_message = self.reader_error

    def close(self) -> None:
        self.stop_monitoring()
        with self.lock:
            self.data["auto_enable"] = self.auto_enable
            try:
                self.store.save(self.data)
            except OSError:
                pass

    def stop_monitoring(self) -> dict[str, Any]:
        self.stop_event.set()
        with self.lock:
            self.enabled = False
            self.auto_enable = False
            self.subscribers = False
            self.started = False
            self.current_state = None
            self.visual_controls.clear()
            self._release_all()
            self._stop_vibration()
            self.data["auto_enable"] = False
            thread = self.thread
            self.thread = None
            output, self.output = self.output, None
            self.reader = None
            self.hotkey_available = False
        if thread and thread.is_alive() and thread is not threading.current_thread():
            thread.join(timeout=2)
        if output:
            output.close()
        return self.snapshot()

    def _run(self) -> None:
        self.last_tick = time.perf_counter()
        if self.output:
            try:
                self.hotkey_available = bool(self.output.register_f8())
            except OSError:
                self.hotkey_available = False
        try:
            while not self.stop_event.is_set():
                started = time.perf_counter()
                with self.lock:
                    poll_inputs = (self.subscribers or self.enabled
                                   or self.drift_started is not None
                                   or self.vibration_continuous
                                   or self.vibration_until > started)
                try:
                    if poll_inputs:
                        self._tick(started)
                    else:
                        # Keep the optional F8 hotkey responsive after the
                        # service has been explicitly started without polling
                        # XInput while the lab is idle.
                        toggle_hotkey = bool(self.output and self.hotkey_available and self.output.pop_f8())
                        if toggle_hotkey:
                            self._tick(started, toggle_hotkey=True)
                        else:
                            self.stop_event.wait(0.25)
                            continue
                except (OSError, ValueError, TypeError) as exc:
                    with self.lock:
                        self.error_message = f"手柄输入错误，已暂停：{exc}"
                        self.enabled = False
                        self.auto_enable = False
                        self.data["auto_enable"] = False
                        self._release_all()
                        self._stop_vibration()
                elapsed = time.perf_counter() - started
                # Keep controller handling responsive at 60 Hz while active,
                # but avoid waking the CPU 125 times per second at idle.
                active = (self.enabled or self.subscribers
                          or self.drift_started is not None
                          or self.vibration_continuous
                          or self.vibration_until > time.perf_counter())
                interval = 1.0 / 60.0 if active else 0.25
                self.stop_event.wait(max(0.001, interval - elapsed))
        finally:
            if self.output and self.hotkey_available:
                self.output.close()
                self.hotkey_available = False

    def _tick(self, now: float, toggle_hotkey: bool | None = None) -> None:
        dt = min(0.1, max(0.001, now - self.last_tick))
        self.last_tick = now
        state = self.reader.get_state(self.slot) if self.reader else None
        if toggle_hotkey is None:
            toggle_hotkey = bool(self.output and self.output.pop_f8())
        with self.lock:
            self.current_state = state
            if toggle_hotkey:
                if self.enabled:
                    self.enabled = False
                    self.auto_enable = False
                    self.data["auto_enable"] = False
                    self._release_all()
                    self._stop_vibration()
                elif state is not None:
                    self.enabled = True
                    self.error_message = ""
                    self.previous_controls = self._mapped_controls(state)
            if self.vibration_until and now >= self.vibration_until:
                self._stop_vibration()
            connected = state is not None
            if self.auto_enable and not self.enabled and connected:
                self.enabled = True
                self.previous_controls = self._mapped_controls(state)
            if self.enabled and not connected:
                self.enabled = False
                self.previous_controls.clear()
                self._release_all()
                self._stop_vibration()

            current = self._mapped_controls(state)
            self.visual_controls = self._visual_controls(state)
            if self.enabled and state is not None:
                self._process_sticks(state, dt)
            if self.enabled:
                for control in current - self.previous_controls:
                    self._action_down(control)
                for control in self.previous_controls - current:
                    self._action_up(control)
            else:
                self._release_all()
            self.previous_controls = current if self.enabled else set()
            if self.drift_started is not None and state is not None:
                self._sample_drift(state, now)
            if self.subscribers and now - self.last_emit >= 0.08:
                self.last_emit = now
                snapshot = self._snapshot_locked()
            else:
                snapshot = None
        if snapshot is not None:
            self.emit("gamepad-state", snapshot)

    def _active_controls(self, state: Any, threshold: int) -> set[str]:
        active = {name for name, mask in BUTTON_MASKS.items() if state.wButtons & mask}
        if state.bLeftTrigger >= threshold:
            active.add("LT")
        if state.bRightTrigger >= threshold:
            active.add("RT")
        return active

    def _stick_directions(self, state: Any, side: str) -> set[str]:
        if side == "left":
            x_value, y_value, prefix = state.sThumbLX, state.sThumbLY, "LS"
        else:
            x_value, y_value, prefix = state.sThumbRX, state.sThumbRY, "RS"
        threshold = max(0.08, float(self.profile.get("deadzone", 0.16)))
        x = max(-1.0, min(1.0, x_value / 32767.0))
        y = max(-1.0, min(1.0, y_value / 32767.0))
        directions: set[str] = set()
        if x <= -threshold:
            directions.add(f"{prefix}_LEFT")
        elif x >= threshold:
            directions.add(f"{prefix}_RIGHT")
        if y >= threshold:
            directions.add(f"{prefix}_UP")
        elif y <= -threshold:
            directions.add(f"{prefix}_DOWN")
        return directions

    def _mapped_controls(self, state: Any | None) -> set[str]:
        controls: set[str] = set()
        if state is not None:
            controls.update(self._active_controls(state, int(self.profile.get("trigger_threshold", 128))))
            if self.profile.get("left_mode") == "keys":
                controls.update(self._stick_directions(state, "left"))
            if self.profile.get("right_mode") == "keys":
                controls.update(self._stick_directions(state, "right"))
        return controls.intersection(MAPPING_ORDER)

    def _visual_controls(self, state: Any | None) -> set[str]:
        controls: set[str] = set()
        if state is not None:
            controls.update(self._active_controls(state, 1))
            controls.update(self._stick_directions(state, "left"))
            controls.update(self._stick_directions(state, "right"))
        return controls

    def _process_sticks(self, state: Any, dt: float) -> None:
        axes = {"left": (state.sThumbLX / 32767.0, state.sThumbLY / 32767.0),
                "right": (state.sThumbRX / 32767.0, state.sThumbRY / 32767.0)}
        deadzone = min(0.95, max(0.0, float(self.profile.get("deadzone", 0.16))))
        curve = min(4.0, max(0.1, float(self.profile.get("curve", 1.35))))
        for side, (x, y) in axes.items():
            mode = self.profile.get(f"{side}_mode", "off")
            magnitude = min(1.0, math.hypot(x, y))
            if magnitude <= deadzone or mode == "off":
                continue
            scaled = ((magnitude - deadzone) / (1.0 - deadzone)) ** curve
            x, y = (x / magnitude) * scaled, (y / magnitude) * scaled
            if mode == "mouse" and self.output:
                if not self.profile.get("invert_y", False):
                    y = -y
                self.mouse_remainder_x += x * float(self.profile.get("sensitivity", 900)) * dt
                self.mouse_remainder_y += y * float(self.profile.get("sensitivity", 900)) * dt
                dx, dy = math.trunc(self.mouse_remainder_x), math.trunc(self.mouse_remainder_y)
                self.mouse_remainder_x -= dx
                self.mouse_remainder_y -= dy
                self.output.move_mouse(dx, dy)
            elif mode == "scroll" and self.output:
                scale = float(self.profile.get("scroll_sensitivity", 5.0)) * 120.0 * dt
                self.scroll_remainder_x += x * scale
                self.scroll_remainder_y += y * scale
                horizontal, vertical = math.trunc(self.scroll_remainder_x), math.trunc(self.scroll_remainder_y)
                self.scroll_remainder_x -= horizontal
                self.scroll_remainder_y -= vertical
                self.output.scroll(horizontal=horizontal, vertical=vertical)

    def _action_down(self, control: str) -> None:
        action = str(self.profile.get("bindings", {}).get(control, "none"))
        if action == "speed:cycle":
            speeds = (300, 600, 900, 1200, 1800)
            current = int(self.profile.get("sensitivity", 900))
            higher = [speed for speed in speeds if speed > current]
            self.profile["sensitivity"] = higher[0] if higher else speeds[0]
            self.last_output = f"{DISPLAY_NAMES.get(control, control)} → 鼠标速度 {self.profile['sensitivity']} px/s"
        elif action.startswith("mouse:") and self.output:
            button = action.split(":", 1)[1]
            if button in ("left", "right", "middle"):
                self.last_output = f"{DISPLAY_NAMES.get(control, control)} → 鼠标 {button} 键"
                self._hold_mouse(button)
                self.held_outputs[control] = ("mouse", button)
        elif action.startswith("key:") and self.output:
            name = action[4:].lower()
            if name in KEYS:
                key = (KEYS[name], name in KEY_EXTENDED)
                self.last_output = f"{DISPLAY_NAMES.get(control, control)} → 键盘 {name.upper()}"
                self._hold_key(*key)
                self.held_outputs[control] = ("keys", [key])
        elif action.startswith("combo:") and self.output:
            names = [name for name in action[6:].lower().split("+") if name in KEYS]
            held = [(KEYS[name], name in KEY_EXTENDED) for name in names]
            if held:
                self.last_output = f"{DISPLAY_NAMES.get(control, control)} → 组合键 {action[6:].upper()}"
                for key in held:
                    self._hold_key(*key)
                self.held_outputs[control] = ("keys", held)
        elif action.startswith("wheel:") and self.output:
            direction = action[6:]
            self.last_output = f"{DISPLAY_NAMES.get(control, control)} → 滚轮 {direction}"
            self._send_wheel(direction, 120)

    def _action_up(self, control: str) -> None:
        held = self.held_outputs.pop(control, None)
        if not held:
            return
        kind, value = held
        if kind == "mouse":
            self._release_mouse(str(value))
        else:
            for key in reversed(value):
                self._release_key(*key)

    def _hold_key(self, code: int, extended: bool = False) -> None:
        key = (code, bool(extended))
        count = self.key_holds.get(key, 0)
        if count == 0 and self.output:
            self.output.key(code, True, extended=extended)
        self.key_holds[key] = count + 1

    def _release_key(self, code: int, extended: bool = False) -> None:
        key = (code, bool(extended))
        count = self.key_holds.get(key, 0)
        if count <= 1:
            if count and self.output:
                self.output.key(code, False, extended=extended)
            self.key_holds.pop(key, None)
        else:
            self.key_holds[key] = count - 1

    def _hold_mouse(self, button: str) -> None:
        count = self.mouse_holds.get(button, 0)
        if count == 0 and self.output:
            self.output.mouse_button(button, True)
        self.mouse_holds[button] = count + 1

    def _release_mouse(self, button: str) -> None:
        count = self.mouse_holds.get(button, 0)
        if count <= 1:
            if count and self.output:
                self.output.mouse_button(button, False)
            self.mouse_holds.pop(button, None)
        else:
            self.mouse_holds[button] = count - 1

    def _release_all(self) -> None:
        for control in list(self.held_outputs):
            try:
                self._action_up(control)
            except OSError:
                pass

    def _send_wheel(self, direction: str, amount: int) -> None:
        if not self.output:
            return
        if direction == "up":
            self.output.scroll(vertical=amount)
        elif direction == "down":
            self.output.scroll(vertical=-amount)
        elif direction == "left":
            self.output.scroll(horizontal=-amount)
        elif direction == "right":
            self.output.scroll(horizontal=amount)

    def _sample_drift(self, state: Any, now: float) -> None:
        self.drift_samples["left"].append(math.hypot(state.sThumbLX / 32767.0, state.sThumbLY / 32767.0))
        self.drift_samples["right"].append(math.hypot(state.sThumbRX / 32767.0, state.sThumbRY / 32767.0))
        elapsed = now - float(self.drift_started or now)
        if elapsed < 3.0:
            self.drift_status = f"检测中 · {max(0, math.ceil(3.0 - elapsed))} 秒后完成，请勿触碰…"
            return
        rows = []
        for side, title in (("left", "左"), ("right", "右")):
            samples = self.drift_samples[side]
            average = sum(samples) / len(samples) * 100 if samples else 0.0
            peak = max(samples) * 100 if samples else 0.0
            rows.append(f"{title} 平均 {average:.2f}% / 峰值 {peak:.2f}%")
        self.drift_started = None
        self.drift_status = "检测完成 · " + "；".join(rows)

    def snapshot(self) -> dict[str, Any]:
        with self.lock:
            return self._snapshot_locked()

    def _snapshot_locked(self) -> dict[str, Any]:
        state = self.current_state
        slot_state = None
        if state is not None:
            x1, y1 = state.sThumbLX / 32767.0, state.sThumbLY / 32767.0
            x2, y2 = state.sThumbRX / 32767.0, state.sThumbRY / 32767.0
            slot_state = {
                "buttons": sorted(self.visual_controls),
                "axes": {"left": {"x": x1, "y": y1, "magnitude": min(1.0, math.hypot(x1, y1))},
                         "right": {"x": x2, "y": y2, "magnitude": min(1.0, math.hypot(x2, y2))}},
                "triggers": {"left": int(state.bLeftTrigger), "right": int(state.bRightTrigger)},
                "raw": {"left": [int(state.sThumbLX), int(state.sThumbLY)],
                        "right": [int(state.sThumbRX), int(state.sThumbRY)]},
            }
        return {
            "scanning": self.started,
            "available": self.reader is not None,
            "error": self.error_message or self.reader_error,
            "connected": state is not None,
            "slot": self.slot,
            "enabled": self.enabled,
            "auto_enable": self.auto_enable,
            "hotkey_available": self.hotkey_available,
            "profile_name": self.profile_name,
            "profile_names": list(self.data["profiles"].keys()),
            "profile": copy.deepcopy(self.profile),
            "input": slot_state,
            "drift_status": self.drift_status,
            "vibration_available": bool(self.reader and self.reader.vibration_available),
            "vibration_status": self.vibration_status,
            "last_output": self.last_output,
            "display_names": DISPLAY_NAMES,
        }

    def set_subscribed(self, value: bool) -> dict[str, Any]:
        with self.lock:
            self.subscribers = bool(value)
            return self._snapshot_locked()

    def select_slot(self, slot: int) -> dict[str, Any]:
        slot = max(0, min(3, int(slot)))
        with self.lock:
            self._release_all()
            self._stop_vibration()
            self.slot = slot
            self.previous_controls.clear()
            self.current_state = self.reader.get_state(slot) if self.reader else None
            if self.enabled and self.current_state is None:
                self.enabled = False
                self.auto_enable = False
            return self._snapshot_locked()

    def set_enabled(self, enabled: bool, auto_enable: bool | None = None) -> dict[str, Any]:
        with self.lock:
            if enabled and not self.started:
                raise RuntimeError("请先点击“开始扫描手柄”。")
            if auto_enable is not None:
                self.auto_enable = bool(auto_enable)
                self.data["auto_enable"] = self.auto_enable
                self.store.save(self.data)
            if enabled and self.current_state is None:
                raise RuntimeError("尚未连接 XInput 手柄；连接后即可启用操控。")
            self.enabled = bool(enabled)
            if not self.enabled:
                self.auto_enable = False
                self.data["auto_enable"] = False
                self.store.save(self.data)
                self._release_all()
                self.previous_controls.clear()
            else:
                self.error_message = ""
                self.previous_controls = self._mapped_controls(self.current_state)
            return self._snapshot_locked()

    def set_auto_enable(self, enabled: bool) -> dict[str, Any]:
        with self.lock:
            self.auto_enable = bool(enabled)
            self.data["auto_enable"] = self.auto_enable
            self.store.save(self.data)
            if not self.auto_enable and not self.enabled:
                self.error_message = ""
            return self._snapshot_locked()

    def select_profile(self, name: str) -> dict[str, Any]:
        with self.lock:
            if name not in self.data["profiles"]:
                raise ValueError("找不到指定配置")
            self._release_all()
            self._stop_vibration()
            self.profile_name = name
            self.data["current"] = name
            self.previous_controls = self._mapped_controls(self.current_state) if self.enabled else set()
            self.store.save(self.data)
            return self._snapshot_locked()

    def save_profile(self) -> dict[str, Any]:
        with self.lock:
            self.data["current"] = self.profile_name
            self.store.save(self.data)
            return self._snapshot_locked()

    def save_as_profile(self, name: str, overwrite: bool = False) -> dict[str, Any]:
        name = str(name or "").strip()[:64]
        if not name:
            raise ValueError("请输入配置名称")
        with self.lock:
            if name in self.data["profiles"] and not overwrite:
                raise ValueError("此配置名称已存在")
            self.data["profiles"][name] = copy.deepcopy(self.profile)
            self.profile_name = name
            self.data["current"] = name
            self.store.save(self.data)
            return self._snapshot_locked()

    def delete_profile(self) -> dict[str, Any]:
        with self.lock:
            if self.profile_name == DEFAULT_PROFILE_NAME:
                raise ValueError("默认配置不能删除")
            self.data["profiles"].pop(self.profile_name, None)
            self.profile_name = DEFAULT_PROFILE_NAME
            self.data["current"] = self.profile_name
            self._release_all()
            self.store.save(self.data)
            return self._snapshot_locked()

    @staticmethod
    def _valid_action(action: str) -> bool:
        if action in ACTION_CHOICES:
            return True
        if action.startswith("key:"):
            return action[4:] in KEYS
        if action.startswith("combo:"):
            parts = action[6:].lower().split("+")
            return 1 < len(parts) <= 4 and len(set(parts)) == len(parts) and all(p in KEYS for p in parts)
        return False

    def set_binding(self, control: str, action: str) -> dict[str, Any]:
        if control not in MAPPING_ORDER:
            raise ValueError("未知手柄按键")
        action = str(action or "none").strip().lower()
        if not self._valid_action(action):
            raise ValueError("无效的桌面动作")
        with self.lock:
            self._release_all()
            self.profile.setdefault("bindings", {})[control] = action
            self.previous_controls = self._mapped_controls(self.current_state) if self.enabled else set()
            return self._snapshot_locked()

    def update_settings(self, values: dict[str, Any]) -> dict[str, Any]:
        choices = {"left_mode": {"mouse", "scroll", "keys", "off"},
                   "right_mode": {"mouse", "scroll", "keys", "off"}}
        numeric = {"sensitivity": (100, 2400, int), "scroll_sensitivity": (1, 20, float),
                   "deadzone": (0.02, 0.45, float), "curve": (0.6, 2.5, float),
                   "trigger_threshold": (32, 240, int)}
        with self.lock:
            for key, value in (values or {}).items():
                if key in choices:
                    if value not in choices[key]:
                        raise ValueError(f"{key} 参数无效")
                    self.profile[key] = value
                elif key in numeric:
                    low, high, converter = numeric[key]
                    number = float(value)
                    if not math.isfinite(number) or not low <= number <= high:
                        raise ValueError(f"{key} 超出范围")
                    self.profile[key] = converter(number)
                elif key == "invert_y":
                    self.profile[key] = bool(value)
                elif key == "keyboard_layout" and value in {"ansi104", "ansi87"}:
                    self.profile[key] = value
            self._release_all()
            self.previous_controls = self._mapped_controls(self.current_state) if self.enabled else set()
            return self._snapshot_locked()

    def start_drift_test(self) -> dict[str, Any]:
        with self.lock:
            if not self.started:
                raise RuntimeError("请先点击“开始扫描手柄”。")
            if self.current_state is None:
                raise RuntimeError("请先连接手柄。")
            self.drift_started = time.perf_counter()
            self.drift_samples = {"left": [], "right": []}
            self.drift_status = "检测中（3 秒）· 请勿触碰摇杆…"
            return self._snapshot_locked()

    def _send_vibration(self, left: int, right: int, slot: int) -> None:
        if not self.reader:
            raise OSError("XInput 未就绪")
        self.reader.set_vibration(slot, round(max(0, min(100, left)) * 65535 / 100),
                                  round(max(0, min(100, right)) * 65535 / 100))
        self.vibration_slot = slot

    def rumble(self, mode: str, left: int = 60, right: int = 60) -> dict[str, Any]:
        with self.lock:
            if not self.started:
                raise RuntimeError("请先点击“开始扫描手柄”。")
            self._stop_vibration()
            if not self.reader or not self.reader.vibration_available:
                raise RuntimeError("当前 XInput 运行库不支持振动")
            if self.current_state is None:
                raise RuntimeError("当前控制器未连接")
            try:
                if mode == "stop":
                    pass
                elif mode == "pulse-left":
                    self._send_vibration(80, 0, self.slot)
                    self.vibration_until = time.perf_counter() + 0.65
                    self.vibration_status = "左马达脉冲中"
                elif mode == "pulse-right":
                    self._send_vibration(0, 80, self.slot)
                    self.vibration_until = time.perf_counter() + 0.65
                    self.vibration_status = "右马达脉冲中"
                elif mode == "pulse-both":
                    self._send_vibration(70, 70, self.slot)
                    self.vibration_until = time.perf_counter() + 0.65
                    self.vibration_status = "双马达脉冲中"
                elif mode == "continuous":
                    self._send_vibration(left, right, self.slot)
                    self.vibration_continuous = True
                    self.vibration_status = f"持续振动 · 左 {left}% / 右 {right}%"
                else:
                    raise ValueError("未知振动模式")
            except OSError as exc:
                self._stop_vibration()
                raise RuntimeError(f"振动失败：{exc}") from exc
            return self._snapshot_locked()

    def _stop_vibration(self) -> None:
        self.vibration_until = 0.0
        self.vibration_continuous = False
        slot, self.vibration_slot = self.vibration_slot, None
        if slot is not None and self.reader and self.reader.vibration_available:
            try:
                self.reader.set_vibration(slot, 0, 0)
            except OSError:
                pass
        self.vibration_status = "振动已停止"

    def import_profile(self, path: str) -> dict[str, Any]:
        source = Path(path)
        try:
            raw = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"无法读取配置：{exc}") from exc
        if isinstance(raw, dict) and raw.get("format") in {PROFILE_EXPORT_FORMAT, LEGACY_PROFILE_EXPORT_FORMAT}:
            if raw.get("version") != 1:
                raise ValueError("不支持此配置文件版本")
            entries = [(raw.get("name") or source.stem, raw.get("profile"))]
        elif isinstance(raw, dict) and isinstance(raw.get("profiles"), dict):
            entries = list(raw["profiles"].items())
        elif isinstance(raw, dict) and "bindings" in raw:
            entries = [(raw.get("name") or source.stem, raw)]
        else:
            raise ValueError("文件中没有可导入的手柄配置")
        prepared = [(str(name or source.stem)[:64], self._normalize_profile(profile))
                    for name, profile in entries if isinstance(name, str)]
        if not prepared:
            raise ValueError("配置文件中没有有效配置")
        with self.lock:
            existing = set(self.data["profiles"])
            names = []
            for base, profile in prepared:
                name = base or "导入配置"
                if name in existing:
                    suffix, index = "（导入）", 2
                    candidate = name[:64 - len(suffix)] + suffix
                    while candidate in existing:
                        suffix = f"（导入 {index}）"
                        candidate = name[:64 - len(suffix)] + suffix
                        index += 1
                    name = candidate
                existing.add(name)
                self.data["profiles"][name] = profile
                names.append(name)
            self.profile_name = names[-1]
            self.data["current"] = self.profile_name
            self.store.save(self.data)
            return self._snapshot_locked()

    @staticmethod
    def _normalize_profile(raw: Any) -> dict[str, Any]:
        if not isinstance(raw, dict) or not isinstance(raw.get("bindings"), dict):
            raise ValueError("配置缺少按键映射表")
        defaults = default_profile()
        profile = default_profile()
        for control in MAPPING_ORDER:
            action = raw["bindings"].get(control, defaults["bindings"].get(control, "none"))
            if not isinstance(action, str) or not GamepadService._valid_action(action):
                raise ValueError(f"{control} 按键动作无效")
            profile["bindings"][control] = action
        for key in ("left_mode", "right_mode"):
            value = raw.get(key, defaults[key])
            if value not in {"mouse", "scroll", "keys", "off"}:
                raise ValueError(f"{key} 参数无效")
            profile[key] = value
        ranges = {"sensitivity": (100, 2400, int), "scroll_sensitivity": (1, 20, float),
                  "deadzone": (0.02, 0.45, float), "curve": (0.6, 2.5, float),
                  "trigger_threshold": (32, 240, int)}
        for key, (low, high, converter) in ranges.items():
            value = raw.get(key, defaults[key])
            number = float(value)
            if not math.isfinite(number) or not low <= number <= high:
                raise ValueError(f"{key} 配置值无效")
            profile[key] = converter(number)
        profile["invert_y"] = bool(raw.get("invert_y", False))
        layout = raw.get("keyboard_layout", "ansi104")
        profile["keyboard_layout"] = layout if layout in {"ansi104", "ansi87"} else "ansi104"
        return profile

    def export_profile(self, path: str) -> dict[str, Any]:
        with self.lock:
            payload = {"format": PROFILE_EXPORT_FORMAT, "version": 1,
                       "name": self.profile_name, "profile": copy.deepcopy(self.profile)}
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_name(target.name + ".tmp")
        temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(target)
        return {"path": str(target)}

    def _snapshot_axes(self) -> dict[str, Any] | None:
        return self._snapshot_locked().get("input")

