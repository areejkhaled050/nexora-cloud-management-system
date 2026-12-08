"""Containers page.

Owner: Person 3
Status: placeholder. Person 3 replaces this with the real page.
"""

import customtkinter as ctk

import theme


class ContainersPage(ctk.CTkFrame):
    """Running containers: list and stop."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        ctk.CTkLabel(self, text="Containers", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 6))
        ctk.CTkLabel(self, text="Owner: Person 3 (coming soon)", text_color=theme.MUTED,
                     font=theme.body_font()).pack(anchor="w", padx=30)
