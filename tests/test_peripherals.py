import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen

from peripherals.gamepad import gamepad_service
from peripherals.gamepad.mobile_mouse import MobileMouseController
from peripherals.network import _is_lan_ipv4
from peripherals.server.phone_server import PhoneMouseServer


class FakeInput:
    def __init__(self):
        self.actions = []

    def move_mouse(self, dx, dy): self.actions.append(("move", dx, dy))
    def mouse_button(self, button, down): self.actions.append(("mouse", button, down))
    def key(self, key, down, extended=False): self.actions.append(("key", key, down, extended))
    def send_text(self, text): self.actions.append(("text", text))
    def scroll(self, vertical=0): self.actions.append(("scroll", vertical))
    def close(self): self.actions.append(("close",))


class MobileMouseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {"LOCALAPPDATA": self.temp.name})
        self.env.start()
        self.controller = MobileMouseController()
        self.fake = FakeInput()
        self.win_input = patch("peripherals.gamepad.win_input.WinInput", return_value=self.fake)
        self.win_input.start()
        self.controller.enable()
        self.code = self.controller.pairing_status()["pair_code"]
        self.secret = "A" * 44
        paired = self.controller.handle_http({"op": "pair", "code": self.code,
                                              "device_secret": self.secret})
        self.token = paired["token"]

    def tearDown(self):
        self.controller.disable()
        self.win_input.stop()
        self.env.stop()
        self.temp.cleanup()

    def test_pairing_and_handshake(self):
        self.assertTrue(self.controller.handle_http({"op": "handshake",
                                                      "device_secret": self.secret})["ok"])
        self.assertEqual(self.controller.pairing_status()["paired_devices"], 1)

    def test_input_allowlist_and_bounds(self):
        result = self.controller.handle_http({"op": "move", "token": self.token,
                                              "dx": 9999, "dy": -9999})
        self.assertTrue(result["ok"])
        self.assertEqual(self.fake.actions[0], ("move", 300, -300))
        self.controller.handle_http({"op": "click", "token": self.token,
                                     "button": "left", "count": 2})
        self.assertEqual(sum(1 for action in self.fake.actions if action[:2] == ("mouse", "left")), 4)
        with self.assertRaises(PermissionError):
            self.controller.handle_http({"op": "move", "token": "wrong", "dx": 1, "dy": 1})
        with self.assertRaises(ValueError):
            self.controller.handle_http({"op": "click", "token": self.token,
                                         "button": "unknown", "count": 1})

    def test_text_shortcut_and_unpair(self):
        self.controller.handle_http({"op": "text", "token": self.token, "text": "hello"})
        self.controller.handle_http({"op": "shortcut", "token": self.token, "name": "copy"})
        self.assertIn(("text", "hello"), self.fake.actions)
        self.controller.unpair_devices()
        with self.assertRaises(PermissionError):
            self.controller.handle_http({"op": "handshake", "device_secret": self.secret})


class PhoneServerTests(unittest.TestCase):
    def test_health_and_mobile_page(self):
        temp = tempfile.TemporaryDirectory()
        try:
            controller = MobileMouseController()
            web_root = Path(__file__).resolve().parents[1] / "renderer"
            server = PhoneMouseServer(controller, web_root)
            state = server.start()
            try:
                with urlopen(f"http://127.0.0.1:{state['port']}/health", timeout=3) as response:
                    self.assertEqual(json.loads(response.read())["ok"], True)
                with urlopen(f"http://127.0.0.1:{state['port']}/mouse", timeout=3) as response:
                    self.assertIn(b"MechAbode Peripherals", response.read())
            finally:
                server.stop()
                controller.disable()
        finally:
            temp.cleanup()


class FakeReader:
    vibration_available = False
    def get_state(self, _slot): return None


class FakeOutput:
    def register_f8(self): return False
    def pop_f8(self): return False
    def close(self): pass


class GamepadLifecycleTests(unittest.TestCase):
    def test_monitoring_can_stop_cleanly(self):
        temp = tempfile.TemporaryDirectory()
        try:
            with patch.dict(os.environ, {"LOCALAPPDATA": temp.name}), \
                 patch.object(gamepad_service, "XInputReader", return_value=FakeReader()), \
                 patch.object(gamepad_service, "WinInput", return_value=FakeOutput()):
                service = gamepad_service.GamepadService()
                self.assertTrue(service.activate()["scanning"])
                stopped = service.stop_monitoring()
                self.assertFalse(stopped["scanning"])
                self.assertFalse(stopped["enabled"])
                service.close()
        finally:
            temp.cleanup()


class NetworkAddressTests(unittest.TestCase):
    def test_only_private_lan_ipv4_addresses_are_advertised(self):
        for address in ("10.1.2.3", "172.16.4.5", "192.168.31.147"):
            with self.subTest(address=address):
                self.assertTrue(_is_lan_ipv4(address))
        for address in ("198.18.0.1", "8.8.8.8", "127.0.0.1", "not-an-ip"):
            with self.subTest(address=address):
                self.assertFalse(_is_lan_ipv4(address))


if __name__ == "__main__":
    unittest.main()
