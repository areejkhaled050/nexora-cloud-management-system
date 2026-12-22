"""Nexora Cloud Management System: application entry point.

Run with:  python main.py

This file only builds the window and the sidebar. Each page lives in its
own file in pages/, so team members do not need to edit this file.
"""

import customtkinter as ctk

import theme
from pages import ContainersPage, DockerHubPage, DockerPage, OverviewPage, VMsPage

# Sidebar order: (button label, page class)
PAGES = [
    ("Overview", OverviewPage),
    ("Virtual Machines", VMsPage),
    ("Docker Management", DockerPage),
    ("Containers", ContainersPage),
    ("DockerHub", DockerHubPage),
]


class App(ctk.CTk):
    """Main window: sidebar navigation on the left, active page on the right."""

    def __init__(self):
        super().__init__(fg_color=theme.BG)
        self.withdraw()  # build off screen so nothing flickers
        self.current = None
        self.title("Nexora Cloud Management System")
        self.geometry("1100x680")
        self.minsize(900, 560)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_pages()
        self.show_page("Overview")
        self.update_idletasks()
        self.after(50, self.deiconify)

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, fg_color=theme.PANEL, corner_radius=0, width=220)
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)

        ctk.CTkLabel(sidebar, text="Nexora", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=20, pady=(24, 0))
        ctk.CTkLabel(sidebar, text="Cloud Management System", text_color=theme.MUTED,
                     font=theme.body_font()).pack(anchor="w", padx=20, pady=(0, 20))

        self.nav_buttons = {}
        for name, _ in PAGES:
            button = ctk.CTkButton(
                sidebar, text=name, anchor="w", height=36, corner_radius=8,
                fg_color="transparent", hover_color=theme.LINE, text_color=theme.TEXT,
                font=theme.body_font(), command=lambda n=name: self.show_page(n),
            )
            button.pack(fill="x", padx=12, pady=3)
            self.nav_buttons[name] = button

    def _build_pages(self):
        container = ctk.CTkFrame(self, fg_color=theme.BG, corner_radius=0)
        container.grid(row=0, column=1, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        self.pages = {}
        for name, page_class in PAGES:
            page = page_class(container)
            page.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = page

    def show_page(self, name):
        """Bring a page to the front and highlight its sidebar button."""
        if name == self.current:
            return
        self.current = name
        self.pages[name].tkraise()
        getattr(self.pages[name], "on_show", lambda: None)()
        for button_name, button in self.nav_buttons.items():
            if button_name == name:
                button.configure(fg_color=theme.PURPLE, text_color=theme.BG,
                                 hover_color=theme.PURPLE_HOVER)
            else:
                button.configure(fg_color="transparent", text_color=theme.TEXT,
                                 hover_color=theme.LINE)


def main():
    theme.apply_theme()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
