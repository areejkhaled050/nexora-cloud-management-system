"""Virtual Machines page.

Owner: Person 1
Status: placeholder (the real page is built in Person 1's Step 4).
"""

import customtkinter as ctk

import theme


class VMsPage(ctk.CTkFrame):
    """Create virtual machines from the GUI."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        ctk.CTkLabel(self, text="Virtual Machines", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 6))
        ctk.CTkLabel(self, text="Owner: Person 1 (coming soon)", text_color=theme.MUTED,
                     font=theme.body_font()).pack(anchor="w", padx=30)
