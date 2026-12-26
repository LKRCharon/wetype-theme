import tempfile
import unittest
from pathlib import Path

import wetype_windows as win


class InventoryTest(unittest.TestCase):
    def test_program_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            program = root / "Test.DLL"
            data = (b"MZ".ljust(60, b"\0") + b"\x40\0\0\0PE\0\0\x64\x86"
                    + bytes.fromhex("76b100ff") * 20)
            program.write_bytes(data)
            (root / "ignore.txt").write_text("#00B176")
            (root / "preview.svg").write_bytes("#00b176".encode("utf-16le"))
            report = win.inventory(root)
            self.assertEqual(report["errors"], [])
            files = report["files"]
            self.assertEqual(set(files), {"Test.DLL", "preview.svg"})
            self.assertEqual(files["Test.DLL"]["architecture"], "x64")
            hit = next(h for h in files["Test.DLL"]["hits"] if h["encoding"] == "BGRA")
            self.assertTrue(hit["truncated"])
            self.assertEqual(hit["offsets"][0], hex(70))
            self.assertEqual(files["preview.svg"]["hits"][0]["color"], "#00B176")
            self.assertEqual(program.read_bytes(), data)
            self.assertNotIn(tmp, str(report))

    def test_bad_header(self):
        self.assertIsNone(win.architecture(b"MZ" + b"\xff" * 64))


if __name__ == "__main__":
    unittest.main()
