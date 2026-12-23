"""Poppins font and darker text for every page (theme.py stays unchanged)."""
from pathlib import Path
from tkinter import ttk

import customtkinter as ctk
import theme

for file in (Path(__file__).parent / "fonts").glob("*.ttf"):
    ctk.FontManager.load_font(str(file))

BODY = "Lato"
HEAD = "Poppins"

theme.TEXT = "#2B1D12"    # deep coffee
theme.MUTED = "#6B5546"   # warm brown, easy to read


def _font(family, size, weight="normal"):
    return lambda: ctk.CTkFont(family=family, size=size, weight=weight)


theme.display_font = _font(HEAD, 32, "bold")
theme.title_font = _font(HEAD, 26, "bold")
theme.heading_font = _font(HEAD, 18, "bold")
theme.body_font = _font(BODY, 14)
theme.button_font = _font(HEAD, 14, "bold")
theme.small_font = _font(BODY, 12)
theme.mono_font = _font("Consolas", 14)

_original_tables = theme._style_tables


def _style_tables():
    _original_tables()
    style = ttk.Style()
    style.configure(theme._TREE_STYLE, font=(BODY, 12), rowheight=42, foreground=theme.TEXT)
    style.configure(theme._TREE_STYLE + ".Heading", font=(HEAD, 11, "bold"),
                    foreground=theme.TEXT)


theme._style_tables = _style_tables


def apply():
    """Call after theme.apply_theme(): sets the default family everywhere."""
    ctk.ThemeManager.theme["CTkFont"]["family"] = BODY
