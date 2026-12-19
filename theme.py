"""Shared Nexora theme: colours, fonts and ready-made widgets.

Import this module instead of typing colour codes in your page, so all
pages look the same:

    import theme

    class MyPage(ctk.CTkFrame):
        def __init__(self, master):
            super().__init__(master, fg_color=theme.BG)
            theme.page_header(self, "My Page", "One line about it").pack(
                fill="x", padx=theme.PAGE_PAD, pady=(28, 14))
            box = theme.card(self)
            box.pack(fill="both", expand=True, padx=theme.PAGE_PAD, pady=(0, 28))
            theme.primary_button(box, "Run", self.run).pack(padx=18, pady=18)

Helpers in this file: card, primary_button, ghost_button, danger_button,
entry, page_header, StatCard, status colours, create_table / fill_table.
"""

import tkinter.font as tkfont
from tkinter import ttk

import customtkinter as ctk

# ------------------------------------------------------------
# Colours: deep navy cards with purple and cyan accents
# ------------------------------------------------------------
BG = "#080f22"            # window background
PANEL = "#0f1a38"         # sidebar, cards and frames
PANEL_2 = "#16254f"       # inputs, raised elements, hover
ROW_ALT = "#122044"       # alternate table row
LINE = "#233360"          # borders and separators
TEXT = "#eaf0ff"          # main text
MUTED = "#8a99c2"         # secondary text
CYAN = "#22d3ee"          # primary accent
PURPLE = "#8b6cf6"        # secondary accent (buttons, active items)
PURPLE_HOVER = "#7656f0"  # button hover
PURPLE_SOFT = "#2a2563"   # soft purple background
SUCCESS = "#4ade80"       # success messages
WARNING = "#fbbf24"       # warnings
ERROR = "#f87171"         # error messages
DANGER_BG = "#3a1c2e"     # background of danger buttons

CARD_RADIUS = 18
BTN_RADIUS = 12
PAGE_PAD = 30             # left/right margin of page content


def apply_theme():
    """Set the global CustomTkinter appearance. Called once in main.py."""
    ctk.set_appearance_mode("dark")


# Fonts. These are functions because CustomTkinter fonts can only be
# created after the main window exists.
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
    """For command output and logs."""
    return ctk.CTkFont(family="DejaVu Sans Mono", size=12)


# ------------------------------------------------------------
# Ready-made widgets
# ------------------------------------------------------------
def card(parent, **kwargs):
    """A rounded panel. Put your content inside it."""
    options = dict(fg_color=PANEL, corner_radius=CARD_RADIUS,
                   border_width=1, border_color=LINE)
    options.update(kwargs)
    return ctk.CTkFrame(parent, **options)


def primary_button(parent, text, command=None, width=110, **kwargs):
    """Main action button (filled purple)."""
    options = dict(text=text, command=command, width=width, height=38,
                   corner_radius=BTN_RADIUS, fg_color=PURPLE,
                   hover_color=PURPLE_HOVER, text_color="#ffffff",
                   font=button_font())
    options.update(kwargs)
    return ctk.CTkButton(parent, **options)


def ghost_button(parent, text, command=None, width=100, **kwargs):
    """Secondary action button (dark with a border)."""
    options = dict(text=text, command=command, width=width, height=38,
                   corner_radius=BTN_RADIUS, fg_color=PANEL_2,
                   hover_color=LINE, text_color=TEXT, border_width=1,
                   border_color=LINE, font=button_font())
    options.update(kwargs)
    return ctk.CTkButton(parent, **options)


def danger_button(parent, text, command=None, width=100, **kwargs):
    """Destructive action button (stop, delete)."""
    options = dict(text=text, command=command, width=width, height=38,
                   corner_radius=BTN_RADIUS, fg_color=DANGER_BG,
                   hover_color="#52243c", text_color=ERROR, border_width=1,
                   border_color="#5a2a40", font=button_font())
    options.update(kwargs)
    return ctk.CTkButton(parent, **options)


def entry(parent, placeholder="", width=200, **kwargs):
    """Text input with the Nexora look."""
    options = dict(width=width, height=38, corner_radius=BTN_RADIUS,
                   fg_color=BG, border_color=LINE, border_width=1,
                   text_color=TEXT, placeholder_text=placeholder,
                   placeholder_text_color=MUTED, font=body_font())
    options.update(kwargs)
    return ctk.CTkEntry(parent, **options)


def page_header(parent, title, subtitle=""):
    """Big title with a small description under it. Returns the frame
    (you pack it yourself)."""
    frame = ctk.CTkFrame(parent, fg_color="transparent")
    ctk.CTkLabel(frame, text=title, text_color=TEXT,
                 font=display_font(), anchor="w").pack(anchor="w")
    if subtitle:
        ctk.CTkLabel(frame, text=subtitle, text_color=MUTED,
                     font=body_font(), anchor="w").pack(anchor="w", pady=(2, 0))
    return frame


class StatCard(ctk.CTkFrame):
    """A small card with a label and a big number, e.g. 'Local images 12'."""

    def __init__(self, master, label, value="-", accent=CYAN):
        super().__init__(master, fg_color=PANEL, corner_radius=CARD_RADIUS,
                         border_width=1, border_color=LINE)
        ctk.CTkFrame(self, width=36, height=4, corner_radius=2,
                     fg_color=accent).pack(anchor="w", padx=18, pady=(16, 0))
        ctk.CTkLabel(self, text=label, text_color=MUTED, font=body_font(),
                     anchor="w").pack(anchor="w", padx=18, pady=(8, 0))
        self._value = ctk.CTkLabel(self, text=str(value), text_color=TEXT,
                                   font=display_font(), anchor="w")
        self._value.pack(anchor="w", padx=18, pady=(0, 14))

    def set(self, value):
        self._value.configure(text=str(value))


# ------------------------------------------------------------
# Tables (ttk.Treeview styled to match the theme)
# ------------------------------------------------------------
_TREE_STYLE = "Nexora.Treeview"


def _style_tables():
    family = tkfont.nametofont("TkDefaultFont").actual("family")
    style = ttk.Style()
    style.theme_use("clam")
    style.layout(_TREE_STYLE, [("Treeview.treearea", {"sticky": "nswe"})])
    style.configure(_TREE_STYLE, background=PANEL, foreground=TEXT,
                    fieldbackground=PANEL, borderwidth=0, relief="flat",
                    rowheight=38, font=(family, 11))
    style.configure(_TREE_STYLE + ".Heading", background=PANEL_2,
                    foreground=MUTED, relief="flat", borderwidth=0,
                    padding=(4, 9), font=(family, 10, "bold"))
    style.map(_TREE_STYLE, background=[("selected", PURPLE)],
              foreground=[("selected", "#ffffff")])
    style.map(_TREE_STYLE + ".Heading", background=[("active", LINE)])


def create_table(parent, columns):
    """Create a themed table with a scrollbar.

    columns: list of (key, title, width) tuples.
    Returns (frame, tree). Pack the frame; fill the tree with fill_table().
    """
    _style_tables()
    frame = ctk.CTkFrame(parent, fg_color=PANEL, corner_radius=12,
                         border_width=1, border_color=LINE)
    tree = ttk.Treeview(frame, columns=[c[0] for c in columns],
                        show="headings", style=_TREE_STYLE,
                        selectmode="browse")
    for key, title, width in columns:
        tree.heading(key, text=title, anchor="w")
        tree.column(key, width=width, minwidth=60, anchor="w")
    tree.tag_configure("odd", background=PANEL)
    tree.tag_configure("even", background=ROW_ALT)
    tree.tag_configure("dim", foreground=MUTED)
    scroll = ctk.CTkScrollbar(frame, command=tree.yview, button_color=LINE,
                              button_hover_color=PURPLE, width=12)
    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True, padx=(2, 0), pady=2)
    scroll.pack(side="right", fill="y", padx=(0, 3), pady=3)
    return frame, tree


def fill_table(tree, rows, dim_if=None):
    """Replace the table content.

    rows: list of lists/tuples of cell values.
    dim_if: optional function(row) -> True to show that row in muted text.
    """
    tree.delete(*tree.get_children())
    for index, row in enumerate(rows):
        tags = ["even" if index % 2 else "odd"]
        if dim_if and dim_if(row):
            tags.append("dim")
        tree.insert("", "end", values=list(row), tags=tags)
