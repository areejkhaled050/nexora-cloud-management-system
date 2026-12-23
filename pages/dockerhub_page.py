"""DockerHub and Overview pages.

Owner: Person 4
"""

import threading
import tkinter

import customtkinter as ctk

import theme
from docker_manager import (
    count_local_images,
    count_running_containers,
    pull_image,
    search_dockerhub,
)
from vm_manager import count_vms


class OverviewPage(ctk.CTkFrame):
    """Home page: summary of VMs, images and containers."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        self._loading = False

        ctk.CTkLabel(self, text="Overview", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 2))
        ctk.CTkLabel(self, text="A quick look at your virtual machines and Docker.",
                     text_color=theme.MUTED, font=theme.body_font()
                     ).pack(anchor="w", padx=30, pady=(0, 14))

        # Three summary cards side by side
        cards = ctk.CTkFrame(self, fg_color="transparent")
        cards.pack(fill="x", padx=30)
        for column in range(3):
            cards.grid_columnconfigure(column, weight=1, uniform="cards")

        self.vm_value = self._make_card(
            cards, 0, "Virtual Machines", "VM disks created", theme.CYAN)
        self.image_value = self._make_card(
            cards, 1, "Docker Images", "stored on this machine", theme.PURPLE)
        self.container_value = self._make_card(
            cards, 2, "Running Containers", "running right now", theme.SUCCESS)

        # Refresh button and status line
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30, pady=(18, 0))
        self.refresh_button = ctk.CTkButton(
            bar, text="Refresh", width=110, height=36, command=self.refresh,
            fg_color=theme.PURPLE, hover_color=theme.PURPLE_HOVER,
            text_color=theme.BG, font=theme.body_font())
        self.refresh_button.pack(side="left")
        self.status = ctk.CTkLabel(bar, text="", text_color=theme.MUTED,
                                   font=theme.body_font(), anchor="w")
        self.status.pack(side="left", padx=14)

        # Load the numbers once the window is running
        self.after(300, self.refresh)

    def _make_card(self, parent, column, title, subtitle, color):
        """Build one summary card and return the label that holds its number."""
        card = ctk.CTkFrame(parent, fg_color=theme.PANEL, border_color=theme.LINE,
                            border_width=1, corner_radius=10)
        card.grid(row=0, column=column, sticky="nsew", padx=6)
        ctk.CTkLabel(card, text=title, text_color=theme.MUTED,
                     font=theme.heading_font()).pack(anchor="w", padx=18, pady=(16, 0))
        value = ctk.CTkLabel(card, text="...", text_color=color,
                             font=ctk.CTkFont(size=44, weight="bold"))
        value.pack(anchor="w", padx=18)
        ctk.CTkLabel(card, text=subtitle, text_color=theme.MUTED,
                     font=theme.body_font()).pack(anchor="w", padx=18, pady=(0, 16))
        return value

    def refresh(self):
        """Count everything in the background, then update the cards."""
        if self._loading:
            return
        self._loading = True
        self.refresh_button.configure(state="disabled")
        self.status.configure(text="Updating...", text_color=theme.MUTED)

        def task():
            results = (count_vms(), count_local_images(), count_running_containers())
            self.after(0, lambda: self._show(results))
        threading.Thread(target=task, daemon=True).start()

    def _show(self, results):
        self._loading = False
        self.refresh_button.configure(state="normal")
        labels = (self.vm_value, self.image_value, self.container_value)
        errors = []
        for label, result in zip(labels, results):
            if result["success"]:
                label.configure(text=str(result["count"]))
            else:
                label.configure(text="-")
                errors.append(result["error"])
        if errors:
            self.status.configure(text=errors[0], text_color=theme.ERROR)
        else:
            self.status.configure(text="Up to date.", text_color=theme.SUCCESS)

class DockerHubPage(ctk.CTkFrame):
    """Search DockerHub and pull images."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        self._pulling = False

        ctk.CTkLabel(self, text="DockerHub", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 2))
        ctk.CTkLabel(self, text="Search for images on DockerHub and pull them to this machine.",
                     text_color=theme.MUTED, font=theme.body_font()
                     ).pack(anchor="w", padx=30, pady=(0, 14))

        # Search bar: text box + button
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=30)
        bar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            bar, placeholder_text="Search DockerHub (for example: ubuntu)",
            fg_color=theme.PANEL, border_color=theme.LINE, text_color=theme.TEXT,
            font=theme.body_font(), height=36)
        self.search_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.search_entry.bind("<Return>", lambda event: self.start_search())

        self.search_button = ctk.CTkButton(
            bar, text="Search", width=100, height=36, command=self.start_search,
            fg_color=theme.PURPLE, hover_color=theme.PURPLE_HOVER,
            text_color=theme.BG, font=theme.body_font())
        self.search_button.grid(row=0, column=1)

        # Status line: tells the user what is happening
        self.status = ctk.CTkLabel(self, text="", text_color=theme.MUTED,
                                   font=theme.body_font(), anchor="w")
        self.status.pack(fill="x", padx=30, pady=(10, 6))

        # Scrollable list of results
        self.results = ctk.CTkScrollableFrame(
            self, fg_color=theme.PANEL, border_color=theme.LINE, border_width=1)
        self.results.pack(fill="both", expand=True, padx=30, pady=(0, 30))

    # ---------- helpers ----------

    def _set_status(self, text, color):
        self.status.configure(text=text, text_color=color)

    def _run_in_background(self, work, when_done):
        """Run slow work in a thread so the window never freezes."""
        def task():
            result = work()
            self.after(0, lambda: when_done(result))
        threading.Thread(target=task, daemon=True).start()

    def _clear_results(self):
        for widget in self.results.winfo_children():
            widget.destroy()

    # ---------- search ----------

    def start_search(self):
        query = self.search_entry.get()
        self._set_status("Searching DockerHub...", theme.MUTED)
        self.search_button.configure(state="disabled")
        self._run_in_background(lambda: search_dockerhub(query, 15), self._show_results)

    def _show_results(self, result):
        self.search_button.configure(state="normal")
        self._clear_results()
        if not result["success"]:
            self._set_status(result["error"], theme.ERROR)
            return
        images = result["images"]
        if not images:
            self._set_status("No images found.", theme.WARNING)
            return
        for image in images:
            self._add_row(image)
        self._set_status(f"Found {len(images)} images.", theme.SUCCESS)

    def _add_row(self, image):
        row = ctk.CTkFrame(self.results, fg_color=theme.BG, corner_radius=8)
        row.pack(fill="x", padx=8, pady=4)
        row.grid_columnconfigure(0, weight=1)

        title = image["name"]
        if image["official"] == "true":
            title += "   (official)"
        ctk.CTkLabel(row, text=title, text_color=theme.CYAN, anchor="w",
                     font=theme.heading_font()
                     ).grid(row=0, column=0, sticky="w", padx=12, pady=(8, 0))

        description = image["description"] or "No description."
        ctk.CTkLabel(row, text=f"{description}   |   Stars: {image['stars']}",
                     text_color=theme.MUTED, font=theme.body_font(), anchor="w",
                     justify="left", wraplength=520
                     ).grid(row=1, column=0, sticky="w", padx=12, pady=(0, 8))

        button = ctk.CTkButton(
            row, text="Pull", width=90, fg_color=theme.PURPLE,
            hover_color=theme.PURPLE_HOVER, text_color=theme.BG,
            font=theme.body_font())
        button.configure(command=lambda n=image["name"], b=button: self.start_pull(n, b))
        button.grid(row=0, column=1, rowspan=2, padx=12)

    # ---------- pull ----------

    def start_pull(self, name, button):
        if self._pulling:
            self._set_status("Please wait: another pull is still running.", theme.WARNING)
            return
        self._pulling = True
        button.configure(state="disabled", text="Pulling...")
        self._set_status(f"Pulling '{name}'. This can take a few minutes...", theme.MUTED)
        self._run_in_background(
            lambda: pull_image(name),
            lambda result: self._pull_finished(result, button))

    def _pull_finished(self, result, button):
        self._pulling = False
        try:
            if result["success"]:
                button.configure(state="normal", text="Pulled")
            else:
                button.configure(state="normal", text="Pull")
        except tkinter.TclError:
            pass  # the list was refreshed while pulling, so the button is gone
        if result["success"]:
            self._set_status(result["message"], theme.SUCCESS)
        else:
            self._set_status(result["error"], theme.ERROR)
