import tempfile
import unittest
from pathlib import Path

import app


class SafetyHelperTests(unittest.TestCase):
    def test_is_within_accepts_descendants_and_rejects_siblings(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "cache"
            child = root / "nested" / "item.tmp"
            sibling = Path(temp) / "cache-other" / "item.tmp"
            self.assertTrue(app.is_within(child, root))
            self.assertFalse(app.is_within(sibling, root))

    def test_format_bytes(self):
        self.assertEqual(app.format_bytes(0), "0 B")
        self.assertEqual(app.format_bytes(1024), "1.0 KB")

    def test_scan_root_lists_files_but_does_not_follow_symlink(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "root"
            root.mkdir()
            (root / "ordinary.tmp").write_text("hello")
            outside = Path(temp) / "outside"
            outside.mkdir()
            (outside / "secret.tmp").write_text("not in root")
            link = root / "linked"
            try:
                link.symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation unavailable")
            results = app.scan_root(root)
            self.assertEqual([entry[0].name for entry in results], ["ordinary.tmp"])


if __name__ == "__main__":
    unittest.main()
