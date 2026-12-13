from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "plugins" / "ez-local-send"))

from stage_utils import (
    resolve_allowed_source,
    stage_file,
    validate_target_name,
)


class StageUtilsTests(unittest.TestCase):
    def test_stage_file_copies_and_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_dir = root / "Downloads"
            outbox = root / "outbox"
            source_dir.mkdir()
            outbox.mkdir()
            source = source_dir / "report.txt"
            source.write_bytes(b"test payload")

            result = stage_file(source, outbox, max_file_size_mb=1)
            self.assertEqual(result["name"], "report.txt")
            self.assertEqual(result["size_bytes"], 12)
            self.assertEqual((outbox / "report.txt").read_bytes(), b"test payload")
            self.assertEqual(len(result["sha256"]), 64)

    def test_collision_never_overwrites(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source_dir = root / "Downloads"
            outbox = root / "outbox"
            source_dir.mkdir()
            outbox.mkdir()
            source = source_dir / "report.txt"
            source.write_text("new", encoding="utf-8")
            (outbox / "report.txt").write_text("old", encoding="utf-8")

            result = stage_file(source, outbox, max_file_size_mb=1)
            self.assertEqual(result["name"], "report (1).txt")
            self.assertEqual((outbox / "report.txt").read_text(), "old")

    def test_resolve_allowed_source_rejects_outside_root(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            allowed = root / "Downloads"
            outside = root / "secrets"
            allowed.mkdir()
            outside.mkdir()
            (allowed / "ok.txt").write_text("ok")
            (outside / "no.txt").write_text("no")
            self.assertEqual(resolve_allowed_source("ok.txt", [allowed]), (allowed / "ok.txt").resolve())
            with self.assertRaises(ValueError):
                resolve_allowed_source(str(outside / "no.txt"), [allowed])

    def test_target_name_validation(self):
        for bad in ("../escape.txt", "C:foo.txt", "NUL.txt", "bad?.txt", "trailing."):
            with self.subTest(name=bad):
                with self.assertRaises(ValueError):
                    validate_target_name(bad)
        self.assertEqual(validate_target_name("safe-report.pdf"), "safe-report.pdf")


if __name__ == "__main__":
    unittest.main()
