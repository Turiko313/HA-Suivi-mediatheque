import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import ModuleType
from unittest.mock import patch

package = ModuleType("media_test")
package.__path__ = ["custom_components/media_gap_analyzer"]
with patch.dict(sys.modules, {"media_test": package, "smbclient": None}):
    from media_test import scanner


class TestScanner(unittest.TestCase):
    def test_local_scan_is_repeatable(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ["Été (2024).MKV", "Été (2024).srt", "notes.mp4.txt"]:
                (root / name).touch()
            folder = root / "Film (1999)"
            folder.mkdir()
            (folder / "main.mp4").touch()
            for _ in range(3):
                result = scanner.scan_movies([str(root / "absent"), tmp])
                self.assertCountEqual([(m.title, m.year) for m in result],
                                      [("Été", 2024), ("Film", 1999)])

    def test_episode_formats(self):
        self.assertEqual(scanner._parse_episode("Series.S02E03.mkv"), (2, 3))
        self.assertEqual(scanner._parse_episode("Series.2x03.mp4"), (2, 3))
        self.assertIsNone(scanner._parse_episode("Trailer.mkv"))

    def test_scan_empty(self):
        self.assertEqual(scanner.scan_movies([]), [])
        self.assertEqual(scanner.scan_series([]), [])
