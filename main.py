import logging
import tkinter as tk

from config_manager import ConfigManager
from core.controller import SorterController
from ui.main_window import MainWindow


def main() -> None:
    """Initialize dependencies and launch the Auto File Sorter GUI."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    config_manager = ConfigManager()
    controller = SorterController(config_manager=config_manager)

    root = tk.Tk()
    MainWindow(root, controller=controller, config_manager=config_manager)
    root.mainloop()


if __name__ == "__main__":
    main()
