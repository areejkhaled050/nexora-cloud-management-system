"""Containers page.
 
Owner: Person 3
"""
 
import threading
import tkinter as tk
from tkinter import messagebox
 
import customtkinter as ctk
 
import docker_manager as dm
import theme
 
# (title, minimum width, stretch)
COLUMNS = (("CONTAINER ID", 115, 1), ("NAME", 150, 2), ("IMAGE", 125, 2),
           ("STATUS", 90, 1), ("PORTS", 80, 1), ("CREATED", 105, 1),
           ("ACTIONS", 118, 0))
 
 
def columns(frame):
    for i, (_, width, weight) in enumerate(COLUMNS):
        frame.grid_columnconfigure(i, minsize=width, weight=width, uniform="col")
 
 
def label(parent, text, color=theme.TEXT, font=None, **kwargs):
    return ctk.CTkLabel(parent, text=text, text_color=color, anchor="w",
                        font=font or theme.body_font(), **kwargs)
 
 
class ContainersPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        self.containers = []
        self.selected = None
        self._busy = False
        self._refresh_pending = False
        self._search_job = None
        self._log_request = 0
        self._destroyed = False
        self._row_frames = {}
        self._row_widgets = {}
        self._has_loaded_once = False
        pad = theme.PAGE_PAD
 
        label(self, "Containers", theme.TEXT, theme.display_font()).pack(
            anchor="w", padx=pad, pady=(20, 0))
        self.status = label(self, "", theme.MUTED)
        self.status.pack(fill="x", padx=pad)
 
        # Summary cards
        stats = ctk.CTkFrame(self, fg_color="transparent")
        stats.pack(fill="x", padx=pad, pady=(6, 10))
        self.stats = []
        for i, (title, icon, color) in enumerate((
                ("Total Containers", "▣", theme.CYAN),
                ("Running", "▶", theme.SUCCESS),
                ("Stopped", "■", theme.ERROR))):
            stats.grid_columnconfigure(i, weight=1, uniform="stat")
            box = theme.card(stats)
            box.grid(row=0, column=i, sticky="ew", padx=6)
            label(box, icon, color, theme.title_font(), width=52, height=52,
                  fg_color=theme.PANEL_2, corner_radius=12).pack(
                      side="left", padx=16, pady=10)
            text = ctk.CTkFrame(box, fg_color="transparent")
            text.pack(side="left", pady=8)
            label(text, title).pack(anchor="w")
            value = label(text, "-", color, theme.title_font())
            value.pack(anchor="w")
            self.stats.append(value)
 
        # Toolbar
        bar = ctk.CTkFrame(self, fg_color="transparent")
        bar.pack(fill="x", padx=pad, pady=(0, 10))
        theme.primary_button(bar, "+  Run Container", self.run_new, 140).pack(side="left")
        theme.ghost_button(bar, "⤓  Pull Image", lambda: self.winfo_toplevel()
                           .show_page("DockerHub"), 120).pack(side="left", padx=10)
        theme.ghost_button(bar, "⟳  Refresh", self.refresh).pack(side="left")
        self.search = theme.entry(bar, "Search by name, image, or ID...", 270)
        self.search.pack(side="right")
        self.search.bind("<KeyRelease>", self._schedule_search)
 
        # Details and logs (packed first so they keep their height)
        bottom = ctk.CTkFrame(self, fg_color="transparent")
        bottom.pack(side="bottom", fill="x", padx=pad, pady=(10, 16))
        bottom.grid_columnconfigure(0, weight=2, uniform="b")
        bottom.grid_columnconfigure(1, weight=3, uniform="b")
        details = theme.card(bottom)
        details.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        label(details, "Container Details", font=theme.heading_font()).pack(
            anchor="w", padx=16, pady=(10, 4))
        self.details = label(details, "", justify="left")
        self.details.pack(anchor="w", padx=16, pady=(0, 10))
        logs = theme.card(bottom)
        logs.grid(row=0, column=1, sticky="nsew")
        label(logs, ">_  Logs", font=theme.heading_font()).pack(
            anchor="w", padx=16, pady=(10, 4))
        self.logs = ctk.CTkTextbox(logs, height=120, fg_color=theme.BG,
                                   font=theme.mono_font(), wrap="none")
        self.logs.pack(fill="both", expand=True, padx=12, pady=(0, 12))
 
        # Table
        table = theme.card(self)
        table.pack(fill="both", expand=True, padx=pad)
        head = ctk.CTkFrame(table, fg_color="transparent")
        head.pack(fill="x", padx=(16, 32), pady=(8, 0))
        columns(head)
        for i, (title, _, _) in enumerate(COLUMNS):
            label(head, title, theme.MUTED, theme.small_font()).grid(
                row=0, column=i, sticky="w")
        self.rows = ctk.CTkScrollableFrame(table, fg_color="transparent", height=80)
        self.rows.pack(fill="both", expand=True, padx=4, pady=(0, 6))
 
        self.bind("<Map>", self._on_show)
        self.bind("<Destroy>", self._on_destroy, add="+")
        # Load containers automatically after the page has finished building.
        # This also works when the page is created while hidden and mapped later.
        self.after(150, self._initial_load)
 
    # ---------- Docker calls ----------
    def _initial_load(self):
        if self._destroyed or self._has_loaded_once or self._busy:
            return
        self.refresh()

    def _on_show(self, event=None):
        if event is not None and event.widget is not self:
            return
        # Load on first display only. Later Map events must not trigger a
        # full refresh, which could cause unnecessary UI updates/flicker.
        if not self._has_loaded_once and not self._busy:
            self.refresh()

    def _on_destroy(self, event):
        if event.widget is self:
            self._destroyed = True
            if self._search_job is not None:
                try:
                    self.after_cancel(self._search_job)
                except tk.TclError:
                    pass

    def _schedule_search(self, _event=None):
        # Debounce typing to avoid rebuilding every row on every keystroke.
        if self._search_job is not None:
            self.after_cancel(self._search_job)
        self._search_job = self.after(160, self.draw_table)

    def run_task(self, work, done):
        """Run slow Docker operations off the UI thread."""
        if self._busy:
            self._refresh_pending = True
            return

        self._busy = True
        self.status.configure(text="Working with Docker...", text_color=theme.MUTED)

        def finish(result, error):
            if self._destroyed:
                return
            self._busy = False
            if error:
                self.status.configure(text=error, text_color=theme.ERROR)
            else:
                done(result)

            if self._refresh_pending:
                self._refresh_pending = False
                self.after(100, self.refresh)

        def task():
            try:
                result, error = work(), None
            except Exception as exc:
                result, error = None, str(exc)
            try:
                self.after(0, lambda: finish(result, error))
            except tk.TclError:
                pass

        threading.Thread(target=task, daemon=True, name="containers-docker-task").start()

    def refresh(self):
        self.run_task(dm.list_all_containers, self.loaded)

    def loaded(self, containers):
        self.containers = containers
        self._has_loaded_once = True
        running = sum(bool(c["running"]) for c in containers)
        for widget, value in zip(
            self.stats, (len(containers), running, len(containers) - running)
        ):
            widget.configure(text=str(value))

        self.status.configure(
            text=f"{len(containers)} containers found • {running} running",
            text_color=theme.MUTED,
        )
        ids = [item["id"] for item in containers]
        if self.selected not in ids:
            self.selected = ids[0] if ids else None
        self.draw_table()
        # Refresh the details without restarting the logs request or touching
        # the rest of the page. This keeps the current selection visually stable.
        self.select(self.selected, redraw=False, fetch_logs=False)

    def action(self, name, container):
        if name in ("stop", "rm") and not messagebox.askyesno(
            "Please confirm", f"{name.title()} '{container['name']}'?"
        ):
            return
        self.run_task(
            lambda: dm.container_action(name, container["id"]),
            lambda _result: self.refresh(),
        )

    def run_new(self):
        image = ctk.CTkInputDialog(
            title="Run Container", text="Image name (e.g. nginx:latest):"
        ).get_input()
        if image and image.strip():
            self.run_task(
                lambda: dm.run_container(image),
                lambda _result: self.refresh(),
            )

    # ---------- Drawing ----------
    def draw_table(self):
        """Reconcile visible rows in place; never clear/rebuild the whole table."""
        query = self.search.get().strip().lower()
        visible = [
            c for c in self.containers
            if query in f"{c['name']} {c['image']} {c['id']}".lower()
        ]
        visible_ids = {c["id"] for c in visible}

        # Remove only rows that no longer match the search / no longer exist.
        for container_id in list(self._row_frames):
            if container_id not in visible_ids:
                self._row_frames.pop(container_id).destroy()
                self._row_widgets.pop(container_id, None)

        # Create missing rows and update existing rows without destroying them.
        for container in visible:
            container_id = container["id"]
            if container_id not in self._row_frames:
                self._create_row(container)
            else:
                self._update_row(container)
        self._update_selected_row()

    def _create_row(self, container):
        container_id = container["id"]
        row = ctk.CTkFrame(
            self.rows, corner_radius=8, fg_color=theme.ROW_ALT
        )
        row.pack(fill="x", pady=2)
        columns(row)

        cells = {}
        for i, key in enumerate(("id", "name", "image", "status", "ports", "created")):
            if key == "status":
                color = theme.SUCCESS if container["running"] else theme.ERROR
                widget = label(row, "", color, fg_color=theme.BG, corner_radius=10)
            else:
                widget = label(row, "")
            widget.grid(row=0, column=i, sticky="w", pady=6,
                        padx=(10, 0) if i == 0 else 0)
            widget.bind("<Button-1>",
                        lambda _e, k=container_id: self.select(k, True))
            cells[key] = widget

        buttons = ctk.CTkFrame(row, fg_color="transparent")
        buttons.grid(row=0, column=6, sticky="w")
        action_btn = theme.ghost_button(
            buttons, "", lambda k=container_id: self._row_action(k), 34, height=30
        )
        action_btn.pack(side="left", padx=2)
        logs_btn = theme.ghost_button(
            buttons, ">_", lambda k=container_id: self.select(k, True), 34, height=30
        )
        logs_btn.pack(side="left", padx=2)
        menu_btn = theme.ghost_button(
            buttons, "⋯", lambda k=container_id: self._row_menu(k), 34, height=30
        )
        menu_btn.pack(side="left", padx=2)

        self._row_frames[container_id] = row
        self._row_widgets[container_id] = {
            "cells": cells, "action": action_btn,
            "logs": logs_btn, "menu": menu_btn,
        }
        self._update_row(container)

    def _update_row(self, container):
        container_id = container["id"]
        widgets = self._row_widgets[container_id]
        cells = widgets["cells"]
        values = {
            "id": container_id[:12],
            "name": container["name"][:20],
            "image": container["image"][:20],
            "ports": container["ports"][:22],
            "created": container["created"],
            "status": "● Running" if container["running"] else "● Stopped",
        }
        for key, value in values.items():
            cells[key].configure(text=value)
        cells["status"].configure(
            text_color=theme.SUCCESS if container["running"] else theme.ERROR
        )
        action = "stop" if container["running"] else "start"
        widgets["action"].configure(
            text="■" if container["running"] else "▶",
            command=lambda k=container_id, a=action: self.action(a, self._find_container(k)),
        )
        widgets["menu"].configure(
            command=lambda k=container_id: self._row_menu(k)
        )

    def _find_container(self, container_id):
        return next((c for c in self.containers if c["id"] == container_id), None)

    def _row_action(self, container_id):
        container = self._find_container(container_id)
        if container:
            self.action("stop" if container["running"] else "start", container)

    def _row_menu(self, container_id):
        container = self._find_container(container_id)
        if container:
            self.menu(container)

    def _update_selected_row(self):
        for container_id, row in self._row_frames.items():
            try:
                row.configure(
                    fg_color=theme.PURPLE_SOFT
                    if container_id == self.selected else theme.ROW_ALT
                )
            except tk.TclError:
                pass

    def menu(self, container):
        menu = tk.Menu(self, tearoff=0, bg=theme.PANEL_2, fg=theme.TEXT)
        menu.add_command(label="Restart",
                         command=lambda: self.action("restart", container))
        if not container["running"]:
            menu.add_command(label="Remove",
                             command=lambda: self.action("rm", container))
        try:
            menu.tk_popup(*self.winfo_pointerxy())
        finally:
            menu.grab_release()
 
    def select(self, container_id, redraw=False, fetch_logs=True):
        if not container_id:
            self.selected = None
            self._update_selected_row()
            self.details.configure(text="No containers yet.")
            self.show_logs("No container selected.")
            return

        self.selected = container_id
        if redraw:
            self._update_selected_row()

        container = next(
            (item for item in self.containers if item["id"] == container_id), None
        )
        if not container:
            self.details.configure(text="No containers yet.")
            self.show_logs("No logs.")
            return

        self.details.configure(text=(
            f"Name:  {container['name']}\n"
            f"Container ID:  {container['id'][:12]}\n"
            f"Image:  {container['image']}\n"
            f"Ports:  {container['ports']}\n"
            f"Created:  {container['created']}\n"
            f"Status:  {'Running' if container['running'] else 'Stopped'}"
        ))

        # Fetch a small tail in the background. The GUI thread never waits for
        # Docker, and old responses are discarded when another row is selected.
        if not fetch_logs:
            self._update_selected_row()
            return

        self._log_request += 1
        request_id = self._log_request
        selected_id = container_id
        self.show_logs("Loading recent logs…")

        def fetch():
            try:
                log_text = dm.container_logs(selected_id, lines=30)
            except Exception as error:
                log_text = str(error)

            def update():
                if (not self._destroyed and request_id == self._log_request
                        and self.selected == selected_id):
                    self.show_logs(log_text)

            try:
                self.after(0, update)
            except tk.TclError:
                pass

        threading.Thread(target=fetch, daemon=True,
                         name="container-logs").start()

    def show_logs(self, text):
        self.logs.configure(state="normal")
        self.logs.delete("1.0", "end")
        self.logs.insert("1.0", text or "No logs.")
        self.logs.see("end")
        self.logs.configure(state="disabled")
 
