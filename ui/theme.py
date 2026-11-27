from __future__ import annotations

from tkinter import font
from typing import Mapping

DEFAULT_COLORS: dict[str, str] = {
    "bg": "#f5f5f5",
    "card_bg": "#ffffff",
    "row_bg": "#fafafa",
    "primary": "#2196F3",
    "primary_hover": "#1976D2",
    "success": "#4CAF50",
    "success_hover": "#388E3C",
    "danger": "#f44336",
    "danger_hover": "#d32f2f",
    "error": "#f44336",
    "text_primary": "#333333",
    "text_secondary": "#666666",
    "border": "#e0e0e0",
}


def resolve_colors(colors: Mapping[str, str] | None = None) -> dict[str, str]:
    """Merge caller-provided color overrides with DEFAULT_COLORS."""
    resolved = dict(DEFAULT_COLORS)
    if colors:
        resolved.update(colors)
    return resolved


def create_fonts(root=None) -> dict[str, font.Font]:
    """Create the standard UI font set bound to the given Tk root."""
    return {
        "title": font.Font(root=root, family="Segoe UI", size=18, weight="bold"),
        "section_title": font.Font(root=root, family="Segoe UI", size=16, weight="bold"),
        "heading": font.Font(root=root, family="Segoe UI", size=12, weight="bold"),
        "subheading": font.Font(root=root, family="Segoe UI", size=11, weight="bold"),
        "normal": font.Font(root=root, family="Segoe UI", size=10),
        "small": font.Font(root=root, family="Segoe UI", size=9),
        "button": font.Font(root=root, family="Segoe UI", size=10, weight="bold"),
        "small_button": font.Font(root=root, family="Segoe UI", size=9, weight="bold"),
    }
