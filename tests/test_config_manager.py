import json
from pathlib import Path
import tempfile
import unittest

from config_manager import ConfigManager, SorterConfig, normalize_extension, normalize_mappings


class ConfigManagerTests(unittest.TestCase):
    def test_normalize_extension(self):
        self.assertEqual(normalize_extension("pdf"), ".pdf")
        self.assertEqual(normalize_extension("  .JPG "), ".jpg")
        self.assertEqual(normalize_extension("   "), "")

    def test_normalize_mappings_drops_incomplete_and_normalizes_keys(self):
        cleaned = normalize_mappings({
            " PDF ": " Documents ",
            ".png": "Images",
            "": "EmptyExt",
            ".txt": "   ",
        })
        self.assertEqual(cleaned, {".pdf": "Documents", ".png": "Images"})

    def test_load_missing_file_returns_defaults(self):
        with tempfile.TemporaryDirectory() as tmp:
            manager = ConfigManager(Path(tmp) / "missing.json")
            config = manager.load()
            self.assertEqual(config, SorterConfig(track_path="", mappings={}))

    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "nested" / "config.json"
            manager = ConfigManager(config_path)

            saved = manager.save(
                SorterConfig(
                    track_path="  C:/Downloads  ",
                    mappings={"txt": "Documents", ".JPG": "Images", "": "Ignored"},
                )
            )
            self.assertEqual(saved.track_path, "C:/Downloads")
            self.assertEqual(saved.mappings, {".txt": "Documents", ".jpg": "Images"})

            loaded = manager.load()
            self.assertEqual(loaded, saved)

            raw = json.loads(config_path.read_text(encoding="utf-8"))
            self.assertEqual(raw["track_path"], "C:/Downloads")
            self.assertEqual(raw["mappings"], {".txt": "Documents", ".jpg": "Images"})

    def test_load_invalid_json_raises_value_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "config.json"
            config_path.write_text("{not valid json", encoding="utf-8")
            manager = ConfigManager(config_path)
            with self.assertRaises(ValueError):
                manager.load()


if __name__ == "__main__":
    unittest.main()
