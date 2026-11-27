from pathlib import Path
import tempfile
import tkinter as tk
import unittest

from config_manager import ConfigManager, SorterConfig
from core.controller import SorterController
from ui.main_window import MainWindow
from ui.settings_window import SettingsDialog


class UiSmokeTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
            self.root.withdraw()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")

    def tearDown(self):
        if hasattr(self, "root") and self.root.winfo_exists():
            self.root.destroy()

    def test_main_window_and_settings_dialog_construct_and_save(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_manager = ConfigManager(Path(tmp) / "config.json")
            config_manager.save(
                SorterConfig(track_path=tmp, mappings={".pdf": "Documents"})
            )
            controller = SorterController(config_manager)

            window = MainWindow(self.root, controller=controller, config_manager=config_manager)
            self.assertEqual(window.status_card.status_label.cget("text"), "Status: Stopped")

            top = tk.Toplevel(self.root)
            top.withdraw()
            saved_configs = []
            dialog = SettingsDialog(
                top,
                config_manager=config_manager,
                on_saved=saved_configs.append,
            )
            dialog.mappings_card.add_row(extension="png", folder="Images")
            dialog.save_settings(show_message=False)

            self.assertEqual(len(saved_configs), 1)
            self.assertEqual(
                saved_configs[0].mappings,
                {".pdf": "Documents", ".png": "Images"},
            )


if __name__ == "__main__":
    unittest.main()
