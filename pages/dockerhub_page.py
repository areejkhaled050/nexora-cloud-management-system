"""DockerHub and Overview pages.

Owner: Person 4
Status: placeholders. Person 4 replaces these with the real pages.
"""

import customtkinter as ctk

import theme


class OverviewPage(ctk.CTkFrame):
    """Home page: summary of VMs, images and containers."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        ctk.CTkLabel(self, text="Overview", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 6))
        ctk.CTkLabel(self, text="Owner: Person 4 (coming soon)", text_color=theme.MUTED,
                     font=theme.body_font()).pack(anchor="w", padx=30)


class DockerHubPage(ctk.CTkFrame):
    """Search DockerHub and pull images."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        ctk.CTkLabel(self, text="DockerHub", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 6))
        ctk.CTkLabel(self, text="Owner: Person 4 (coming soon)", text_color=theme.MUTED,
                     font=theme.body_font()).pack(anchor="w", padx=30)
