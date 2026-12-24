"""About page."""
import customtkinter as ctk

import theme
from .ui import card, header

SECTIONS = [
    ("What is Nexora?", "A desktop app that manages QEMU virtual machines and Docker "
     "from one window. Built for the Cloud Computing and Networking course."),
    ("Virtual machines", "Create a VM from a form or a JSON file, then open, stop or delete it. "
     "QEMU runs in software emulation (no KVM)."),
    ("Docker", "Create Dockerfiles, build images, search local images, manage containers, "
     "and search and pull from DockerHub."),
    ("Monitoring and alerts", "Live CPU, RAM, disk and network charts. Warns when CPU, RAM or "
     "disk reaches 90% or a container stops."),
    ("Built with", "Python, CustomTkinter, psutil, QEMU and Docker."),
]


class AboutPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG, corner_radius=0)
        header(self, "About", "Everything about the program.")
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 16))
        for title, text in SECTIONS:
            box = card(body)
            box.pack(fill="x", padx=6, pady=6)
            ctk.CTkLabel(box, text=title, text_color=theme.TEXT,
                         font=theme.heading_font()).pack(anchor="w", padx=20, pady=(12, 2))
            ctk.CTkLabel(box, text=text, text_color=theme.MUTED, font=ctk.CTkFont(size=14),
                         justify="left", wraplength=680).pack(anchor="w", padx=20, pady=(0, 14))
