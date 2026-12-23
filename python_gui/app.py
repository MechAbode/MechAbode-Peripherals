"""Tkinter edition of MechAbode Peripherals.

The GUI deliberately reuses the existing Python services so the controller
mapping and phone protocol stay compatible with the Electron edition.
"""
from __future__ import annotations

import sys
import threading
import webbrowser
from pathlib import Path
from tkinter import BOTH, END, LEFT, RIGHT, X, Y, StringVar, Tk, Toplevel, messagebox, ttk
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
if getattr(sys, "frozen", False):
    ROOT = Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from peripherals.backend import dispatch  # noqa: E402
from peripherals.gamepad.gamepad_service import ACTION_CHOICES, MAPPING_ORDER  # noqa: E402


TEXT = {
    "title": ("美科博得外设", "MechAbode Peripherals"),
    "subtitle": ("轻量 Python 桌面版", "Lightweight Python desktop edition"),
    "language": ("English", "中文"),
    "phone_tab": ("手机鼠标", "Phone Mouse"),
    "gamepad_tab": ("Xbox 手柄", "Xbox Controller"),
    "phone_intro": ("让手机浏览器作为电脑触控板。电脑与手机需连接同一局域网。", "Use a phone browser as a PC touchpad. Both devices should be on the same LAN."),
    "phone_state": ("手机鼠标未启动", "Phone mouse is stopped"),
    "url": ("连接地址", "Connection URL"),
    "pair": ("配对码", "Pairing code"),
    "enable_phone": ("启动手机鼠标", "Start Phone Mouse"),
    "disable_phone": ("停止服务", "Stop Service"),
    "open_browser": ("打开手机页面", "Open Phone Page"),
    "copy_url": ("复制地址", "Copy URL"),
    "refresh_pair": ("刷新配对码", "Refresh Code"),
    "unpair": ("取消所有配对", "Unpair All"),
    "usb": ("USB 打开手机页面", "Open Phone Page over USB"),
    "gamepad_intro": ("按需启动手柄扫描。映射设置会保存到本机用户配置。", "Start controller scanning when needed. Mappings are saved in the local user profile."),
    "gamepad_state": ("手柄扫描尚未启动", "Controller scanning is stopped"),
    "scan": ("开始扫描手柄", "Start Scanning"),
    "stop_scan": ("停止扫描", "Stop Scanning"),
    "control_on": ("启用桌面控制", "Enable Desktop Control"),
    "control_off": ("关闭桌面控制", "Disable Desktop Control"),
    "profile": ("配置", "Profile"),
    "save": ("保存配置", "Save Profile"),
    "save_as": ("另存为", "Save As"),
    "delete": ("删除配置", "Delete Profile"),
    "import": ("导入", "Import"),
    "export": ("导出", "Export"),
    "mapping": ("按键映射", "Button Mappings"),
    "control": ("手柄按键", "Controller Button"),
    "action": ("电脑动作", "Desktop Action"),
    "apply": ("应用映射", "Apply Mapping"),
    "ready": ("就绪", "Ready"),
    "enabled": ("运行中", "Running"),
    "stopped": ("已停止", "Stopped"),
    "connected": ("已连接", "Connected"),
    "not_connected": ("未检测到手柄", "No controller detected"),
    "no_url": ("请先启动手机鼠标服务。", "Start the phone mouse service first."),
    "copy_ok": ("连接地址已复制。", "Connection URL copied."),
    "saved": ("配置已保存。", "Profile saved."),
    "mapping_saved": ("按键映射已更新。", "Button mapping updated."),
    "action_none": ("不执行", "No action"),
    "action_left": ("鼠标左键", "Left click"),
    "action_right": ("鼠标右键", "Right click"),
    "action_middle": ("鼠标中键", "Middle click"),
    "action_wheel_up": ("滚轮向上", "Wheel up"),
    "action_wheel_down": ("滚轮向下", "Wheel down"),
    "action_wheel_left": ("滚轮向左", "Wheel left"),
    "action_wheel_right": ("滚轮向右", "Wheel right"),
    "action_speed": ("切换移动速度", "Cycle pointer speed"),
}

ACTION_LABELS = {
    "none": "action_none",
    "mouse:left": "action_left",
    "mouse:right": "action_right",
    "mouse:middle": "action_middle",
    "wheel:up": "action_wheel_up",
    "wheel:down": "action_wheel_down",
    "wheel:left": "action_wheel_left",
    "wheel:right": "action_wheel_right",
    "speed:cycle": "action_speed",
}


def phone_qr_payload(url: str, pair_code: str) -> str:
    """Add the short-lived pairing code so a QR scan can pair immediately."""
    if not url or not pair_code:
        return url
    return url + ("&" if "?" in url else "?") + urlencode({"pair": pair_code})


class PeripheralsApp:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.language = 0
        self.phone_url = ""
        self.pair_code = ""
        self._qr_payload = ""
        self._busy = False
        self._closing = False
        self.root.geometry("760x590")
        self.root.minsize(650, 500)
        self.root.title(self.t("title"))
        try:
            self.root.iconbitmap(str(ROOT / "assets" / "peripherals.ico"))
        except Exception:
            pass

        self.header = ttk.Frame(root, padding=(18, 14, 18, 10))
        self.header.pack(fill=X)
        self.title_label = ttk.Label(self.header, text=self.t("title"), font=("Segoe UI", 18, "bold"))
        self.title_label.pack(side=LEFT)
        self.subtitle_label = ttk.Label(self.header, text=self.t("subtitle"), padding=(12, 7, 0, 0))
        self.subtitle_label.pack(side=LEFT)
        self.lang_button = ttk.Button(self.header, text=self.t("language"), command=self.toggle_language)
        self.lang_button.pack(side=RIGHT)

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=BOTH, expand=True, padx=14, pady=(0, 8))
        self.phone_frame = ttk.Frame(self.notebook, padding=16)
        self.gamepad_frame = ttk.Frame(self.notebook, padding=16)
        self.notebook.add(self.phone_frame, text=self.t("phone_tab"))
        self.notebook.add(self.gamepad_frame, text=self.t("gamepad_tab"))
        self._build_phone_tab()
        self._build_gamepad_tab()
        self.footer = ttk.Label(root, text="Apache-2.0  ·  MechAbode", anchor="w", padding=(18, 0, 18, 12))
        self.footer.pack(fill=X)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.refresh()

    def t(self, key: str) -> str:
        return TEXT[key][self.language]

    def _build_phone_tab(self) -> None:
        self.phone_intro_label = ttk.Label(self.phone_frame, text=self.t("phone_intro"), wraplength=680)
        self.phone_intro_label.pack(anchor="w", pady=(0, 12))
        self.phone_status_var = StringVar(value=self.t("phone_state"))
        self.phone_status_label = ttk.Label(self.phone_frame, textvariable=self.phone_status_var, font=("Segoe UI", 11, "bold"))
        self.phone_status_label.pack(anchor="w", pady=(0, 12))

        details = ttk.LabelFrame(self.phone_frame, text=self.t("url"), padding=12)
        details.pack(fill=X)
        self.url_var = StringVar(value="—")
        self.url_entry = ttk.Entry(details, textvariable=self.url_var, state="readonly")
        self.url_entry.pack(fill=X, pady=(0, 9))
        self.pair_var = StringVar(value="—")
        self.pair_line = ttk.Label(details, textvariable=self.pair_var)
        self.pair_line.pack(anchor="w")

        body = ttk.Frame(self.phone_frame)
        body.pack(fill=BOTH, expand=True, pady=(14, 0))
        self.qr = ttk.LabelFrame(body, text="QR / 二维码", padding=8)
        self.qr.pack(side=LEFT, anchor="n")
        self.qr_canvas = __import__("tkinter").Canvas(self.qr, width=190, height=190, background="white", highlightthickness=0)
        self.qr_canvas.pack()
        actions = ttk.Frame(body, padding=(14, 0, 0, 0))
        actions.pack(side=LEFT, fill=X, expand=True)
        self.phone_buttons = {}
        for key in ("enable_phone", "disable_phone", "open_browser", "copy_url", "refresh_pair", "unpair", "usb"):
            button = ttk.Button(actions, text=self.t(key), command=lambda action=key: self.phone_action(action))
            button.pack(fill=X, pady=3)
            self.phone_buttons[key] = button

    def _build_gamepad_tab(self) -> None:
        self.gamepad_intro_label = ttk.Label(self.gamepad_frame, text=self.t("gamepad_intro"), wraplength=680)
        self.gamepad_intro_label.pack(anchor="w", pady=(0, 12))
        self.gamepad_status_var = StringVar(value=self.t("gamepad_state"))
        self.gamepad_status_label = ttk.Label(self.gamepad_frame, textvariable=self.gamepad_status_var, font=("Segoe UI", 11, "bold"))
        self.gamepad_status_label.pack(anchor="w", pady=(0, 10))
        top = ttk.Frame(self.gamepad_frame)
        top.pack(fill=X)
        self.gamepad_buttons = {}
        for key in ("scan", "stop_scan", "control_on", "control_off"):
            button = ttk.Button(top, text=self.t(key), command=lambda action=key: self.gamepad_action(action))
            button.pack(side=LEFT, padx=(0, 6), pady=2)
            self.gamepad_buttons[key] = button

        profile_row = ttk.Frame(self.gamepad_frame)
        profile_row.pack(fill=X, pady=(12, 8))
        self.profile_label = ttk.Label(profile_row, text=self.t("profile"))
        self.profile_label.pack(side=LEFT)
        self.profile_var = StringVar()
        self.profile_combo = ttk.Combobox(profile_row, textvariable=self.profile_var, state="readonly", width=24)
        self.profile_combo.pack(side=LEFT, padx=7)
        self.profile_combo.bind("<<ComboboxSelected>>", self.select_profile)
        self.profile_buttons = {}
        for key in ("save", "save_as", "delete", "import", "export"):
            button = ttk.Button(profile_row, text=self.t(key), command=lambda action=key: self.profile_action(action))
            button.pack(side=LEFT, padx=2)
            self.profile_buttons[key] = button

        mapping_box = ttk.LabelFrame(self.gamepad_frame, text=self.t("mapping"), padding=10)
        mapping_box.pack(fill=BOTH, expand=True, pady=(2, 0))
        self.mapping_tree = ttk.Treeview(mapping_box, columns=("button", "action"), show="headings", height=9, selectmode="browse")
        self.mapping_tree.heading("button", text=self.t("control"))
        self.mapping_tree.heading("action", text=self.t("action"))
        self.mapping_tree.column("button", width=210, anchor="w")
        self.mapping_tree.column("action", width=300, anchor="w")
        self.mapping_tree.pack(side=LEFT, fill=BOTH, expand=True)
        scroll = ttk.Scrollbar(mapping_box, orient="vertical", command=self.mapping_tree.yview)
        scroll.pack(side=RIGHT, fill=Y)
        self.mapping_tree.configure(yscrollcommand=scroll.set)
        editor = ttk.Frame(self.gamepad_frame)
        editor.pack(fill=X, pady=(8, 0))
        self.mapping_control_var = StringVar()
        self.mapping_action_var = StringVar()
        self.mapping_control_combo = ttk.Combobox(editor, textvariable=self.mapping_control_var, state="readonly", width=16)
        self.mapping_control_combo.pack(side=LEFT, padx=(0, 6))
        self.mapping_action_combo = ttk.Combobox(editor, textvariable=self.mapping_action_var, state="readonly", width=25)
        self.mapping_action_combo.pack(side=LEFT, padx=(0, 6))
        self.mapping_apply_button = ttk.Button(editor, text=self.t("apply"), command=self.apply_mapping)
        self.mapping_apply_button.pack(side=LEFT)
        self.mapping_control_combo.bind("<<ComboboxSelected>>", self.choose_mapping_control)
        self.mapping_tree.bind("<<TreeviewSelect>>", self.mapping_selected)

    def _message(self, title: str, message: str, error: bool = False) -> None:
        if error:
            messagebox.showerror(title, message, parent=self.root)
        else:
            messagebox.showinfo(title, message, parent=self.root)

    def _run(self, command: str, payload: dict | None = None, callback=None) -> None:
        if self._busy:
            return
        self._busy = True

        def worker() -> None:
            try:
                result = dispatch(command, payload or {})
                error = None
            except Exception as exc:  # noqa: BLE001
                result, error = None, str(exc) or exc.__class__.__name__
            if not self._closing:
                try:
                    self.root.after(0, lambda: self._finish_call(result, error, callback))
                except RuntimeError:
                    pass

        threading.Thread(target=worker, name="PeripheralsGuiAction", daemon=True).start()

    def _finish_call(self, result, error, callback) -> None:
        self._busy = False
        if error:
            self._message(self.t("title"), self._display_error(error), True)
        elif callback:
            callback(result)
        self.refresh()

    def phone_action(self, action: str) -> None:
        commands = {
            "enable_phone": ("mobile_mouse.enable", {}),
            "disable_phone": ("mobile_mouse.disable", {}),
            "refresh_pair": ("mobile_mouse.refresh_pairing", {}),
            "unpair": ("mobile_mouse.unpair", {}),
            "usb": ("mobile_mouse.open_usb", {}),
        }
        if action == "copy_url":
            if not self.phone_url:
                self._message(self.t("title"), self.t("no_url"), True)
                return
            self.root.clipboard_clear()
            self.root.clipboard_append(self.phone_url)
            self._message(self.t("title"), self.t("copy_ok"))
        elif action == "open_browser":
            if self.phone_url:
                webbrowser.open(self.phone_url)
            else:
                self._message(self.t("title"), self.t("no_url"), True)
        elif action in commands:
            command, payload = commands[action]
            self._run(command, payload)

    def gamepad_action(self, action: str) -> None:
        commands = {
            "scan": ("gamepad.activate", {}),
            "stop_scan": ("gamepad.stop", {}),
            "control_on": ("gamepad.enabled", {"enabled": True, "auto_enable": False}),
            "control_off": ("gamepad.enabled", {"enabled": False, "auto_enable": False}),
        }
        if action in commands:
            command, payload = commands[action]
            self._run(command, payload)

    def profile_action(self, action: str) -> None:
        name = self.profile_var.get()
        if action == "save":
            self._run("gamepad.profile.save", {}, lambda _result: self._message(self.t("title"), self.t("saved")))
        elif action == "save_as":
            name = self._ask_text(self.t("save_as"), self.t("profile"))
            if name:
                self._run("gamepad.profile.save_as", {"name": name, "overwrite": False})
        elif action == "delete":
            if name and messagebox.askyesno(self.t("delete"), name, parent=self.root):
                self._run("gamepad.profile.delete", {})
        elif action == "import":
            from tkinter import filedialog
            path = filedialog.askopenfilename(parent=self.root, filetypes=[("JSON", "*.json"), ("All files", "*.*")])
            if path:
                self._run("gamepad.profile.import", {"path": path})
        elif action == "export":
            from tkinter import filedialog
            path = filedialog.asksaveasfilename(parent=self.root, defaultextension=".json", filetypes=[("JSON", "*.json")])
            if path:
                self._run("gamepad.profile.export", {"path": path})

    def _ask_text(self, title: str, prompt: str) -> str:
        dialog = Toplevel(self.root)
        dialog.title(title)
        dialog.transient(self.root)
        dialog.grab_set()
        ttk.Label(dialog, text=prompt, padding=(12, 12, 12, 4)).pack(anchor="w")
        value = StringVar()
        entry = ttk.Entry(dialog, textvariable=value, width=32)
        entry.pack(padx=12, pady=4)
        entry.focus_set()
        answer = {"value": ""}

        def accept() -> None:
            answer["value"] = value.get().strip()
            dialog.destroy()

        buttons = ttk.Frame(dialog, padding=12)
        buttons.pack(fill=X)
        ttk.Button(buttons, text="OK", command=accept).pack(side=RIGHT)
        entry.bind("<Return>", lambda _event: accept())
        self.root.wait_window(dialog)
        return answer["value"]

    def select_profile(self, _event=None) -> None:
        if self.profile_var.get():
            self._run("gamepad.profile.select", {"name": self.profile_var.get()})

    def choose_mapping_control(self, _event=None) -> None:
        self._sync_mapping_action()

    def mapping_selected(self, _event=None) -> None:
        selected = self.mapping_tree.selection()
        if not selected:
            return
        control = selected[0]
        self.mapping_control_var.set(control)
        self._sync_mapping_action()

    def _sync_mapping_action(self) -> None:
        profile = getattr(self, "last_gamepad_state", {}).get("profile", {})
        action = profile.get("bindings", {}).get(self.mapping_control_var.get(), "none")
        self.mapping_action_var.set(self._action_label(action))

    def apply_mapping(self) -> None:
        control = self.mapping_control_var.get()
        action_label = self.mapping_action_var.get()
        action = next((key for key in ACTION_CHOICES if self._action_label(key) == action_label), None)
        if control and action is not None:
            self._run("gamepad.binding", {"control": control, "action": action}, lambda _result: self._message(self.t("title"), self.t("mapping_saved")))

    def _action_label(self, action: str) -> str:
        key = ACTION_LABELS.get(action, "action_none")
        return self.t(key)

    def _display_error(self, error: str) -> str:
        if self.language == 0 and any(ord(char) > 127 for char in error):
            translations = {
                "请先点击“开始扫描手柄”。": "Start controller scanning first.",
                "找不到指定配置": "The selected profile could not be found.",
                "请输入配置名称": "Enter a profile name.",
                "默认配置不能删除": "The default profile cannot be deleted.",
                "未知手柄按键": "The controller button is not recognized.",
                "无效的桌面动作": "The selected desktop action is invalid.",
                "请先在美科博得外设中启用手机鼠标": "Enable Phone Mouse in MechAbode Peripherals first.",
            }
            return translations.get(error, "The action could not be completed. Check the device state and try again.")
        return error

    def _update_qr(self, payload: str) -> None:
        if payload == self._qr_payload:
            return
        self._qr_payload = payload
        self.qr_canvas.delete("all")
        if not payload:
            self.qr_canvas.create_text(95, 95, text="QR", fill="#667085", font=("Segoe UI", 20, "bold"))
            return
        try:
            import qrcode
            qr = qrcode.QRCode(version=None, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=1, border=2)
            qr.add_data(payload)
            qr.make(fit=True)
            matrix = qr.get_matrix()
            unit = min(190 / len(matrix), 6)
            offset = (190 - unit * len(matrix)) / 2
            for y, row in enumerate(matrix):
                for x, cell in enumerate(row):
                    if cell:
                        left, top = offset + x * unit, offset + y * unit
                        self.qr_canvas.create_rectangle(left, top, left + unit, top + unit, fill="#111827", outline="")
        except ImportError:
            self.qr_canvas.create_text(95, 95, text="QR dependency\nmissing", justify="center", fill="#667085")

    def refresh(self) -> None:
        if not self.root.winfo_exists():
            return
        try:
            phone = dispatch("mobile_mouse.state", {})
            gamepad = dispatch("gamepad.state", {})
            self.last_gamepad_state = gamepad
            enabled = bool(phone.get("enabled"))
            self.phone_url = str(phone.get("wifi_url") or "")
            self.pair_code = str(phone.get("pair_code") or "")
            self.url_var.set(self.phone_url or "—")
            self.pair_var.set("%s: %s" % (self.t("pair"), self.pair_code or "—"))
            self.phone_status_var.set("● " + (self.t("enabled") if enabled else self.t("phone_state")))
            qr_payload = phone_qr_payload(self.phone_url, self.pair_code)
            self._update_qr(qr_payload)
            connected = bool(gamepad.get("connected"))
            scanning = bool(gamepad.get("scanning"))
            status = self.t("connected") if connected else (self.t("not_connected") if scanning else self.t("gamepad_state"))
            if gamepad.get("error"):
                status += " · " + str(gamepad.get("error"))
            elif gamepad.get("enabled"):
                status += " · " + self.t("enabled")
            self.gamepad_status_var.set("● " + status)
            profiles = gamepad.get("profile_names", [])
            self.profile_combo["values"] = profiles
            if gamepad.get("profile_name") and self.profile_var.get() != gamepad.get("profile_name"):
                self.profile_var.set(gamepad.get("profile_name"))
            self.mapping_control_combo["values"] = MAPPING_ORDER
            if not self.mapping_control_var.get() and MAPPING_ORDER:
                self.mapping_control_var.set(MAPPING_ORDER[0])
            for item in self.mapping_tree.get_children():
                self.mapping_tree.delete(item)
            bindings = gamepad.get("profile", {}).get("bindings", {})
            display_names = gamepad.get("display_names", {})
            for control in MAPPING_ORDER:
                label = display_names.get(control, control)
                self.mapping_tree.insert("", END, iid=control, values=(label, self._action_label(bindings.get(control, "none"))))
            if self.mapping_control_var.get() in self.mapping_tree.get_children():
                self.mapping_tree.selection_set(self.mapping_control_var.get())
            self.mapping_action_combo["values"] = [self._action_label(action) for action in ACTION_CHOICES]
            self._sync_mapping_action()
        except Exception as exc:  # noqa: BLE001
            self.phone_status_var.set(self._display_error(str(exc)))
        self.root.after(1300, self.refresh)

    def toggle_language(self) -> None:
        self.language = 1 - self.language
        self.root.title(self.t("title"))
        self.title_label.configure(text=self.t("title"))
        self.subtitle_label.configure(text=self.t("subtitle"))
        self.lang_button.configure(text=self.t("language"))
        self.notebook.tab(self.phone_frame, text=self.t("phone_tab"))
        self.notebook.tab(self.gamepad_frame, text=self.t("gamepad_tab"))
        self.phone_intro_label.configure(text=self.t("phone_intro"))
        self.gamepad_intro_label.configure(text=self.t("gamepad_intro"))
        self.qr.configure(text="QR / 二维码")
        for key, button in self.phone_buttons.items():
            button.configure(text=self.t(key))
        for key, button in self.gamepad_buttons.items():
            button.configure(text=self.t(key))
        self.profile_label.configure(text=self.t("profile"))
        for key, button in self.profile_buttons.items():
            button.configure(text=self.t(key))
        self.mapping_apply_button.configure(text=self.t("apply"))
        self.mapping_tree.heading("button", text=self.t("control"))
        self.mapping_tree.heading("action", text=self.t("action"))
        self.refresh()

    def close(self) -> None:
        self._closing = True
        try:
            dispatch("app.close", {})
        except Exception:
            pass
        self.root.destroy()


def main() -> None:
    root = Tk()
    try:
        ttk.Style(root).theme_use("vista")
    except Exception:
        pass
    PeripheralsApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
