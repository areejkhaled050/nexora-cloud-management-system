"""Shared Nexora theme: Warm Beige & Caramel.

Centralized theme for all Nexora pages.
Import this module instead of defining colors individually.
"""

import tkinter.font as tkfont
from tkinter import ttk

import customtkinter as ctk


# ------------------------------------------------------------
# Colors: Warm Beige & Caramel Theme
# ------------------------------------------------------------

BG = "#F6F2E8"             # Main window background
PANEL = "#FFFEFA"          # Cards and sidebar
PANEL_2 = "#F1EADF"        # Inputs and raised elements
ROW_ALT = "#F8F4EC"        # Alternate table rows
LINE = "#E8E0D4"           # Borders and separators

TEXT = "#332D27"           # Main text
MUTED = "#8B8176"          # Secondary text

CYAN = "#779B83"           # Secondary accent / green
PURPLE = "#AD7548"         # Primary caramel accent
PURPLE_HOVER = "#8F5D37"   # Dark caramel hover
PURPLE_SOFT = "#F0E2D4"    # Soft caramel background

SUCCESS = "#779B83"
WARNING = "#D6A65D"
ERROR = "#C76B5B"

DANGER_BG = "#F8E9E5"

CARD_RADIUS = 18
BTN_RADIUS = 12
PAGE_PAD = 30


# ------------------------------------------------------------
# Global Appearance
# ------------------------------------------------------------

def apply_theme():
    """Set the global CustomTkinter appearance."""
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")


# ------------------------------------------------------------
# Fonts
# ------------------------------------------------------------

def display_font():
    return ctk.CTkFont(size=28, weight="bold")


def title_font():
    return ctk.CTkFont(size=24, weight="bold")


def heading_font():
    return ctk.CTkFont(size=16, weight="bold")


def body_font():
    return ctk.CTkFont(size=13)


def button_font():
    return ctk.CTkFont(size=13, weight="bold")


def small_font():
    return ctk.CTkFont(size=11)


def mono_font():
    return ctk.CTkFont(family="DejaVu Sans Mono", size=12)


# ------------------------------------------------------------
# Ready-made Widgets
# ------------------------------------------------------------

def card(parent, **kwargs):
    """Create a rounded white card."""

    options = dict(fg_color=PANEL,corner_radius=CARD_RADIUS,border_width=1,border_color=LINE)

    options.update(kwargs)

    return ctk.CTkFrame(parent, **options)


def primary_button(parent, text, command=None, width=110, **kwargs):
    """Main caramel action button."""

    options = dict(
        text=text,
        command=command,
        width=width,
        height=38,
        corner_radius=BTN_RADIUS,
        fg_color=PURPLE,
        hover_color=PURPLE_HOVER,
        text_color="#FFFFFF",
        font=button_font()
    )

    options.update(kwargs)

    return ctk.CTkButton(parent, **options)


def ghost_button(parent, text, command=None, width=100, **kwargs):
    """Secondary button."""

    options = dict(
        text=text,
        command=command,
        width=width,
        height=38,
        corner_radius=BTN_RADIUS,
        fg_color=PANEL_2,
        hover_color=LINE,
        text_color=TEXT,
        border_width=1,
        border_color=LINE,
        font=button_font()
    )

    options.update(kwargs)

    return ctk.CTkButton(parent, **options)


def danger_button(parent, text, command=None, width=100, **kwargs):
    """Destructive action button."""

    options = dict(
        text=text,
        command=command,
        width=width,
        height=38,
        corner_radius=BTN_RADIUS,
        fg_color=DANGER_BG,
        hover_color="#F1D8D2",
        text_color=ERROR,
        border_width=1,
        border_color="#EBCBC3",
        font=button_font()
    )

    options.update(kwargs)

    return ctk.CTkButton(parent, **options)


def entry(parent, placeholder="", width=200, **kwargs):
    """Text input with the Nexora theme."""

    options = dict(
        width=width,
        height=38,
        corner_radius=BTN_RADIUS,
        fg_color=PANEL,
        border_color=LINE,
        border_width=1,
        text_color=TEXT,
        placeholder_text=placeholder,
        placeholder_text_color=MUTED,
        font=body_font()
    )

    options.update(kwargs)

    return ctk.CTkEntry(parent, **options)


def page_header(parent, title, subtitle=""):
    frame = ctk.CTkFrame(parent, fg_color="transparent")

    ctk.CTkLabel(
        frame,
        text=title,
        text_color=TEXT,
        font=ctk.CTkFont(size=28, weight="bold"),
        anchor="w"
    ).pack(anchor="w")

    if subtitle:
        ctk.CTkLabel(
            frame,
            text=subtitle,
            text_color=MUTED,
            font=body_font(),
            anchor="w"
        ).pack(anchor="w", pady=(2, 0))

    return frame


# ------------------------------------------------------------
# Statistics Card
# ------------------------------------------------------------

class StatCard(ctk.CTkFrame):

    def __init__(self, master, label, value="-", accent=CYAN):

        super().__init__(
            master,
            fg_color=PANEL,
            corner_radius=CARD_RADIUS,
            border_width=1,
            border_color=LINE
        )

        ctk.CTkFrame(
            self,
            width=36,
            height=4,
            corner_radius=2,
            fg_color=accent
        ).pack(anchor="w", padx=18, pady=(16, 0))

        ctk.CTkLabel(
            self,
            text=label,
            text_color=MUTED,
            font=body_font(),
            anchor="w"
        ).pack(anchor="w", padx=18, pady=(8, 0))

        self._value = ctk.CTkLabel(
            self,
            text=str(value),
            text_color=TEXT,
            font=display_font(),
            anchor="w"
        )

        self._value.pack(anchor="w", padx=18, pady=(0, 14))

    def set(self, value):
        self._value.configure(text=str(value))


# ------------------------------------------------------------
# Tables
# ------------------------------------------------------------

_TREE_STYLE = "Nexora.Treeview"


def _style_tables():

    family = tkfont.nametofont("TkDefaultFont").actual("family")

    style = ttk.Style()
    style.theme_use("clam")

    style.layout(
        _TREE_STYLE,
        [("Treeview.treearea", {"sticky": "nswe"})]
    )

    style.configure(
        _TREE_STYLE,
        background=PANEL,
        foreground=TEXT,
        fieldbackground=PANEL,
        borderwidth=0,
        relief="flat",
        rowheight=38,
        font=(family, 11)
    )

    style.configure(
        _TREE_STYLE + ".Heading",
        background=PANEL_2,
        foreground=TEXT,
        relief="flat",
        borderwidth=0,
        padding=(4, 9),
        font=(family, 12, "bold")
    )

    style.map(
        _TREE_STYLE,
        background=[("selected", PURPLE)],
        foreground=[("selected", "#FFFFFF")]
    )

    style.map(
        _TREE_STYLE + ".Heading",
        background=[("active", LINE)]
    )


def create_table(parent, columns):
    """Create a themed table with a scrollbar."""

    _style_tables()

    frame = ctk.CTkFrame(
        parent,
        fg_color=PANEL,
        corner_radius=12,
        border_width=1,
        border_color=LINE
    )

    tree = ttk.Treeview(
        frame,
        columns=[c[0] for c in columns],
        show="headings",
        style=_TREE_STYLE,
        selectmode="browse"
    )

    for key, title, width in columns:
        tree.heading(key, text=title, anchor="w")
        tree.column(key, width=width, minwidth=60, anchor="w")

    tree.tag_configure("odd", background=PANEL)
    tree.tag_configure("even", background=ROW_ALT)
    tree.tag_configure("dim", foreground=MUTED)

    scroll = ctk.CTkScrollbar(
        frame,
        command=tree.yview,
        button_color=LINE,
        button_hover_color=PURPLE,
        width=12
    )

    tree.configure(yscrollcommand=scroll.set)

    tree.pack(
        side="left",
        fill="both",
        expand=True,
        padx=(2, 0),
        pady=2
    )

    scroll.pack(
        side="right",
        fill="y",
        padx=(0, 3),
        pady=3
    )

    return frame, tree


def fill_table(tree, rows, dim_if=None):
    """Fill the table with rows."""

    tree.delete(*tree.get_children())

    for index, row in enumerate(rows):

        tags = ["even" if index % 2 else "odd"]

        if dim_if and dim_if(row):
            tags.append("dim")

        tree.insert(
            "",
            "end",
            values=list(row),
            tags=tags
        )
