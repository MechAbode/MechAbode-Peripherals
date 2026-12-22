"""Small XInput reader for Windows Xbox-compatible controllers."""
from __future__ import annotations

import ctypes
import os
from ctypes import wintypes


BUTTON_MASKS = {
    "DPAD_UP": 0x0001,
    "DPAD_DOWN": 0x0002,
    "DPAD_LEFT": 0x0004,
    "DPAD_RIGHT": 0x0008,
    "START": 0x0010,
    "BACK": 0x0020,
    "LS": 0x0040,
    "RS": 0x0080,
    "LB": 0x0100,
    "RB": 0x0200,
    "GUIDE": 0x0400,
    "A": 0x1000,
    "B": 0x2000,
    "X": 0x4000,
    "Y": 0x8000,
}

CONTROL_ORDER = [
    "A", "B", "X", "Y", "LB", "RB", "LT", "RT",
    "BACK", "START", "LS", "RS", "GUIDE",
    "DPAD_UP", "DPAD_DOWN", "DPAD_LEFT", "DPAD_RIGHT",
]

CONTROL_LABELS = {
    "A": "A",
    "B": "B",
    "X": "X",
    "Y": "Y",
    "LB": "左肩键 LB",
    "RB": "右肩键 RB",
    "LT": "左扳机 LT",
    "RT": "右扳机 RT",
    "BACK": "View / Back",
    "START": "Menu / Start",
    "LS": "左摇杆按下",
    "RS": "右摇杆按下",
    "GUIDE": "Xbox Home / Guide 键",
    "DPAD_UP": "十字键 上",
    "DPAD_DOWN": "十字键 下",
    "DPAD_LEFT": "十字键 左",
    "DPAD_RIGHT": "十字键 右",
}


class XINPUT_GAMEPAD(ctypes.Structure):
    _fields_ = [
        ("wButtons", wintypes.WORD),
        ("bLeftTrigger", wintypes.BYTE),
        ("bRightTrigger", wintypes.BYTE),
        ("sThumbLX", ctypes.c_short),
        ("sThumbLY", ctypes.c_short),
        ("sThumbRX", ctypes.c_short),
        ("sThumbRY", ctypes.c_short),
    ]


class XINPUT_STATE(ctypes.Structure):
    _fields_ = [
        ("dwPacketNumber", wintypes.DWORD),
        ("Gamepad", XINPUT_GAMEPAD),
    ]


class XINPUT_VIBRATION(ctypes.Structure):
    _fields_ = [
        ("wLeftMotorSpeed", wintypes.WORD),
        ("wRightMotorSpeed", wintypes.WORD),
    ]


class XInputReader:
    """Reads controller state through the Windows XInput API."""

    DLL_CANDIDATES = ("xinput1_4.dll", "xinput1_3.dll", "xinput9_1_0.dll")

    def __init__(self) -> None:
        if os.name != "nt":
            raise OSError("此伴随程序只支持 Windows。")
        self._dll = None
        self._get_state = None
        self._set_state = None
        failures: list[str] = []
        for dll_name in self.DLL_CANDIDATES:
            try:
                dll = ctypes.WinDLL(dll_name, use_last_error=True)
                get_state = dll.XInputGetState
                get_state.argtypes = (wintypes.DWORD, ctypes.POINTER(XINPUT_STATE))
                get_state.restype = wintypes.DWORD
                set_state = getattr(dll, "XInputSetState", None)
                if set_state is not None:
                    set_state.argtypes = (wintypes.DWORD, ctypes.POINTER(XINPUT_VIBRATION))
                    set_state.restype = wintypes.DWORD
                self._dll = dll
                self._get_state = get_state
                self._set_state = set_state
                break
            except (OSError, AttributeError) as exc:
                failures.append(f"{dll_name}: {exc}")
        if self._get_state is None:
            raise OSError("找不到 Windows XInput 运行库。 " + "; ".join(failures))

    def get_state(self, user_index: int) -> XINPUT_GAMEPAD | None:
        state = XINPUT_STATE()
        result = int(self._get_state(int(user_index), ctypes.byref(state)))
        if result != 0:
            return None
        return state.Gamepad

    @property
    def vibration_available(self) -> bool:
        return self._set_state is not None

    def set_vibration(self, user_index: int, left_motor: int, right_motor: int) -> None:
        """Set the XInput low/high-frequency motor amplitudes (0..65535)."""
        if self._set_state is None:
            raise OSError("当前 XInput 运行库没有振动接口。")
        vibration = XINPUT_VIBRATION(
            max(0, min(65535, int(left_motor))),
            max(0, min(65535, int(right_motor))),
        )
        result = int(self._set_state(int(user_index), ctypes.byref(vibration)))
        if result != 0:
            raise OSError(result, f"XInputSetState 失败（错误码 {result}）")
