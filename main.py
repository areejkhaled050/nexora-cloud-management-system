"""Nexora Cloud Management System: application entry point.

Run with:  python main.py

This file only builds the window and the sidebar. Each page lives in its
own file in pages/, so team members do not need to edit this file.
"""



import customtkinter as ctk

import theme
import restyle
from pages.about_page import AboutPage
from pages.monitor_page import MonitorPage
from pages import ContainersPage, DockerHubPage, DockerPage, OverviewPage, VMsPage

# Sidebar order: (button label, icon, page class)
PAGES = [
    ("Overview", "◈", OverviewPage),
    ("Virtual Machines", "▣", VMsPage),
    ("Docker Management", "◧", DockerPage),
    ("Containers", "▦", ContainersPage),
    ("DockerHub", "☁", DockerHubPage),
    ("Monitoring", "◉", MonitorPage),
    ("About", "ⓘ", AboutPage),
]


class App(ctk.CTk):
    """Main window: floating sidebar on the left, active page on the right."""

    def __init__(self):
        super().__init__(fg_color=theme.BG)
        self.withdraw()  # build off screen so nothing flickers
        self.current = None
        self.title("Nexora Cloud Management System")
        self.geometry("1180x740")
        self.minsize(980, 620)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_pages()
        self.show_page("Overview")
        self.update_idletasks()
        self.after(50, self.deiconify)

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(self, fg_color=theme.PANEL, corner_radius=24,
                               width=240, border_width=1, border_color=theme.LINE)
        sidebar.grid(row=0, column=0, sticky="ns", padx=(16, 0), pady=16)
        sidebar.grid_propagate(False)
        sidebar.pack_propagate(False)

        # Logo
        logo = ctk.CTkFrame(sidebar, fg_color="transparent")
        logo.pack(fill="x", padx=20, pady=(24, 24))
        badge = ctk.CTkFrame(logo, width=44, height=44, corner_radius=14,
                             fg_color=theme.PURPLE)
        badge.pack(side="left")
        badge.pack_propagate(False)
        ctk.CTkLabel(badge, text="N", text_color="#ffffff",
                     font=ctk.CTkFont(size=22, weight="bold")).pack(expand=True)
        names = ctk.CTkFrame(logo, fg_color="transparent")
        names.pack(side="left", padx=(12, 0))
        ctk.CTkLabel(names, text="Nexora", text_color=theme.TEXT,
                     font=theme.heading_font(), anchor="w").pack(anchor="w")
        ctk.CTkLabel(names, text="Cloud Management", text_color=theme.MUTED,
                     font=theme.small_font(), anchor="w").pack(anchor="w")

        ctk.CTkLabel(sidebar, text="MENU", text_color=theme.MUTED,
                     font=theme.small_font(), anchor="w").pack(
                         fill="x", padx=26, pady=(0, 6))

        self.nav_buttons = {}
        for name, icon, _ in PAGES:
            button = ctk.CTkButton(
                sidebar, text=f"{icon}   {name}", anchor="w", height=44,
                corner_radius=14, fg_color="transparent",
                hover_color=theme.PANEL_2, text_color=theme.MUTED,
                font=theme.button_font(),
                command=lambda n=name: self.show_page(n),
            )
            button.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[name] = button

        # Footer
        footer = ctk.CTkFrame(sidebar, fg_color=theme.PANEL_2, corner_radius=16)
        footer.pack(side="bottom", fill="x", padx=14, pady=16)
        ctk.CTkLabel(footer, text="●  QEMU  +  Docker", text_color=theme.CYAN,
                     font=theme.button_font(), anchor="w").pack(
                         anchor="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(footer, text="Cloud Computing and Networking",
                     text_color=theme.MUTED, font=theme.small_font(),
                     anchor="w").pack(anchor="w", padx=16, pady=(0, 12))

    def _build_pages(self):
        container = ctk.CTkFrame(self, fg_color=theme.BG, corner_radius=0)
        container.grid(row=0, column=1, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(0, weight=1)

        self.pages = {}
        for name, _, page_class in PAGES:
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
                button.configure(fg_color=theme.PURPLE, text_color="#ffffff",
                                 hover_color=theme.PURPLE_HOVER)
            else:
                button.configure(fg_color="transparent", text_color=theme.MUTED,
                                 hover_color=theme.PANEL_2)


def main():
    theme.apply_theme()
    restyle.apply()
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
