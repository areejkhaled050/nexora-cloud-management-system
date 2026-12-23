"""Shared widgets for the new pages."""
import threading
import customtkinter as ctk
import theme


def color(value):
    """Canvas needs one color string, not a (light, dark) pair."""
    return value[0] if isinstance(value, (tuple, list)) else value


def header(page, title, subtitle):
    ctk.CTkLabel(page, text=title, text_color=theme.TEXT,
                 font=ctk.CTkFont(size=30, weight="bold")).pack(anchor="w", padx=28, pady=(20, 0))
    ctk.CTkLabel(page, text=subtitle, text_color=theme.MUTED,
                 font=ctk.CTkFont(size=15)).pack(anchor="w", padx=28, pady=(0, 12))


def card(parent):
    return ctk.CTkFrame(parent, fg_color=theme.PANEL, corner_radius=20,
                        border_width=1, border_color=theme.LINE)


def button(parent, text, command):
    return ctk.CTkButton(parent, text=text, command=command, height=38, corner_radius=12,
                         fg_color=theme.PURPLE, hover_color=theme.PURPLE_HOVER,
                         text_color="#ffffff", font=theme.button_font())


def in_background(widget, work, done):
    """Run work() in a thread, then done(result) on the GUI thread."""
    box = []

    def run():
        try:
            box.append(work())
        except Exception as error:  # show any failure in the window
            box.append((False, str(error)))

    thread = threading.Thread(target=run, daemon=True)
    thread.start()

    def poll():
        if thread.is_alive():
            widget.after(150, poll)
        else:
            done(box[0])

    poll()
