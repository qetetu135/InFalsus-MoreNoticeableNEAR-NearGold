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
        near.patch("restore", self.game)
        self.assertEqual(self.file.read_bytes(), raw)


fixture = None
if __name__ == "__main__":
    if len(sys.argv) > 1:
        fixture = sys.argv.pop(1)
    unittest.main()
