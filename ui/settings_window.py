from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox
from typing import Callable, Mapping

from config_manager import ConfigManager, SorterConfig
from ui.theme import create_fonts, resolve_colors
from ui.widgets import ActionButton, Header, ScrollableFrame, SectionCard


class FolderSelectorCard(SectionCard):
    """Card section allowing the user to enter or browse for the monitored folder."""

    def __init__(
        self,
        parent,
        initial_path: str = "",
        colors=None,
        fonts=None,
        **kwargs,
    ):
        resolved_colors = resolve_colors(colors)
        ui_fonts = fonts or create_fonts(parent)
        super().__init__(
            parent,
            title="Folder to Monitor",
            description="Select the folder where files will be monitored and sorted.",
            colors=resolved_colors,
            title_font=ui_fonts["subheading"],
            description_font=ui_fonts["normal"],
            wraplength=500,
            **kwargs,
        )

        path_frame = tk.Frame(self.body, bg=self.colors["card_bg"])
        path_frame.pack(fill="x")

        self.path_var = tk.StringVar(value=initial_path)
        self.path_entry = tk.Entry(
            path_frame,
            textvariable=self.path_var,
            font=ui_fonts["normal"],
            bg=self.colors["bg"],
            fg=self.colors["text_primary"],
            relief="flat",
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        self.path_entry.pack(side="left", expand=True, fill="x", ipady=8)

        self.browse_btn = ActionButton(
            path_frame,
            text="Browse",
            command=self._browse_folder,
            bg=self.colors["primary"],
            activebackground=self.colors["primary_hover"],
            button_font=ui_fonts["small_button"],
            padx=20,
            pady=5,
        )
        self.browse_btn.pack(side="right", padx=(10, 0))

    def _browse_folder(self) -> None:
        if self.browse_btn["state"] == "disabled":
            return
        self.browse_btn.config(state="disabled")
        try:
            selected_path = filedialog.askdirectory(parent=self.winfo_toplevel())
            if selected_path:
                self.path_var.set(selected_path)
        finally:
            self.browse_btn.config(state="normal")

    def get_path(self) -> str:
        """Return the currently entered folder path."""
        return self.path_var.get().strip()


class MappingRow(tk.Frame):
    """Single extension-to-subfolder editable mapping row."""

    def __init__(
        self,
        parent,
        extension: str = "",
        folder: str = "",
        on_remove: Callable[[MappingRow], None] | None = None,
        colors=None,
        fonts=None,
    ):
        self.colors = resolve_colors(colors)
        ui_fonts = fonts or create_fonts(parent)
        super().__init__(parent, bg=self.colors["row_bg"])

        ext_frame = tk.Frame(self, bg=self.colors["row_bg"])
        ext_frame.pack(side="left", padx=(5, 10))

        tk.Label(
            ext_frame,
            text="Extension:",
            font=ui_fonts["normal"],
            bg=self.colors["row_bg"],
            fg=self.colors["text_primary"],
        ).pack(side="left", padx=(0, 5))

        self.ext_var = tk.StringVar(value=extension)
        self.ext_entry = tk.Entry(
            ext_frame,
            textvariable=self.ext_var,
            font=ui_fonts["normal"],
            width=12,
            bg=self.colors["card_bg"],
            relief="flat",
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        self.ext_entry.pack(side="left", ipady=4)

        folder_frame = tk.Frame(self, bg=self.colors["row_bg"])
        folder_frame.pack(side="left", padx=10)

        tk.Label(
            folder_frame,
            text="Folder:",
            font=ui_fonts["normal"],
            bg=self.colors["row_bg"],
            fg=self.colors["text_primary"],
        ).pack(side="left", padx=(0, 5))

        self.folder_var = tk.StringVar(value=folder)
        self.folder_entry = tk.Entry(
            folder_frame,
            textvariable=self.folder_var,
            font=ui_fonts["normal"],
            width=20,
            bg=self.colors["card_bg"],
            relief="flat",
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        self.folder_entry.pack(side="left", ipady=4)

        self.remove_btn = ActionButton(
            self,
            text="X",
            command=lambda: on_remove(self) if on_remove else None,
            bg=self.colors["error"],
            activebackground=self.colors["danger_hover"],
            button_font=ui_fonts["small_button"],
            padx=12,
            pady=2,
        )
        self.remove_btn.pack(side="right", padx=5)

    def get_pair(self) -> tuple[str, str]:
        """Return the raw (extension, folder) values entered in this row."""
        return self.ext_var.get(), self.folder_var.get()

    def focus_extension(self) -> None:
        """Focus the extension input field."""
        self.ext_entry.focus_set()


class MappingsEditorCard(SectionCard):
    """Scrollable list editor for managing extension-to-folder mappings."""

    def __init__(self, parent, colors=None, fonts=None, **kwargs):
        resolved_colors = resolve_colors(colors)
        self.ui_fonts = fonts or create_fonts(parent)
        super().__init__(
            parent,
            title="File Mappings",
            description="Specify which folder each file type should be moved to.",
            colors=resolved_colors,
            title_font=self.ui_fonts["subheading"],
            description_font=self.ui_fonts["normal"],
            **kwargs,
        )

        self.add_btn = ActionButton(
            self.header_frame,
            text="+ Add Extension",
            command=lambda: self.add_row(scroll_to_new=True),
            bg=self.colors["primary"],
            activebackground=self.colors["primary_hover"],
            button_font=self.ui_fonts["small_button"],
            padx=15,
            pady=4,
        )
        self.add_btn.pack(side="right")

        self.scroll_container = ScrollableFrame(self.body, colors=self.colors)
        self.scroll_container.pack(fill="both", expand=True)
        self.rows: list[MappingRow] = []

    def load_mappings(self, mappings: Mapping[str, str]) -> None:
        """Populate rows from an existing extension-to-folder mapping."""
        for row in list(self.rows):
            row.destroy()
        self.rows.clear()

        for extension, folder in mappings.items():
            self.add_row(extension=extension, folder=folder)

    def add_row(
        self,
        extension: str = "",
        folder: str = "",
        scroll_to_new: bool = False,
    ) -> MappingRow:
        """Append a new MappingRow to the scrollable list."""
        row = MappingRow(
            self.scroll_container.content,
            extension=extension,
            folder=folder,
            on_remove=self.remove_row,
            colors=self.colors,
            fonts=self.ui_fonts,
        )
        row.pack(fill="x", padx=5, pady=3)
        self.rows.append(row)

        if scroll_to_new:
            self.scroll_container.scroll_to_bottom()
            row.focus_extension()

        return row

    def remove_row(self, row: MappingRow) -> None:
        """Destroy and unregister the given MappingRow."""
        if row in self.rows:
            self.rows.remove(row)
            row.destroy()

    def get_mappings(self) -> dict[str, str]:
        """Collect all current extension-to-folder pairs from the editor rows."""
        collected: dict[str, str] = {}
        for row in self.rows:
            ext, folder = row.get_pair()
            if ext.strip() and folder.strip():
                collected[ext] = folder
        return collected


class SettingsDialog:
    """Coordinator for the settings window composing folder and mapping editors."""

    def __init__(
        self,
        root: tk.Misc,
        config_manager: ConfigManager,
        colors=None,
        fonts=None,
        on_saved: Callable[[SorterConfig], None] | None = None,
    ):
        self.root = root
        self.config_manager = config_manager
        self.on_saved = on_saved
        self.colors = resolve_colors(colors)
        self.fonts = fonts or create_fonts(self.root)

        self.root.title("Settings")
        self.root.geometry("600x850")
        self.root.resizable(False, False)
        self.root.attributes("-topmost", False)
        self.root.configure(bg=self.colors["bg"])

        config = self.config_manager.load()

        main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        main_frame.pack(fill="both", expand=True, padx=25, pady=20)

        self.header = Header(
            main_frame,
            title="Settings",
            subtitle="Configure folder monitoring and file mappings",
            colors=self.colors,
            title_font=self.fonts["section_title"],
            subtitle_font=self.fonts["normal"],
            subtitle_pady=(5, 20),
        )
        self.header.pack(fill="x")

        buttons_container = tk.Frame(main_frame, bg=self.colors["bg"])
        buttons_container.pack(side="bottom", fill="x", pady=20)

        self.save_btn = ActionButton(
            buttons_container,
            text="Save Settings",
            command=self.save_settings,
            bg=self.colors["success"],
            activebackground=self.colors["success_hover"],
            button_font=self.fonts["small_button"],
            padx=30,
            pady=8,
        )
        self.save_btn.pack(side="right")

        self.cancel_btn = ActionButton(
            buttons_container,
            text="Cancel",
            command=self.root.destroy,
            bg=self.colors["card_bg"],
            fg=self.colors["text_secondary"],
            activebackground="#ffebee",
            activeforeground=self.colors["error"],
            button_font=self.fonts["small_button"],
            padx=20,
            pady=8,
        )
        self.cancel_btn.pack(side="right", padx=(0, 10))

        sections_container = tk.Frame(main_frame, bg=self.colors["bg"])
        sections_container.pack(side="top", fill="both", expand=True)

        self.folder_card = FolderSelectorCard(
            sections_container,
            initial_path=config.track_path,
            colors=self.colors,
            fonts=self.fonts,
        )
        self.folder_card.pack(fill="x", pady=10)

        self.mappings_card = MappingsEditorCard(
            sections_container,
            colors=self.colors,
            fonts=self.fonts,
        )
        self.mappings_card.pack(fill="both", expand=True, pady=10)
        self.mappings_card.load_mappings(config.mappings)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def save_settings(self, show_message: bool = True) -> None:
        """Persist edited settings via ConfigManager and close the dialog."""
        try:
            updated = self.config_manager.save(
                SorterConfig(
                    track_path=self.folder_card.get_path(),
                    mappings=self.mappings_card.get_mappings(),
                )
            )
            if self.on_saved is not None:
                self.on_saved(updated)
            if show_message:
                messagebox.showinfo("Success", "Settings saved successfully!", parent=self.root)
            self.root.destroy()
        except Exception as exc:
            messagebox.showerror("Error", f"Could not save settings: {exc}", parent=self.root)

    def on_close(self) -> None:
        """Auto-save settings when the window is closed via the title bar."""
        self.save_settings(show_message=False)
