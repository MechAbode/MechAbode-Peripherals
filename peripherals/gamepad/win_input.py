"""Windows SendInput output and a global F8 toggle hotkey."""
from __future__ import annotations

import ctypes
import os
from ctypes import wintypes


if os.name != "nt":
    raise OSError("Windows input injection is only available on Windows.")

ULONG_PTR = ctypes.c_ulonglong if ctypes.sizeof(ctypes.c_void_p) == 8 else ctypes.c_ulong

INPUT_MOUSE = 0
INPUT_KEYBOARD = 1
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
MOUSEEVENTF_MIDDLEDOWN = 0x0020
MOUSEEVENTF_MIDDLEUP = 0x0040
MOUSEEVENTF_WHEEL = 0x0800
MOUSEEVENTF_HWHEEL = 0x1000
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_EXTENDEDKEY = 0x0001
KEYEVENTF_UNICODE = 0x0004
WM_HOTKEY = 0x0312
PM_REMOVE = 0x0001
F8_VK = 0x77
HOTKEY_ID = 0x4D42
WM_NCHITTEST = 0x0084
WM_GETTITLEBARINFOEX = 0x033F
HTMINBUTTON = 8
GA_ROOT = 2
GWL_STYLE = -16
WS_MAXIMIZEBOX = 0x00010000
WS_MINIMIZEBOX = 0x00020000
SM_CXSIZE = 30
SM_CYSIZE = 31
SM_CXFRAME = 32
SM_CYFRAME = 33
SM_CXPADDEDBORDER = 92
STATE_SYSTEM_UNAVAILABLE = 0x00000001
STATE_SYSTEM_INVISIBLE = 0x00008000
STATE_SYSTEM_OFFSCREEN = 0x00010000


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class RECT(ctypes.Structure):
    _fields_ = [
        ("left", wintypes.LONG), ("top", wintypes.LONG),
        ("right", wintypes.LONG), ("bottom", wintypes.LONG),
    ]


class TITLEBARINFOEX(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.DWORD),
        ("rcTitleBar", RECT),
        ("rgstate", wintypes.DWORD * 6),
        ("rgrect", RECT * 6),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ULONG_PTR),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class _INPUT_UNION(ctypes.Union):
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


class INPUT(ctypes.Structure):
    _anonymous_ = ("data",)
    _fields_ = [
        ("type", wintypes.DWORD),
        ("data", _INPUT_UNION),
    ]


class WinInput:
    """Sends native keyboard/mouse events and polls F8 without extra packages."""

    def __init__(self) -> None:
        self._user32 = ctypes.WinDLL("user32", use_last_error=True)
        self._user32.SendInput.argtypes = (
            wintypes.UINT,
            ctypes.POINTER(INPUT),
            ctypes.c_int,
        )
        self._user32.SendInput.restype = wintypes.UINT
        self._user32.GetCursorPos.argtypes = (ctypes.POINTER(POINT),)
        self._user32.GetCursorPos.restype = wintypes.BOOL
        self._user32.WindowFromPoint.argtypes = (POINT,)
        self._user32.WindowFromPoint.restype = wintypes.HWND
        self._user32.GetAncestor.argtypes = (wintypes.HWND, wintypes.UINT)
        self._user32.GetAncestor.restype = wintypes.HWND
        self._user32.SendMessageW.argtypes = (
            wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t
        )
        self._user32.SendMessageW.restype = ctypes.c_ssize_t
        self._user32.ShowWindow.argtypes = (wintypes.HWND, ctypes.c_int)
        self._user32.ShowWindow.restype = wintypes.BOOL
        self._user32.GetWindowRect.argtypes = (wintypes.HWND, ctypes.POINTER(RECT))
        self._user32.GetWindowRect.restype = wintypes.BOOL
        self._user32.GetSystemMetrics.argtypes = (ctypes.c_int,)
        self._user32.GetSystemMetrics.restype = ctypes.c_int
        self._user32.GetWindowLongW.argtypes = (wintypes.HWND, ctypes.c_int)
        self._user32.GetWindowLongW.restype = ctypes.c_long
        self.last_minimize_check = "尚未检查"
        self._get_dpi_for_window = getattr(self._user32, "GetDpiForWindow", None)
        self._get_metrics_for_dpi = getattr(self._user32, "GetSystemMetricsForDpi", None)
        if self._get_dpi_for_window is not None:
            self._get_dpi_for_window.argtypes = (wintypes.HWND,)
            self._get_dpi_for_window.restype = wintypes.UINT
        if self._get_metrics_for_dpi is not None:
            self._get_metrics_for_dpi.argtypes = (ctypes.c_int, wintypes.UINT)
            self._get_metrics_for_dpi.restype = ctypes.c_int
        self._user32.RegisterHotKey.argtypes = (
            wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT
        )
        self._user32.RegisterHotKey.restype = wintypes.BOOL
        self._user32.UnregisterHotKey.argtypes = (wintypes.HWND, ctypes.c_int)
        self._user32.UnregisterHotKey.restype = wintypes.BOOL
        self._user32.PeekMessageW.argtypes = (
            ctypes.POINTER(wintypes.MSG),
            wintypes.HWND,
            wintypes.UINT,
            wintypes.UINT,
            wintypes.UINT,
        )
        self._user32.PeekMessageW.restype = wintypes.BOOL
        self._hotkey_registered = False

    def _send(self, event: INPUT) -> None:
        sent = int(self._user32.SendInput(1, ctypes.byref(event), ctypes.sizeof(INPUT)))
        if sent != 1:
            raise ctypes.WinError(ctypes.get_last_error())

    def move_mouse(self, dx: int, dy: int) -> None:
        if not dx and not dy:
            return
        event = INPUT()
        event.type = INPUT_MOUSE
        event.mi = MOUSEINPUT(int(dx), int(dy), 0, MOUSEEVENTF_MOVE, 0, 0)
        self._send(event)

    def mouse_button(self, button: str, pressed: bool) -> None:
        flags = {
            ("left", True): MOUSEEVENTF_LEFTDOWN,
            ("left", False): MOUSEEVENTF_LEFTUP,
            ("right", True): MOUSEEVENTF_RIGHTDOWN,
            ("right", False): MOUSEEVENTF_RIGHTUP,
            ("middle", True): MOUSEEVENTF_MIDDLEDOWN,
            ("middle", False): MOUSEEVENTF_MIDDLEUP,
        }
        flag = flags[(button, bool(pressed))]
        event = INPUT()
        event.type = INPUT_MOUSE
        event.mi = MOUSEINPUT(0, 0, 0, flag, 0, 0)
        self._send(event)

    def pointer_over_minimize_button(self, hwnd: int) -> bool:
        """Check whether the cursor is on this window's native minimize button."""
        point = POINT()
        if not self._user32.GetCursorPos(ctypes.byref(point)):
            self.last_minimize_check = "无法读取鼠标位置"
            return False
        target = self._user32.WindowFromPoint(point)
        if not target:
            self.last_minimize_check = "鼠标下没有窗口"
            return False
        root = self._user32.GetAncestor(target, GA_ROOT)
        if int(root or 0) != int(hwnd):
            self.last_minimize_check = "鼠标不在本程序窗口"
            return False

        info = TITLEBARINFOEX()
        info.cbSize = ctypes.sizeof(TITLEBARINFOEX)
        self._user32.SendMessageW(
            wintypes.HWND(hwnd),
            WM_GETTITLEBARINFOEX,
            0,
            ctypes.c_ssize_t(ctypes.addressof(info)).value,
        )
        minimize_rect = info.rgrect[2]
        minimize_state = int(info.rgstate[2])
        minimize_available = not minimize_state & (
            STATE_SYSTEM_UNAVAILABLE | STATE_SYSTEM_INVISIBLE | STATE_SYSTEM_OFFSCREEN
        )
        if (
            minimize_available
            and minimize_rect.right > minimize_rect.left
            and minimize_rect.bottom > minimize_rect.top
            and minimize_rect.left <= point.x < minimize_rect.right
            and minimize_rect.top <= point.y < minimize_rect.bottom
        ):
            self.last_minimize_check = "命中 Windows 标题栏最小化按钮"
            return True

        # Qt's native frame can omit TITLEBARINFOEX rectangles. Fall back to
        # the caption-button geometry from the window styles and DPI metrics.
        style = int(self._user32.GetWindowLongW(wintypes.HWND(hwnd), GWL_STYLE))
        if not style & WS_MINIMIZEBOX:
            self.last_minimize_check = "窗口样式没有最小化按钮"
            return False

        dpi = int(self._get_dpi_for_window(wintypes.HWND(hwnd))) if self._get_dpi_for_window else 96

        def metric(index: int) -> int:
            if self._get_metrics_for_dpi:
                return int(self._get_metrics_for_dpi(index, dpi))
            return int(self._user32.GetSystemMetrics(index))

        window_rect = RECT()
        if self._user32.GetWindowRect(wintypes.HWND(hwnd), ctypes.byref(window_rect)):
            button_width = metric(SM_CXSIZE)
            button_height = metric(SM_CYSIZE)
            frame_x = metric(SM_CXFRAME) + metric(SM_CXPADDEDBORDER)
            frame_y = metric(SM_CYFRAME) + metric(SM_CXPADDEDBORDER)
            buttons_to_right = 1 + bool(style & WS_MAXIMIZEBOX) + 1  # maximize and close
            right_edge = window_rect.right - frame_x
            left = right_edge - buttons_to_right * button_width
            right = left + button_width
            top = window_rect.top + frame_y
            bottom = top + button_height
            if left <= point.x < right and top <= point.y < bottom:
                self.last_minimize_check = "命中 DPI 标题栏几何回退区域"
                return True

        # Last fallback for window managers that report the standard hit code.
        packed = ((int(point.y) & 0xFFFF) << 16) | (int(point.x) & 0xFFFF)
        hit = int(self._user32.SendMessageW(
            wintypes.HWND(hwnd), WM_NCHITTEST, 0, ctypes.c_ssize_t(packed).value
        ))
        if hit != HTMINBUTTON:
            self.last_minimize_check = "未命中最小化按钮"
            return False
        self.last_minimize_check = "命中 WM_NCHITTEST 最小化按钮"
        return True

    def scroll(self, horizontal: int = 0, vertical: int = 0) -> None:
        if vertical:
            data = int(vertical) & 0xFFFFFFFF
            event = INPUT()
            event.type = INPUT_MOUSE
            event.mi = MOUSEINPUT(0, 0, data, MOUSEEVENTF_WHEEL, 0, 0)
            self._send(event)
        if horizontal:
            data = int(horizontal) & 0xFFFFFFFF
            event = INPUT()
            event.type = INPUT_MOUSE
            event.mi = MOUSEINPUT(0, 0, data, MOUSEEVENTF_HWHEEL, 0, 0)
            self._send(event)

    def key(self, virtual_key: int, pressed: bool, *, extended: bool = False) -> None:
        flags = 0 if pressed else KEYEVENTF_KEYUP
        if extended or virtual_key in (*range(0x21, 0x29), 0x2D, 0x2E, 0x5B, 0x5C):
            flags |= KEYEVENTF_EXTENDEDKEY
        event = INPUT()
        event.type = INPUT_KEYBOARD
        event.ki = KEYBDINPUT(int(virtual_key), 0, flags, 0, 0)
        self._send(event)

    def send_text(self, text: str) -> None:
        """Inject Unicode text into the current foreground application's input."""
        encoded = str(text).encode("utf-16-le")
        code_units = [encoded[index] | (encoded[index + 1] << 8)
                      for index in range(0, len(encoded), 2)]
        if not code_units:
            return
        events = (INPUT * (len(code_units) * 2))()
        for index, code_unit in enumerate(code_units):
            down = events[index * 2]
            down.type = INPUT_KEYBOARD
            down.ki = KEYBDINPUT(0, code_unit, KEYEVENTF_UNICODE, 0, 0)
            up = events[index * 2 + 1]
            up.type = INPUT_KEYBOARD
            up.ki = KEYBDINPUT(0, code_unit, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, 0)
        sent = int(self._user32.SendInput(len(events), events, ctypes.sizeof(INPUT)))
        if sent != len(events):
            raise ctypes.WinError(ctypes.get_last_error())

    def register_f8(self) -> bool:
        self._hotkey_registered = bool(
            self._user32.RegisterHotKey(None, HOTKEY_ID, 0, F8_VK)
        )
        return self._hotkey_registered

    def pop_f8(self) -> bool:
        if not self._hotkey_registered:
            return False
        message = wintypes.MSG()
        found = False
        while self._user32.PeekMessageW(
            ctypes.byref(message), None, WM_HOTKEY, WM_HOTKEY, PM_REMOVE
        ):
            if int(message.message) == WM_HOTKEY and int(message.wParam) == HOTKEY_ID:
                found = True
        return found

    def close(self) -> None:
        if self._hotkey_registered:
            self._user32.UnregisterHotKey(None, HOTKEY_ID)
            self._hotkey_registered = False
