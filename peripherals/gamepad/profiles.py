"""Local profile storage for the gamepad companion."""
from __future__ import annotations

import copy
import json
import os
from pathlib import Path
from typing import Any


DEFAULT_PROFILE_NAME = "默认"


def default_profile() -> dict[str, Any]:
    return {
        "bindings": {
            "A": "mouse:left",
            "B": "mouse:right",
            "X": "mouse:middle",
            "Y": "key:esc",
            "LB": "wheel:up",
            "RB": "wheel:down",
            "LT": "mouse:right",
            "RT": "mouse:left",
            "BACK": "key:esc",
            "START": "key:enter",
            "LS": "none",
            "RS": "none",
            "LS_UP": "none",
            "LS_DOWN": "none",
            "LS_LEFT": "none",
            "LS_RIGHT": "none",
            "RS_UP": "none",
            "RS_DOWN": "none",
            "RS_LEFT": "none",
            "RS_RIGHT": "none",
            "DPAD_UP": "key:up",
            "DPAD_DOWN": "key:down",
            "DPAD_LEFT": "key:left",
            "DPAD_RIGHT": "key:right",
        },
        "left_mode": "mouse",
        "right_mode": "scroll",
        "sensitivity": 900.0,
        "scroll_sensitivity": 5.0,
        "deadzone": 0.16,
        "curve": 1.35,
        "invert_y": False,
        "trigger_threshold": 128,
        "keyboard_layout": "ansi104",
    }


class ProfileStore:
    def __init__(self) -> None:
        local_app_data = os.environ.get("LOCALAPPDATA")
        base = Path(local_app_data) if local_app_data else Path.home() / "AppData" / "Local"
        self.path = base / "MechAbode" / "Peripherals" / "profiles.json"

    def load(self) -> dict[str, Any]:
        default = {
            "version": 2,
            "current": DEFAULT_PROFILE_NAME,
            "auto_enable": False,
            "profiles": {DEFAULT_PROFILE_NAME: default_profile()},
        }
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return default
        profiles = raw.get("profiles") if isinstance(raw, dict) else None
        if not isinstance(profiles, dict) or not profiles:
            return default
        normalized: dict[str, Any] = {}
        for name, value in profiles.items():
            if not isinstance(name, str) or not isinstance(value, dict):
                continue
            merged = default_profile()
            merged.update(value)
            bindings = merged.get("bindings")
            if not isinstance(bindings, dict):
                merged["bindings"] = default_profile()["bindings"]
            normalized[name[:64] or DEFAULT_PROFILE_NAME] = merged
        if DEFAULT_PROFILE_NAME not in normalized:
            normalized[DEFAULT_PROFILE_NAME] = default_profile()
        current = raw.get("current") if isinstance(raw, dict) else DEFAULT_PROFILE_NAME
        if current not in normalized:
            current = DEFAULT_PROFILE_NAME
        try:
            version = int(raw.get("version", 1)) if isinstance(raw, dict) else 1
        except (TypeError, ValueError):
            version = 1
        return {
            "version": 2,
            "current": current,
            # Version 1 enabled desktop control automatically when a device
            # appeared. Require an explicit opt-in after upgrading.
            "auto_enable": bool(raw.get("auto_enable", False)) if version >= 2 else False,
            "profiles": normalized,
        }

    def save(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(
            json.dumps(data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temporary.replace(self.path)

    @staticmethod
    def clone_profile(profile: dict[str, Any]) -> dict[str, Any]:
        return copy.deepcopy(profile)
