"""Docker Management page.
   Owner: Person 2





Tab "Images": list all local images and search them (Person 2).
Tab "Dockerfile & Build": reserved for Person 1's Create Dockerfile and
Build Image UI (the functions live in Person 1's section of docker_manager.py).
"""

import threading
from tkinter import filedialog

import customtkinter as ctk

import docker_manager
from .image_actions import add_image_actions
import theme

COLUMNS = (
    ("repository", "REPOSITORY", 240),
    ("tag", "TAG", 110),
    ("id", "IMAGE ID", 140),
    ("size", "SIZE", 100),
    ("created", "CREATED", 140),
)


class DockerPage(ctk.CTkFrame):
    """Docker images: list, search local, and build (Person 1's functions)."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        self._busy = False

        theme.page_header(
            self, "Docker Management",
            "Browse and search the Docker images on this machine.",
        ).pack(fill="x", padx=theme.PAGE_PAD, pady=(28, 10))

        self.tabs = ctk.CTkTabview(
            self, fg_color="transparent", border_width=0,
            corner_radius=theme.CARD_RADIUS,
            segmented_button_fg_color=theme.PANEL,
            segmented_button_selected_color=theme.PURPLE,
            segmented_button_selected_hover_color=theme.PURPLE_HOVER,
            segmented_button_unselected_color=theme.PANEL,
            segmented_button_unselected_hover_color=theme.PANEL_2,
            text_color=theme.TEXT,
        )
        self.tabs.pack(fill="both", expand=True, padx=theme.PAGE_PAD - 6, pady=(0, 20))
        self._build_images_tab(self.tabs.add("Images"))
        self._build_build_tab(self.tabs.add("Dockerfile & Build"))

        self.refresh()

    # ----------------------------------------------------------
    # Images tab (Person 2)
    # ----------------------------------------------------------
    def _build_images_tab(self, tab):
        # Summary cards
        stats = ctk.CTkFrame(tab, fg_color="transparent")
        stats.pack(fill="x", pady=(6, 14))
        for column in range(3):
            stats.grid_columnconfigure(column, weight=1, uniform="stats")
        self.stat_total = theme.StatCard(stats, "Local images", "-", theme.CYAN)
        self.stat_repos = theme.StatCard(stats, "Repositories", "-", theme.PURPLE)
        self.stat_shown = theme.StatCard(stats, "Showing now", "-", theme.SUCCESS)
        self.stat_total.grid(row=0, column=0, sticky="ew", padx=(0, 7))
        self.stat_repos.grid(row=0, column=1, sticky="ew", padx=7)
        self.stat_shown.grid(row=0, column=2, sticky="ew", padx=(7, 0))

        # Search + table card
        box = theme.card(tab)
        box.pack(fill="both", expand=True)

        bar = ctk.CTkFrame(box, fg_color="transparent")
        bar.pack(fill="x", padx=18, pady=(18, 6))
        self.search_entry = theme.entry(
            bar, "Search by name or name:tag, e.g. nginx or nginx:latest")
        self.search_entry.pack(side="left", fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda _e: self.search())
        theme.primary_button(bar, "Search", self.search, width=96).pack(
            side="left", padx=(10, 0))
        theme.ghost_button(bar, "Show all", self.show_all, width=96).pack(
            side="left", padx=(8, 0))
        theme.ghost_button(bar, "Refresh", self.refresh, width=96).pack(
            side="left", padx=(8, 0))

        self.status = ctk.CTkLabel(box, text="", text_color=theme.MUTED,
                                   font=theme.body_font(), anchor="w")
        self.status.pack(fill="x", padx=22, pady=(0, 8))

        add_image_actions(self, box)
        table_frame, self.tree = theme.create_table(box, COLUMNS)
        table_frame.pack(fill="both", expand=True, padx=18, pady=(0, 18))

        # Message shown over the table when there is nothing to list
        self.empty = ctk.CTkLabel(table_frame, text="", text_color=theme.MUTED,
                                  font=theme.body_font(), wraplength=520,
                                  justify="center", fg_color=theme.PANEL)

    # ----------------------------------------------------------
    # Actions
    # ----------------------------------------------------------
    def refresh(self):
        """Reload and show every local image."""
        self._run(docker_manager.list_images, "all")

    def show_all(self):
        self.search_entry.delete(0, "end")
        self.refresh()

    def search(self):
        """Search local images by name/tag typed in the box."""
        query = self.search_entry.get().strip()
        if not query:
            self._set_status("Please type an image name or tag to search for.",
                             theme.WARNING)
            return
        self._run(lambda: docker_manager.search_local_image(query), "search", query)

    def _run(self, work, mode, query=""):
        """Run a Docker call in a thread so the window never freezes."""
        if self._busy:
            return
        self._busy = True
        self._set_status("Loading...", theme.MUTED)

        def task():
            try:
                outcome = (work(), None)
            except (docker_manager.DockerError, ValueError) as e:
                outcome = (None, str(e))
            except Exception as e:  # never let a thread die silently
                outcome = (None, f"Unexpected error: {e}")
            try:
                self.after(0, lambda: self._done(outcome, mode, query))
            except RuntimeError:  # window closed meanwhile
                pass

        threading.Thread(target=task, daemon=True).start()

    def _done(self, outcome, mode, query):
        self._busy = False
        images, error = outcome

        if error:
            self._show(
                [], error, theme.ERROR)
            self._set_status("● Could not load the images.", theme.ERROR)
            self._set_stats(total="-", repos="-", shown="-")
            return

        count = len(images)
        if mode == "all":
            self._set_stats(total=count,
                            repos=len({i["repository"] for i in images}),
                            shown=count)
            self._show(images, "No local images yet.\nPull or build one first.",
                       theme.MUTED)
            self._set_status(f"● {count} local image(s)", theme.SUCCESS)
        else:
            self.stat_shown.set(count)
            self._show(images, f"No local image matches '{query}'.", theme.WARNING)
            if count:
                self._set_status(f"● Found {count} image(s) matching '{query}'",
                                 theme.SUCCESS)
            else:
                self._set_status(f"● No match for '{query}'", theme.WARNING)

    def _show(self, images, empty_message, empty_color):
        theme.fill_table(
            self.tree,
            [[i[key] for key, _, _ in COLUMNS] for i in images],
            dim_if=lambda row: row[0] == "<none>",
        )
        if images:
            self.empty.place_forget()
        else:
            self.empty.configure(text=empty_message, text_color=empty_color)
            self.empty.place(relx=0.5, rely=0.5, anchor="center")

    def _set_stats(self, total, repos, shown):
        self.stat_total.set(total)
        self.stat_repos.set(repos)
        self.stat_shown.set(shown)

    def _set_status(self, text, color):
        self.status.configure(text=text, text_color=color)

    # ----------------------------------------------------------
    # Dockerfile & Build tab (UI here, functions in docker_manager.py)
    # ----------------------------------------------------------
    def _build_build_tab(self, tab):
        container = ctk.CTkScrollableFrame(
            tab, fg_color="transparent", scrollbar_button_color=theme.LINE,
        )
        container.pack(fill="both", expand=True, pady=(6, 0))

        # --- Create Dockerfile card ---
        box = theme.card(container)
        box.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(box, text="Create Dockerfile", text_color=theme.TEXT,
                     font=theme.heading_font()).pack(anchor="w", padx=22, pady=(20, 4))
        ctk.CTkLabel(box, text="Configure your image before building it.",
                     text_color=theme.MUTED, font=theme.body_font()
                     ).pack(anchor="w", padx=22, pady=(0, 16))

        ctk.CTkLabel(box, text="Project Folder", text_color=theme.TEXT,
                     font=theme.body_font()).pack(anchor="w", padx=22)
        folder_row = ctk.CTkFrame(box, fg_color="transparent")
        folder_row.pack(fill="x", padx=22, pady=(5, 12))
        self.build_folder = theme.entry(folder_row, "Example: /home/user/projects/myapp")
        self.build_folder.pack(side="left", fill="x", expand=True)
        self.folder_button = theme.ghost_button(
            folder_row, "Browse", self._browse_build_folder, width=100)
        self.folder_button.pack(side="left", padx=(8, 0))

        self._build_field(box, "Base Image", "base_image", "Example: python:3.12")
        self._build_field(box, "Working Directory", "workdir", "Example: /app")
        self._build_field(box, "Run Commands (one command per line)", "run_commands",
                          "Example:\npip install -r requirements.txt")
        self._build_field(box, "Expose Port (optional)", "expose_port", "Example: 8000")
        self._build_field(box, "Start Command (one argument per line)", "start_command",
                          "Example:\npython\napp.py")

        self.copy_files_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            box, text="Copy project files into the image (COPY . .)",
            variable=self.copy_files_var, text_color=theme.TEXT,
            fg_color=theme.PURPLE, hover_color=theme.PURPLE_HOVER,
            font=theme.body_font(),
        ).pack(anchor="w", padx=22, pady=(8, 5))

        self.overwrite_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            box, text="Overwrite an existing Dockerfile",
            variable=self.overwrite_var, text_color=theme.TEXT,
            fg_color=theme.PURPLE, hover_color=theme.PURPLE_HOVER,
            font=theme.body_font(),
        ).pack(anchor="w", padx=22, pady=(5, 18))

        self.create_button = theme.primary_button(
            box, "Create Dockerfile", self._create_dockerfile, width=180)
        self.create_button.pack(anchor="w", padx=22, pady=(0, 20))

        # --- Build image card ---
        build_box = theme.card(container)
        build_box.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(build_box, text="Build Docker Image", text_color=theme.TEXT,
                     font=theme.heading_font()).pack(anchor="w", padx=22, pady=(20, 12))
        self._build_field(build_box, "Image Tag", "image_tag", "Example: my-app:1.0")
        self.build_button = theme.primary_button(
            build_box, "Build Image", self._build_image, width=160)
        self.build_button.pack(anchor="w", padx=22, pady=(5, 20))

        # --- Output card ---
        output_box = theme.card(container)
        output_box.pack(fill="both", expand=True)

        ctk.CTkLabel(output_box, text="Operation Output", text_color=theme.TEXT,
                     font=theme.heading_font()).pack(anchor="w", padx=22, pady=(18, 8))
        self.build_output = ctk.CTkTextbox(
            output_box, height=180, fg_color=theme.BG, text_color=theme.TEXT,
            border_color=theme.LINE, border_width=1, corner_radius=10,
            font=theme.mono_font(), wrap="word",
        )
        self.build_output.pack(fill="both", expand=True, padx=22, pady=(0, 20))
        self.build_output.configure(state="disabled")

    def _build_field(self, parent, label, attribute, placeholder):
        """Add a label + input to a card and save the input as self.<attribute>."""
        ctk.CTkLabel(parent, text=label, text_color=theme.TEXT,
                     font=theme.body_font()).pack(anchor="w", padx=22, pady=(8, 3))

        if attribute in ("run_commands", "start_command"):
            field = ctk.CTkTextbox(
                parent, height=75, fg_color=theme.BG, text_color=theme.TEXT,
                border_color=theme.LINE, border_width=1, corner_radius=10,
                font=theme.body_font(),
            )
            field.pack(fill="x", padx=22, pady=(0, 3))
            ctk.CTkLabel(parent, text=placeholder.replace("\n", "  →  "),
                         text_color=theme.MUTED, font=theme.small_font()
                         ).pack(anchor="w", padx=24, pady=(0, 5))
        else:
            field = theme.entry(parent, placeholder)
            field.pack(fill="x", padx=22, pady=(0, 7))

        setattr(self, attribute, field)

    # ----------------------------------------------------------
    # Build tab: helpers
    # ----------------------------------------------------------
    def _show_build_output(self, text):
        """Replace the text in the Operation Output box."""
        self.build_output.configure(state="normal")
        self.build_output.delete("1.0", "end")
        self.build_output.insert("1.0", text)
        self.build_output.configure(state="disabled")

    def _set_build_busy(self, busy):
        """Disable the buttons while Docker is working."""
        state = "disabled" if busy else "normal"
        for button in (self.folder_button, self.create_button, self.build_button):
            button.configure(state=state)

    def _browse_build_folder(self):
        folder = filedialog.askdirectory(title="Select Project Folder")
        if folder:
            self.build_folder.delete(0, "end")
            self.build_folder.insert(0, folder)

    def _run_build_task(self, work, on_done):
        """Run work() in a thread. It must return (success, message)."""
        def task():
            try:
                result = work()
            except Exception as error:  # never let a thread die silently
                result = (False, str(error))
            try:
                self.after(0, lambda: on_done(result))
            except RuntimeError:  # window closed meanwhile
                pass

        threading.Thread(target=task, daemon=True).start()

    # ----------------------------------------------------------
    # Build tab: Create Dockerfile
    # ----------------------------------------------------------
    def _create_dockerfile(self):
        folder = self.build_folder.get().strip()
        base_image = self.base_image.get().strip()
        workdir = self.workdir.get().strip()
        run_text = self.run_commands.get("1.0", "end").strip()
        port_text = self.expose_port.get().strip()
        command_text = self.start_command.get("1.0", "end").strip()

        if not folder:
            self._show_build_output("Error: Please select a project folder.")
            return
        if not base_image:
            self._show_build_output("Error: Base Image is required.")
            return

        run_commands = [line.strip() for line in run_text.splitlines()
                        if line.strip()] or None
        start_command = [line.strip() for line in command_text.splitlines()
                         if line.strip()] or None

        if port_text:
            if not port_text.isdigit():
                self._show_build_output("Error: Expose Port must be a number.")
                return
            expose_port = int(port_text)
        else:
            expose_port = None

        copy_files = self.copy_files_var.get()
        overwrite = self.overwrite_var.get()

        self._set_build_busy(True)
        self._show_build_output("Creating Dockerfile...")
        self._run_build_task(
            lambda: docker_manager.create_dockerfile(
                folder=folder,
                base_image=base_image,
                run_commands=run_commands,
                workdir=workdir or None,
                copy_files=copy_files,
                expose_port=expose_port,
                start_command=start_command,
                overwrite=overwrite,
            ),
            self._dockerfile_done,
        )

    def _dockerfile_done(self, result):
        self._set_build_busy(False)
        success, message = result
        if success:
            self._show_build_output(f"Dockerfile created successfully!\n\n{message}")
        else:
            self._show_build_output(f"Could not create Dockerfile:\n\n{message}")

    # ----------------------------------------------------------
    # Build tab: Build Image
    # ----------------------------------------------------------
    def _build_image(self):
        folder = self.build_folder.get().strip()
        tag = self.image_tag.get().strip()

        if not folder:
            self._show_build_output("Error: Please select a project folder.")
            return
        if not tag:
            self._show_build_output("Error: Please enter an Image Tag.")
            return

        self._set_build_busy(True)
        self._show_build_output("Building Docker image...\nPlease wait.")
        self._run_build_task(
            lambda: docker_manager.build_image(folder, tag),
            self._build_done,
        )

    def _build_done(self, result):
        self._set_build_busy(False)
        success, message = result
        if success:
            self._show_build_output(f"Image built successfully!\n\n{message}")
        else:
            self._show_build_output(f"Build failed:\n\n{message}")
