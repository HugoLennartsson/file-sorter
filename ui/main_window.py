from __future__ import annotations

import tkinter as tk
from tkinter import messagebox

from config_manager import ConfigManager
from core.controller import SorterController
from ui.settings_window import SettingsDialog
from ui.theme import create_fonts, resolve_colors
from ui.widgets import ButtonGroup, Footer, Header, StatusCard


class MainWindow:
    """Main application control panel coordinating user actions and status display."""

    def __init__(
        self,
        root: tk.Tk,
        controller: SorterController,
        config_manager: ConfigManager,
        colors=None,
        fonts=None,
    ):
        self.root = root
        self.controller = controller
        self.config_manager = config_manager
        self.colors = resolve_colors(colors)
        self.fonts = fonts or create_fonts(self.root)
        self.settings_window: tk.Toplevel | None = None

        self.root.title("File sorter")
        self.root.geometry("450x500")
        self.root.resizable(False, False)
        self.root.configure(bg=self.colors["bg"])

        main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        main_frame.pack(fill="both", expand=True, padx=30, pady=25)

        self.header = Header(
            main_frame,
            title="Auto File Sorter",
            subtitle="Organize your files automatically",
            colors=self.colors,
            title_font=self.fonts["title"],
            subtitle_font=self.fonts["normal"],
        )
        self.header.pack(fill="x", pady=(0, 20))

        self.status_card = StatusCard(
            main_frame,
            initial_text="Status: Stopped",
            initial_color=self.colors["danger"],
            colors=self.colors,
            status_font=self.fonts["heading"],
        )
        self.status_card.pack(fill="x", pady=10)

        self.button_group = ButtonGroup(
            main_frame,
            colors=self.colors,
            button_font=self.fonts["button"],
        )
        self.button_group.pack(fill="x", pady=15)

        self.start_btn = self.button_group.add_button(
            "Start Sorter",
            command=self.toggle_sorter,
            bg=self.colors["success"],
            fg="white",
            activebackground=self.colors["success_hover"],
            activeforeground="white",
        )
        self.settings_btn = self.button_group.add_button(
            "Settings",
            command=self.open_settings,
            bg=self.colors["card_bg"],
            fg=self.colors["text_primary"],
            activebackground="#e3f2fd",
            activeforeground=self.colors["primary"],
        )
        self.exit_btn = self.button_group.add_button(
            "Exit",
            command=self.on_close,
            bg=self.colors["card_bg"],
            fg=self.colors["text_secondary"],
            activebackground="#ffebee",
            activeforeground=self.colors["danger"],
        )

        self.footer = Footer(
            main_frame,
            text="v1.0",
            colors=self.colors,
            text_font=self.fonts["normal"],
        )
        self.footer.pack(fill="x", side="bottom")

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def toggle_sorter(self) -> None:
        """Start or stop the sorter and update status indicators accordingly."""
        if not self.controller.running:
            try:
                self.controller.start()
                self._set_running_ui(True)
            except Exception as exc:
                messagebox.showerror("Error", f"Could not start: {exc}", parent=self.root)
        else:
            self.controller.stop()
            self._set_running_ui(False)

    def _set_running_ui(self, running: bool) -> None:
        if running:
            self.status_card.set_status("Status: Running", self.colors["success"])
            self.start_btn.set_appearance(
                text="Stop Sorter",
                bg=self.colors["danger"],
                activebackground=self.colors["danger_hover"],
            )
        else:
            self.status_card.set_status("Status: Stopped", self.colors["danger"])
            self.start_btn.set_appearance(
                text="Start Sorter",
                bg=self.colors["success"],
                activebackground=self.colors["success_hover"],
            )

    def open_settings(self) -> None:
        """Open the modal Settings dialog, or bring an existing one to focus."""
        if self.settings_window is not None and self.settings_window.winfo_exists():
            self.settings_window.lift()
            self.settings_window.focus_force()
            return

        self.settings_window = tk.Toplevel(self.root)
        self.settings_window.attributes("-topmost", True)
        SettingsDialog(
            self.settings_window,
            config_manager=self.config_manager,
            colors=self.colors,
            fonts=self.fonts,
        )
        self.settings_window.transient(self.root)
        self.settings_window.grab_set()

    def on_close(self) -> None:
        """Ensure background watcher threads are stopped before exiting."""
        if self.controller.running:
            self.controller.stop()
        self.root.destroy()
