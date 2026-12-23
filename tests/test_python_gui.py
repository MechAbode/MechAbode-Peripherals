import unittest
from tkinter import Tk

from python_gui.app import ACTION_CHOICES, ACTION_LABELS, TEXT, PeripheralsApp, phone_qr_payload


class PythonGuiTests(unittest.TestCase):
    def test_all_labels_have_bilingual_text(self):
        self.assertTrue(TEXT)
        self.assertTrue(all(len(value) == 2 and all(value) for value in TEXT.values()))

    def test_action_choices_have_labels(self):
        self.assertEqual(set(ACTION_CHOICES), set(ACTION_LABELS))

    def test_pair_code_is_added_to_phone_qr_url(self):
        self.assertEqual(
            phone_qr_payload("http://192.168.1.2:8767/mouse", "123456"),
            "http://192.168.1.2:8767/mouse?pair=123456",
        )
        self.assertEqual(
            phone_qr_payload("http://192.168.1.2/mouse?mode=touch", "654321"),
            "http://192.168.1.2/mouse?mode=touch&pair=654321",
        )

    def test_gui_initializes_and_draws_qr(self):
        root = Tk()
        root.withdraw()
        try:
            app = PeripheralsApp(root)
            app._update_qr("http://192.168.1.2:8767/mouse?pair=123456")
            root.update_idletasks()
            self.assertEqual(root.title(), "美科博得外设")
            self.assertGreater(len(app.qr_canvas.find_all()), 0)
        finally:
            root.destroy()
