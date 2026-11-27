from __future__ import annotations

import tkinter as tk

from ui.theme import DEFAULT_COLORS, resolve_colors


class Header(tk.Frame):
    """Reusable title and optional subtitle header block."""

    def __init__(
        self,
        parent,
        title: str,
        subtitle: str = "",
        colors=None,
        title_font=None,
        subtitle_font=None,
        subtitle_pady=(2, 0),
        **kwargs,
    ):
        self.colors = resolve_colors(colors)
        kwargs.setdefault("bg", self.colors["bg"])
        super().__init__(parent, **kwargs)

        self.title_label = tk.Label(
            self,
            text=title,
            font=title_font or ("Segoe UI", 18, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["text_primary"],
        )
        self.title_label.pack(anchor="w")

        self.subtitle_label = None
        if subtitle:
            self.subtitle_label = tk.Label(
                self,
                text=subtitle,
                font=subtitle_font or ("Segoe UI", 10),
                bg=self.colors["bg"],
                fg=self.colors["text_secondary"],
            )
            self.subtitle_label.pack(anchor="w", pady=subtitle_pady)


class StatusCard(tk.Frame):
    """Reusable card displaying a prominent status label and optional bottom divider."""

    def __init__(
        self,
        parent,
        initial_text: str = "Status: Stopped",
        initial_color: str | None = None,
        colors=None,
        status_font=None,
        show_divider: bool = True,
        **kwargs,
    ):
        self.colors = resolve_colors(colors)
        kwargs.setdefault("bg", self.colors["card_bg"])
        kwargs.setdefault("highlightbackground", self.colors["border"])
        kwargs.setdefault("highlightthickness", 1)
        super().__init__(parent, **kwargs)

        self.status_label = tk.Label(
            self,
            text=initial_text,
            font=status_font or ("Segoe UI", 12, "bold"),
            bg=self.colors["card_bg"],
            fg=initial_color or self.colors["danger"],
        )
        self.status_label.pack(pady=20)

        if show_divider:
            tk.Frame(self, height=1, bg=self.colors["border"]).pack(fill="x")

    def set_status(self, text: str, color: str | None = None) -> None:
        """Update the displayed status text and optional foreground color."""
        options = {"text": text}
        if color is not None:
            options["fg"] = color
        self.status_label.config(**options)


class ActionButton(tk.Button):
    """Reusable flat-styled action button with runtime appearance updates."""

    def __init__(
        self,
        parent,
        text: str,
        command=None,
        bg: str | None = None,
        fg: str = "white",
        activebackground: str | None = None,
        activeforeground: str | None = None,
        button_font=None,
        **kwargs,
    ):
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("cursor", "hand2")
        super().__init__(
            parent,
            text=text,
            bg=bg or DEFAULT_COLORS["primary"],
            fg=fg,
            font=button_font or ("Segoe UI", 10, "bold"),
            command=command,
            activebackground=activebackground or bg or DEFAULT_COLORS["primary_hover"],
            activeforeground=activeforeground if activeforeground is not None else fg,
            **kwargs,
        )

    def set_appearance(
        self,
        text: str | None = None,
        bg: str | None = None,
        fg: str | None = None,
        activebackground: str | None = None,
        activeforeground: str | None = None,
    ) -> None:
        """Update non-None visual attributes of the button."""
        updates = {
            key: value
            for key, value in (
                ("text", text),
                ("bg", bg),
                ("fg", fg),
                ("activebackground", activebackground),
                ("activeforeground", activeforeground),
            )
            if value is not None
        }
        if updates:
            self.config(**updates)


class ButtonGroup(tk.Frame):
    """Reusable vertical stack of ActionButton widgets."""

    def __init__(
        self,
        parent,
        buttons=None,
        colors=None,
        button_font=None,
        item_pady: int = 5,
        default_width: int = 25,
        **kwargs,
    ):
        self.colors = resolve_colors(colors)
        self.button_font = button_font or ("Segoe UI", 10, "bold")
        self.item_pady = item_pady
        self.default_width = default_width
        kwargs.setdefault("bg", self.colors["bg"])
        super().__init__(parent, **kwargs)

        self.buttons: list[ActionButton] = []
        for spec in buttons or ():
            self.add_button(**spec)

    def add_button(self, text: str, command=None, **button_kwargs) -> ActionButton:
        """Create, pack, and return a new ActionButton inside the group."""
        button_kwargs.setdefault("button_font", self.button_font)
        button_kwargs.setdefault("width", self.default_width)
        btn = ActionButton(self, text=text, command=command, **button_kwargs)
        btn.pack(fill="x", pady=self.item_pady)
        self.buttons.append(btn)
        return btn


class Footer(tk.Frame):
    """Reusable footer bar with aligned metadata text."""

    def __init__(self, parent, text: str = "", colors=None, text_font=None, side="right", **kwargs):
        self.colors = resolve_colors(colors)
        kwargs.setdefault("bg", self.colors["bg"])
        super().__init__(parent, **kwargs)

        self.label = tk.Label(
            self,
            text=text,
            font=text_font or ("Segoe UI", 10),
            bg=self.colors["bg"],
            fg=self.colors["text_secondary"],
        )
        self.label.pack(side=side)


class SectionCard(tk.Frame):
    """Bordered card container with a title row, description, and body frame."""

    def __init__(
        self,
        parent,
        title: str,
        description: str = "",
        colors=None,
        title_font=None,
        description_font=None,
        wraplength: int | None = None,
        padding: tuple[int, int] = (20, 20),
        **kwargs,
    ):
        self.colors = resolve_colors(colors)
        kwargs.setdefault("bg", self.colors["card_bg"])
        kwargs.setdefault("highlightbackground", self.colors["border"])
        kwargs.setdefault("highlightthickness", 1)
        super().__init__(parent, **kwargs)

        self.inner = tk.Frame(self, bg=self.colors["card_bg"])
        self.inner.pack(fill="both", expand=True, padx=padding[0], pady=padding[1])

        self.header_frame = tk.Frame(self.inner, bg=self.colors["card_bg"])
        self.header_frame.pack(fill="x", pady=(0, 8))

        self.title_label = tk.Label(
            self.header_frame,
            text=title,
            font=title_font or ("Segoe UI", 11, "bold"),
            bg=self.colors["card_bg"],
            fg=self.colors["text_primary"],
        )
        self.title_label.pack(side="left")

        if description:
            label_kwargs = {
                "text": description,
                "font": description_font or ("Segoe UI", 10),
                "bg": self.colors["card_bg"],
                "fg": self.colors["text_secondary"],
            }
            if wraplength is not None:
                label_kwargs["wraplength"] = wraplength
            tk.Label(self.inner, **label_kwargs).pack(anchor="w", pady=(0, 15))

        self.body = tk.Frame(self.inner, bg=self.colors["card_bg"])
        self.body.pack(fill="both", expand=True)


class ScrollableFrame(tk.Frame):
    """Reusable vertically scrollable container with hover-scoped mousewheel support."""

    def __init__(self, parent, colors=None, canvas_bg: str | None = None, **kwargs):
        self.colors = resolve_colors(colors)
        kwargs.setdefault("bg", self.colors["bg"])
        super().__init__(parent, **kwargs)

        bg = canvas_bg or self.colors["card_bg"]
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.content = tk.Frame(self.canvas, bg=bg)

        self.content.bind(
            "<Configure>",
            lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )

        self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True, padx=(0, 5))
        self.scrollbar.pack(side="right", fill="y")

        self._wheel_bound = False
        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)
        self.canvas.bind("<Destroy>", self._unbind_mousewheel)

    def _on_mousewheel(self, event) -> None:
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def _bind_mousewheel(self, _event=None) -> None:
        if not self._wheel_bound:
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
            self._wheel_bound = True

    def _unbind_mousewheel(self, _event=None) -> None:
        if self._wheel_bound:
            self.canvas.unbind_all("<MouseWheel>")
            self._wheel_bound = False

    def scroll_to_bottom(self) -> None:
        """Refresh scroll bounds and scroll to the bottom of the content frame."""
        self.content.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self.canvas.yview_moveto(1.0)
