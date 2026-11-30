import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import check_access as ca


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name) / "maize"
        (root / "healthy").mkdir(parents=True)
        (root / "fall_armyworm").mkdir()
        (root / "healthy" / "a.jpg").write_bytes(b"aaa")
        (root / "healthy" / "b.JPG").write_bytes(b"bbb")
        (root / "fall_armyworm" / "c.png").write_bytes(b"ccc")
        (root / "fall_armyworm" / "notes.txt").write_text("not an image")
        self.root = root

    def tearDown(self):
        self.tmp.cleanup()

    def test_counts_images_per_class_and_ignores_other_files(self):
        inv = ca.inventory(self.root)
        self.assertEqual({k: len(v) for k, v in inv.items()}, {"healthy": 2, "fall_armyworm": 1})

    def test_hash_is_stable_and_differs_between_files(self):
        inv = ca.inventory(self.root)
        digests = [d for files in inv.values() for _, d in files]
        self.assertEqual(len(set(digests)), 3)
        self.assertEqual(inv["healthy"][0][1], ca.sha256(self.root / "healthy" / "a.jpg"))

    def test_missing_folder_raises(self):
        with self.assertRaises(FileNotFoundError):
            ca.inventory(self.root / "nope")

    def test_cli_inventory_writes_log_and_manifest(self):
        out = Path(self.tmp.name) / "logs" / "access_log.md"
        ca.main(["inventory", str(self.root), "--out", str(out)])
        self.assertIn("Total images: 3", out.read_text(encoding="utf-8"))
        self.assertTrue((out.parent / "manifest_sha256.tsv").exists())

    def test_unreachable_url_is_recorded_not_raised(self):
        status, note = ca.check_url("http://127.0.0.1:9/", timeout=2)
        self.assertIsNone(status)
        self.assertTrue(note)


if __name__ == "__main__":
    unittest.main()
