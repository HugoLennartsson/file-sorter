from pathlib import Path
import tempfile
import time
import unittest

from config_manager import ConfigManager, SorterConfig
from core.controller import SorterController
from core.watcher import FolderWatcher


class WatcherAndControllerTests(unittest.TestCase):
    def test_watcher_validates_missing_directory(self):
        watcher = FolderWatcher(settle_delay=0.01)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                watcher.start(Path(tmp) / "missing", lambda _p: None)

    def test_controller_validates_empty_or_missing_track_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            manager = ConfigManager(Path(tmp) / "config.json")
            controller = SorterController(manager, FolderWatcher(settle_delay=0.01))

            with self.assertRaises(ValueError):
                controller.start()

            manager.save(SorterConfig(track_path=str(Path(tmp) / "does_not_exist"), mappings={}))
            with self.assertRaises(FileNotFoundError):
                controller.start()

    def test_controller_sorts_existing_and_new_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            watch_dir = tmp_path / "downloads"
            watch_dir.mkdir()
            (watch_dir / "existing.txt").write_text("old", encoding="utf-8")

            manager = ConfigManager(tmp_path / "config.json")
            manager.save(SorterConfig(track_path=str(watch_dir), mappings={".txt": "Documents"}))

            controller = SorterController(manager, FolderWatcher(settle_delay=0.05))
            try:
                batch = controller.start()
                self.assertEqual(batch.sorted_count, 1)
                self.assertTrue(controller.running)
                self.assertTrue((watch_dir / "Documents" / "existing.txt").exists())

                new_file = watch_dir / "fresh.txt"
                new_file.write_text("new", encoding="utf-8")

                deadline = time.monotonic() + 3.0
                moved_path = watch_dir / "Documents" / "fresh.txt"
                while time.monotonic() < deadline and not moved_path.exists():
                    time.sleep(0.05)

                self.assertTrue(moved_path.exists())
            finally:
                controller.stop()
                self.assertFalse(controller.running)


if __name__ == "__main__":
    unittest.main()
