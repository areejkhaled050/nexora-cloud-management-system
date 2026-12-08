"""Docker Management page.

Owner: Person 2
Status: placeholder. Person 2 replaces this with the real page.
"""

import customtkinter as ctk

import theme


class DockerPage(ctk.CTkFrame):
    """Docker images: list, search local, and build (Person 1's functions)."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        ctk.CTkLabel(self, text="Docker Management", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 6))
        ctk.CTkLabel(self, text="Owner: Person 2 (coming soon)", text_color=theme.MUTED,
                     font=theme.body_font()).pack(anchor="w", padx=30)
