"""Virtual Machines page.

Owner: Person 1

The GUI version of "Create VM with interactive input": a form for the VM
settings that turns them into a settings dict, using the same checks as
the terminal version (vm_manager.prompt_vm_config).

Creating the disk and starting QEMU is Person 3's part.
"""

from tkinter import filedialog, messagebox

import customtkinter as ctk

import theme
import vm_manager
import ctypes
import os
import shutil
import threading


def free_ram_mb():
    """RAM that is free right now, in MB (total RAM where "free" is not available)."""
    if os.name == "nt":
        class MemoryStatus(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [
                (field, ctypes.c_ulonglong) for field in (
                    "total", "available", "page_total", "page_available",
                    "virtual_total", "virtual_available", "extended")]

        status = MemoryStatus()
        status.length = ctypes.sizeof(status)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
        return status.available // 1024 ** 2
    name = "SC_AVPHYS_PAGES" if "SC_AVPHYS_PAGES" in os.sysconf_names else "SC_PHYS_PAGES"
    return os.sysconf(name) * os.sysconf("SC_PAGE_SIZE") // 1024 ** 2


class VMsPage(ctk.CTkFrame):
    """Create virtual machines from the GUI."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)

        ctk.CTkLabel(self, text="Virtual Machines", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(14, 0))
        ctk.CTkLabel(self, text="Enter the settings for a new virtual machine.",
                     text_color=theme.MUTED, font=theme.body_font()).pack(anchor="w", padx=30)

        self._build_form()
        self._build_table()
        self._build_output()

    # ---------- Layout ----------

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color=theme.PANEL, border_color=theme.LINE,
                            border_width=1, corner_radius=10)
        form.pack(fill="x", padx=30, pady=(6, 8))
        form.grid_columnconfigure(1, weight=1)

        self.name_entry = self._add_entry(form, 0, "VM name", placeholder="e.g. alpine-test")
        self.ram_entry = self._add_entry(form, 1, "RAM (MB)", default="512")
        self.cpus_entry = self._add_entry(form, 2, "CPUs", default="1")
        self.disk_entry = self._add_entry(form, 3, "Disk size (GB)", default="2")

        self._add_label(form, 4, "Disk format")
        self.format_menu = ctk.CTkOptionMenu(
            form, values=["qcow2", "raw"], width=140, height=26, font=theme.body_font(),
            fg_color=theme.LINE, button_color=theme.LINE, button_hover_color=theme.PURPLE_HOVER,
            text_color=theme.TEXT, dropdown_fg_color=theme.PANEL, dropdown_text_color=theme.TEXT)
        self.format_menu.set("qcow2")
        self.format_menu.grid(row=4, column=1, sticky="w", padx=(0, 16), pady=2)

        self.iso_entry = self._add_entry(form, 5, "ISO path", default="isos/alpine.iso")
        ctk.CTkButton(form, text="Browse…", width=90, height=26, font=theme.body_font(),
                      fg_color=theme.LINE, hover_color=theme.PURPLE_HOVER, text_color=theme.TEXT,
                      command=self._on_browse).grid(row=5, column=2, padx=(0, 16), pady=2)

        self.create_button = ctk.CTkButton(
            form, text="Create VM", width=140, height=30, font=theme.heading_font(),
            fg_color=theme.PURPLE, hover_color=theme.PURPLE_HOVER, text_color=theme.BG,
            command=self._on_create)
        self.create_button.grid(row=6, column=1, sticky="w", pady=(4, 8))
        # extra space above the first row
        for widget in form.grid_slaves(row=0):
            widget.grid_configure(pady=(16, 2))

    def _build_table(self):
        ctk.CTkLabel(self, text="Existing Virtual Machines", text_color=theme.TEXT,
                     font=theme.heading_font()).pack(anchor="w", padx=30)
        self.rows = ctk.CTkScrollableFrame(self, height=140, fg_color=theme.PANEL,
                                           border_color=theme.LINE, border_width=1)
        self.rows.pack(fill="x", padx=30, pady=(2, 6))
        self.rows._scrollbar.configure(height=0)  # lets the box shrink
        self.rows.grid_columnconfigure(0, weight=1)
        self._items = {}  # name -> (row, label, open button, delete button)
        self._shown = None  # what the list shows now
        self.after(100, self._watch)

    def _watch(self):
        """Update the list every 2 seconds without rebuilding it (no flicker)."""
        if getattr(self.winfo_toplevel(), "current", "") == "Virtual Machines":
            self._update_table()
        self.after(2000, self._watch)

    def on_show(self):
        self._update_table()

    def _update_table(self):
        vms = vm_manager.list_vms()
        # Touch the widgets only if something visible or clickable changed
        # (used_mb is left out: it grows while a VM runs and is not shown)
        state = [{k: v for k, v in vm.items() if k != "used_mb"} for vm in vms]
        if state == self._shown:
            return
        self._shown = state
        for name in set(self._items) - {vm["name"] for vm in vms}:
            self._items.pop(name)[0].destroy()
        for index, vm in enumerate(vms):
            if vm["name"] not in self._items:
                row = ctk.CTkFrame(self.rows, fg_color=theme.ROW_ALT)
                label = ctk.CTkLabel(row, text="", font=theme.body_font(), anchor="w")
                label.pack(side="left", padx=12)
                delete = theme.danger_button(row, "Delete", width=70, height=28)
                delete.pack(side="right", padx=6, pady=3)
                start = theme.ghost_button(row, "Open", width=70, height=28)
                start.pack(side="right")
                self._items[vm["name"]] = (row, label, start, delete)
            row, label, start, delete = self._items[vm["name"]]
            if row.grid_info().get("row") != index:
                row.grid(row=index, column=0, sticky="ew", pady=2)
            text = (f"{vm['name']}   •   {vm['ram_mb']} MB, {vm['cpus']} CPU, "
                    f"{vm['disk_format']}   •   {'Running' if vm['running'] else 'Stopped'}")
            if label.cget("text") != text:
                label.configure(text=text,
                                text_color=theme.SUCCESS if vm["running"] else theme.TEXT)
                start.configure(text="Stop" if vm["running"] else "Open")
            start.configure(command=lambda v=vm: self._toggle(v))
            delete.configure(command=lambda v=vm: self._delete(v))

    def _toggle(self, vm):
        if vm["running"]:
            if messagebox.askyesno("Stop VM", f"Power off {vm['name']}?"):
                self._report(vm_manager.stop_vm(vm))
            return
        if not os.path.isfile(vm["iso_path"]):  # no saved ISO: use the one in the form
            vm = dict(vm, iso_path=self.iso_entry.get().strip())
        self._show(f"Opening {vm['name']}...", "success")
        self._items[vm["name"]][2].configure(state="disabled")

        def task():
            outcome = vm_manager.open_vm(vm)
            self.after(0, lambda: self._report(outcome, vm["name"]))

        threading.Thread(target=task, daemon=True).start()

    def _delete(self, vm):
        if messagebox.askyesno("Delete VM", f"Delete {vm['name']} and its disk for good?"):
            self._report(vm_manager.delete_vm(vm))

    def _report(self, outcome, opened=None):
        if opened in self._items:
            self._items[opened][2].configure(state="normal")
        self._show(outcome[1], "success" if outcome[0] else "error")
        self._update_table()

    def _build_output(self):
        ctk.CTkLabel(self, text="Output", text_color=theme.TEXT,
                     font=theme.heading_font()).pack(anchor="w", padx=30)
        self.output = ctk.CTkTextbox(self, height=140, font=theme.mono_font(), fg_color=theme.PANEL,
                                     border_color=theme.LINE, border_width=1, text_color=theme.TEXT)
        self.output.pack(fill="x", padx=30, pady=(2, 12))
        self.output.tag_config("error", foreground=theme.ERROR)
        self.output.tag_config("success", foreground=theme.SUCCESS)
        self.output.configure(state="disabled")

    def _add_label(self, form, row, text):
        ctk.CTkLabel(form, text=text, text_color=theme.TEXT, font=theme.body_font()).grid(
            row=row, column=0, sticky="w", padx=16, pady=2)

    def _add_entry(self, form, row, label, default="", placeholder=None):
        self._add_label(form, row, label)
        entry = ctk.CTkEntry(form, height=26, font=theme.body_font(), fg_color=theme.BG,
                             border_color=theme.LINE, text_color=theme.TEXT,
                             placeholder_text=placeholder)
        if default:
            entry.insert(0, default)
        entry.grid(row=row, column=1, sticky="ew", padx=(0, 16), pady=2)
        return entry

    # ---------- Actions ----------

    def _on_browse(self):
        """Let the user pick an ISO file and put its path in the form."""
        path = filedialog.askopenfilename(
            title="Choose an ISO image",
            filetypes=[("ISO images", "*.iso"), ("All files", "*")])
        if path:
            self.iso_entry.delete(0, "end")
            self.iso_entry.insert(0, path)

    def _on_create(self):
        """Read the form, validate settings and start the VM."""

        ok, result = vm_manager.make_vm_config(
            self.name_entry.get(), self.ram_entry.get(), self.cpus_entry.get(),
            self.disk_entry.get(), self.format_menu.get(), self.iso_entry.get())

        if not ok:
            self._show(f"Error: {result}", "error")
            return

        limits = (("ram_mb", "RAM (MB)", 128, free_ram_mb()),
                  ("cpus", "CPUs", 1, os.cpu_count() or 1),
                  ("disk_size_gb", "Disk size (GB)", 1,
                   shutil.disk_usage(".").free // 1024 ** 3))
        for key, label, low, high in limits:
            if not low <= result[key] <= high:
                self._show(f"Error: {label} must be between {low} and {high}.", "error")
                return

        config = result
        config["iso_path"] = os.path.abspath(config["iso_path"])

        if not os.path.isfile(config["iso_path"]):
            self._show(f"ISO file not found: {config['iso_path']}", "error")
            return

        self.create_button.configure(state="disabled", text="Creating...")

        self._show("VM settings validated successfully.\nCreating virtual disk...", "success")

        threading.Thread(target=self._create_and_start, args=(config,), daemon=True).start()

    # ---------- Person 3: QEMU Integration ----------

    def _create_and_start(self, config):
        """Create the virtual disk and start QEMU."""

        # Step 1: Create virtual disk
        success, result = vm_manager.create_disk(config)

        if not success:
            self.after(0, lambda msg=result: self._finish(
                f"Disk creation failed:\n{msg}", "error"))
            return

        disk_path = result

        # Step 2: Build QEMU command
        command = vm_manager.build_qemu_command(config, disk_path)

        self.after(0, lambda: self._show(
            "Virtual disk created successfully!\n\n"
            "QEMU command:\n" + " ".join(command) +
            "\n\nStarting virtual machine...", "success"))

        # Step 3: Start virtual machine
        success, result = vm_manager.start_vm(config, disk_path)

        if not success:
            self.after(0, lambda msg=result: self._finish(
                f"QEMU startup failed:\n{msg}", "error"))
            return

        process = result
        vm_manager.register_vm(config, process)
        log_path = os.path.splitext(disk_path)[0] + ".log"

        message = (
            "VM started successfully!\n\n"
            f"Name: {config['name']}\n"
            f"RAM: {config['ram_mb']} MB\n"
            f"CPUs: {config['cpus']}\n"
            f"Disk: {disk_path}\n"
            f"Process ID: {process.pid}\n"
            f"Log: {log_path}"
        )

        self.after(0, lambda: self._finish(message, "success"))

    def _finish(self, text, tag):
        """Display the result and enable the Create VM button again."""
        self._show(text, tag)
        self.create_button.configure(state="normal", text="Create VM")
        self._update_table()

    def _show(self, text, tag):
        """Replace the output area's text, coloured by tag ("error" or "success")."""
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("end", text, tag)
        self.output.configure(state="disabled")