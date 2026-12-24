"""Real-time monitoring (CPU, RAM, disk, network) and smart alerts."""
import subprocess
import time
import tkinter as tk
from collections import deque
from pathlib import Path

import customtkinter as ctk
import psutil

import theme
from .ui import card, color, header, in_background

LIMIT, RESET = 90, 85   # alert at 90%, re-arm below 85%
GREEN, RED, BLUE, BROWN = "#789C83", "#C66B5A", "#6F8FA8", "#AD7549"


def running_names():
    """Names of running containers, or None if Docker is unavailable."""
    try:
        r = subprocess.run(["docker", "ps", "--format", "{{.Names}}"],
                           capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return set(r.stdout.split()) if r.returncode == 0 else None


class MonitorPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG, corner_radius=0)
        header(self, "Monitoring", "Live host usage and smart alerts.")
        grid = ctk.CTkFrame(self, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=20)
        self.charts = {}
        specs = [("cpu", "CPU", BROWN), ("ram", "RAM", GREEN),
                 ("disk", "Disk", RED), ("net", "Network", BLUE)]
        for i, (key, title, line) in enumerate(specs):
            box = card(grid)
            box.grid(row=i // 2, column=i % 2, sticky="nsew", padx=8, pady=8)
            label = ctk.CTkLabel(box, text=title, text_color=theme.TEXT, font=theme.heading_font())
            label.pack(anchor="w", padx=18, pady=(10, 0))
            canvas = tk.Canvas(box, height=110, width=200, highlightthickness=0, bg=color(theme.PANEL))
            canvas.pack(fill="both", expand=True, padx=14, pady=(4, 12))
            self.charts[key] = (title, label, canvas, line, deque([0] * 60, maxlen=60))
        for i in range(2):
            grid.columnconfigure(i, weight=1)
            grid.rowconfigure(i, weight=1)

        log_box = card(self)
        log_box.pack(fill="x", padx=28, pady=(8, 20))
        ctk.CTkLabel(log_box, text="Alerts", text_color=theme.TEXT,
                     font=theme.heading_font()).pack(anchor="w", padx=18, pady=(8, 0))
        self.log = ctk.CTkTextbox(log_box, height=90, fg_color="transparent", text_color=theme.TEXT)
        self.log.pack(fill="x", padx=14, pady=(0, 10))
        self.log.configure(state="disabled")

        self.high = set()
        self.containers = None
        self.checking = False
        self.net = psutil.net_io_counters()
        self.net_time = time.monotonic()
        psutil.cpu_percent()
        self.after(1000, self.tick)
        self.after(2000, self.check_containers)

    def tick(self):
        now, net = time.monotonic(), psutil.net_io_counters()
        kbps = (net.bytes_recv + net.bytes_sent - self.net.bytes_recv
                - self.net.bytes_sent) / 1024 / max(now - self.net_time, 0.1)
        self.net, self.net_time = net, now
        values = {"cpu": psutil.cpu_percent(), "ram": psutil.virtual_memory().percent,
                  "disk": psutil.disk_usage(Path.home().anchor).percent, "net": max(kbps, 0)}
        for key, value in values.items():
            title, label, canvas, line, data = self.charts[key]
            data.append(value)
            unit = " KB/s" if key == "net" else "%"
            label.configure(text=f"{title}   {value:.0f}{unit}")
            top = max(max(data) * 1.2, 10) if key == "net" else 100
            self.draw(canvas, data, top, line, unit)
        for key, name in (("cpu", "CPU"), ("ram", "RAM"), ("disk", "Disk")):
            if values[key] >= LIMIT and key not in self.high:
                self.high.add(key)
                self.alert(f"{name} reached {values[key]:.0f}%")
            elif values[key] < RESET:
                self.high.discard(key)
        self.after(1000, self.tick)

    def draw(self, canvas, data, top, line, unit):
        canvas.delete("all")
        w, h = canvas.winfo_width(), canvas.winfo_height()
        if w < 60:
            return
        for part in (0, 0.5, 1):
            y = h - 8 - part * (h - 16)
            canvas.create_line(48, y, w, y, fill=color(theme.LINE))
            canvas.create_text(44, y, text=f"{top * part:.0f}", anchor="e",
                               fill=color(theme.MUTED), font=("Lato", 9))
        points = []
        for i, value in enumerate(data):
            points += [48 + i * (w - 52) / 59, h - 8 - value / top * (h - 16)]
        canvas.create_polygon([48, h - 8, *points, w - 4, h - 8], fill=line, stipple="gray25")
        canvas.create_line(points, fill=line, width=2)

    def check_containers(self):
        if not self.checking:
            self.checking = True
            in_background(self, running_names, self.compare)
        self.after(5000, self.check_containers)

    def compare(self, names):
        self.checking = False
        if not isinstance(names, set):
            return
        for name in (self.containers or set()) - names:
            self.alert(f"Container stopped: {name}")
        self.containers = names

    def alert(self, message):
        self.log.configure(state="normal")
        self.log.insert("1.0", f"{time.strftime('%H:%M:%S')}   {message}\n")
        self.log.configure(state="disabled")
        # Pop-up in the corner, visible from any page
        toast = ctk.CTkLabel(self.winfo_toplevel(), text=f"⚠  {message}", fg_color=RED,
                             text_color="#ffffff", corner_radius=12,
                             font=theme.button_font(), padx=18, pady=12)
        toast.place(relx=0.98, rely=0.03, anchor="ne")
        toast.lift()
        self.after(5000, toast.destroy)
