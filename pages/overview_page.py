"""Overview page: summary cards and live graphs."""

import re
import shutil
import threading
import tkinter as tk

import customtkinter as ctk

import docker_manager as dm
import theme
import vm_manager

UNITS = {"B": 1 / 1024 ** 2, "KB": 1 / 1024, "MB": 1, "GB": 1024}


def size_mb(text):
    match = re.match(r"([\d.]+)\s*([KMG]?B)", text.upper())
    return float(match[1]) * UNITS[match[2]] if match else 0


def collect():
    """Read everything (runs in a background thread)."""
    data = {"vms": [], "containers": [], "images": [], "errors": []}
    for key, read in (("vms", vm_manager.list_vms),
                      ("containers", dm.list_all_containers),
                      ("images", dm.list_images)):
        try:
            data[key] = read()
        except Exception as e:
            data["errors"].append(str(e))
    disk = shutil.disk_usage(".")
    data["host"] = (disk.used / 1024 ** 3, disk.total / 1024 ** 3)
    return data


class OverviewPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)
        self.data, self.history = None, []
        self._loading, self._job = False, None

        theme.page_header(self, "Overview", "Your virtual machines and Docker at a glance."
                          ).pack(fill="x", padx=theme.PAGE_PAD, pady=(20, 8))
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=theme.PAGE_PAD - 6, pady=(0, 6))
        for i in range(4):
            grid.grid_columnconfigure(i, weight=1, uniform="c")
        grid.grid_rowconfigure((1, 2), weight=1, uniform="r")

        self.values = []
        for i, title in enumerate(("Virtual machines", "Containers running",
                                   "Local images", "Host disk used")):
            box = theme.card(grid)
            box.grid(row=0, column=i, sticky="nsew", padx=6, pady=6)
            ctk.CTkLabel(box, text=title, text_color=theme.MUTED,
                         font=theme.small_font()).pack(pady=(10, 0))
            value = ctk.CTkLabel(box, text="…", text_color=theme.PURPLE,
                                 font=theme.display_font())
            value.pack(pady=(0, 8))
            self.values.append(value)

        self.charts = []
        for i, (title, draw) in enumerate((
                ("Container status", self.draw_donut),
                ("Running over time", self.draw_lines),
                ("VM disk files (MB)", self.draw_vms),
                ("Largest Docker images (MB)", self.draw_images))):
            box = theme.card(grid)
            box.grid(row=1 + i // 2, column=(i % 2) * 2, columnspan=2,
                     sticky="nsew", padx=6, pady=6)
            ctk.CTkLabel(box, text=title, text_color=theme.TEXT,
                         font=theme.heading_font()).pack(anchor="w", padx=16, pady=(8, 0))
            canvas = tk.Canvas(box, bg=theme.PANEL, highlightthickness=0,
                               width=10, height=10)
            canvas.pack(fill="both", expand=True, padx=14, pady=(2, 12))
            canvas.bind("<Configure>", lambda _e, c=canvas, d=draw: self.paint(c, d))
            self.charts.append((canvas, draw))

        self.status = ctk.CTkLabel(self, text="Loading…", text_color=theme.MUTED,
                                   font=theme.small_font(), wraplength=800)
        self.status.pack(pady=(0, 8))

    # ---------- Loading ----------
    def on_show(self):
        if self._job:
            self.after_cancel(self._job)
        self.refresh()

    def refresh(self):
        # Only poll while this page is the one on screen
        if getattr(self.winfo_toplevel(), "current", "") != "Overview":
            self._job = None
            return
        self._job = self.after(5000, self.refresh)
        if self._loading:
            return
        self._loading = True

        def task():
            data = collect()
            self.after(0, lambda: self.show(data))

        threading.Thread(target=task, daemon=True).start()

    def show(self, data):
        self._loading = False
        self.data = data
        running = sum(c["running"] for c in data["containers"])
        self.history = (self.history + [
            (running, sum(v["running"] for v in data["vms"]))])[-30:]
        used, total = data["host"]
        for label, text in zip(self.values, (
                len(data["vms"]), running, len(data["images"]),
                f"{used / total:.0%}")):
            label.configure(text=str(text))
        self.status.configure(
            text=data["errors"][0] if data["errors"] else "Live: updates every 5 seconds",
            text_color=theme.ERROR if data["errors"] else theme.MUTED)
        for canvas, draw in self.charts:
            self.paint(canvas, draw)

    # ---------- Drawing ----------
    def paint(self, canvas, draw):
        if self.data:
            canvas.delete("all")
            draw(canvas, canvas.winfo_width(), canvas.winfo_height())

    def text(self, c, x, y, text, anchor="w", color=theme.MUTED, size=9):
        c.create_text(x, y, text=text, anchor=anchor, fill=color,
                      font=("TkDefaultFont", size))

    def draw_donut(self, c, w, h):
        total = len(self.data["containers"])
        running = sum(x["running"] for x in self.data["containers"])
        r = min(h, w / 2) / 2 - 8
        x, y = w * 0.3, h / 2
        box = (x - r, y - r, x + r, y + r)
        c.create_oval(*box, fill=theme.ERROR if total else theme.LINE, outline="")
        if total and running == total:
            c.create_oval(*box, fill=theme.SUCCESS, outline="")
        elif running:
            c.create_arc(*box, start=90, extent=-360 * running / total,
                         fill=theme.SUCCESS, outline="")
        c.create_oval(x - r * .6, y - r * .6, x + r * .6, y + r * .6,
                      fill=theme.PANEL, outline="")
        self.text(c, x, y, str(total), "center", theme.TEXT, 16)
        self.text(c, w * .62, y - 12, f"● Running: {running}", color=theme.SUCCESS, size=11)
        self.text(c, w * .62, y + 12, f"● Stopped: {total - running}",
                  color=theme.ERROR, size=11)

    def draw_lines(self, c, w, h):
        top = max([2] + [max(point) for point in self.history])
        bottom = h - 18
        for value in (0, top):
            y = bottom - value / top * (bottom - 8)
            c.create_line(24, y, w, y, fill=theme.LINE)
            self.text(c, 4, y, str(value))
        step = (w - 40) / 29
        for index, color in ((0, theme.PURPLE), (1, theme.SUCCESS)):
            points = [(30 + i * step, bottom - p[index] / top * (bottom - 8))
                      for i, p in enumerate(self.history)]
            if len(points) > 1:
                c.create_line(*points, fill=color, width=3)
            x, y = points[-1]
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill=color, outline="")
        self.text(c, 30, h - 6, "● Containers", color=theme.PURPLE)
        self.text(c, 130, h - 6, "● VMs", color=theme.SUCCESS)

    def bars(self, c, w, h, items, color, empty):
        if not items:
            self.text(c, w / 2, h / 2, empty, "center")
            return
        items = sorted(items, key=lambda i: i[1], reverse=True)[:5]
        row = min(30, h / len(items))
        top = max(items[0][1], 1)
        for i, (name, value) in enumerate(items):
            y = row * i + row / 2
            end = 120 + max(3, (w - 180) * value / top)
            self.text(c, 0, y, name[:18])
            c.create_line(120, y, end, y, fill=color, width=row * .5)
            self.text(c, end + 6, y, f"{value:.0f}" if value >= 10 else f"{value:.1f}", color=theme.TEXT)

    def draw_vms(self, c, w, h):
        self.bars(c, w, h, [(v["name"], v["used_mb"]) for v in self.data["vms"]],
                  theme.PURPLE, "No VMs yet")

    def draw_images(self, c, w, h):
        self.bars(c, w, h, [(f"{i['repository']}:{i['tag']}", size_mb(i["size"]))
                            for i in self.data["images"]], theme.SUCCESS, "No images to show")
