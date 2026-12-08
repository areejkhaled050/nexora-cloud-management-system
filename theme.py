"""Shared Nexora theme: colours and fonts used by every GUI page.

Import this module instead of typing colour codes in your page, so all
pages look the same:

    import theme
    label = ctk.CTkLabel(self, text="Hi", text_color=theme.CYAN,
                         font=theme.heading_font())
"""

import customtkinter as ctk

# Colours: dark navy with cyan and purple accents
BG = "#0b1530"            # window background
PANEL = "#13214a"         # sidebar, cards and frames
LINE = "#26396f"          # borders and separators
TEXT = "#e8eefc"          # main text
MUTED = "#9fb0d6"         # secondary text
CYAN = "#22d3ee"          # primary accent
PURPLE = "#a78bfa"        # secondary accent (buttons)
PURPLE_HOVER = "#8b5cf6"  # button hover
SUCCESS = "#4ade80"       # success messages
WARNING = "#fbbf24"       # warnings
ERROR = "#f87171"         # error messages


def apply_theme():
    """Set the global CustomTkinter appearance. Called once in main.py."""
    ctk.set_appearance_mode("dark")


# Fonts. These are functions because CustomTkinter fonts can only be
# created after the main window exists.
def title_font():
    return ctk.CTkFont(size=24, weight="bold")


def heading_font():
    return ctk.CTkFont(size=16, weight="bold")


def body_font():
    return ctk.CTkFont(size=13)


def mono_font():
    """For command output and logs."""
    return ctk.CTkFont(family="DejaVu Sans Mono", size=12)
