import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
import near


class TestPatch(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.game = Path(tmp.name)
        self.file = self.game / near.relative
        self.file.parent.mkdir(parents=True)

    def test_hex(self):
        self.assertEqual(near.normalize("#00ff99"), "00FF99")
        for bad in ("FFF", "XXXXXX", "FF 0000", "1234567"):
            with self.assertRaises(RuntimeError):
                near.normalize(bad)

    def test_palette(self):
        if not fixture:
            self.skipTest("Pass the original bundle as argument")
        import palette
        import tkinter as tk

        self.file.write_bytes(Path(fixture).read_bytes())
        root = tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        ui = palette.Palette(root, self.game)
        ui.code.set("123")
        self.assertEqual(ui.apply["state"], "disabled")
        ui.code.set("#00CCFF")
        root.after_cancel(ui.pending)
        ui.draw()
        self.assertEqual(ui.apply["state"], "normal")
        self.assertEqual(ui.preview.width(), 256)
        self.assertEqual(ui.preview.height(), 120)
        self.assertEqual(near.sha(self.file.read_bytes()), near.original)

    def test_unknown(self):
        self.file.write_bytes(b"unknown")
        with self.assertRaises(RuntimeError):
            near.patch("apply", self.game)
        self.assertEqual(self.file.read_bytes(), b"unknown")

    @patch("near.subprocess.check_output")
    def test_roundtrip(self, tasklist):
        if not fixture:
            self.skipTest("Pass the original bundle as argument")
        raw = Path(fixture).read_bytes()
        self.file.write_bytes(raw)
        near.patch("check", self.game)
        tasklist.return_value = b"infalsus.exe"
        with self.assertRaises(RuntimeError):
            near.patch("apply", self.game)
        self.assertEqual(self.file.read_bytes(), raw)
        tasklist.return_value = b""
        near.patch("apply", self.game)
        self.assertNotEqual(self.file.read_bytes(), raw)
        near.patch("apply", self.game)
        gold = self.file.read_bytes()
        for color in ("FF6600", "#00FF00", "0000FF", "000000", "FFFFFF"):
            near.patch("apply", self.game, color)
            self.assertNotEqual(self.file.read_bytes(), gold)
            near.patch("check", self.game)
        near.patch("apply", self.game)
        self.assertEqual(gold, self.file.read_bytes())
        near.patch("apply", self.game, "00FFFF")
        near.patch("restore", self.game)
        self.assertEqual(self.file.read_bytes(), raw)


fixture = None
if __name__ == "__main__":
    if len(sys.argv) > 1:
        fixture = sys.argv.pop(1)
    unittest.main()
