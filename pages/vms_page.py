"""Virtual Machines page.

Owner: Person 1

The GUI version of "Create VM with interactive input": a form for the VM
settings that turns them into a settings dict, using the same checks as
the terminal version (vm_manager.prompt_vm_config).

Creating the disk and starting QEMU is Person 3's part; see _on_create()
for where it connects.
"""

from tkinter import filedialog

import customtkinter as ctk

import theme
import vm_manager


class VMsPage(ctk.CTkFrame):
    """Create virtual machines from the GUI."""

    def __init__(self, master):
        super().__init__(master, fg_color=theme.BG)

        ctk.CTkLabel(self, text="Virtual Machines", text_color=theme.CYAN,
                     font=theme.title_font()).pack(anchor="w", padx=30, pady=(30, 2))
        ctk.CTkLabel(self, text="Enter the settings for a new virtual machine.",
                     text_color=theme.MUTED, font=theme.body_font()).pack(anchor="w", padx=30)

        self._build_form()
        self._build_output()

    # ---------- Layout ----------

    def _build_form(self):
        form = ctk.CTkFrame(self, fg_color=theme.PANEL, border_color=theme.LINE,
                            border_width=1, corner_radius=10)
        form.pack(fill="x", padx=30, pady=(16, 10))
        form.grid_columnconfigure(1, weight=1)

        self.name_entry = self._add_entry(form, 0, "VM name", placeholder="e.g. alpine-test")
        self.ram_entry = self._add_entry(form, 1, "RAM (MB)", default="512")
        self.cpus_entry = self._add_entry(form, 2, "CPUs", default="1")
        self.disk_entry = self._add_entry(form, 3, "Disk size (GB)", default="2")

        self._add_label(form, 4, "Disk format")
        self.format_menu = ctk.CTkOptionMenu(
            form, values=["qcow2", "raw"], width=140, font=theme.body_font(),
            fg_color=theme.LINE, button_color=theme.LINE, button_hover_color=theme.PURPLE_HOVER,
            text_color=theme.TEXT, dropdown_fg_color=theme.PANEL, dropdown_text_color=theme.TEXT)
        self.format_menu.set("qcow2")
        self.format_menu.grid(row=4, column=1, sticky="w", padx=(0, 16), pady=6)

        self.iso_entry = self._add_entry(form, 5, "ISO path", default="isos/alpine.iso")
        ctk.CTkButton(form, text="Browse…", width=90, font=theme.body_font(),
                      fg_color=theme.LINE, hover_color=theme.PURPLE_HOVER, text_color=theme.TEXT,
                      command=self._on_browse).grid(row=5, column=2, padx=(0, 16), pady=6)

        ctk.CTkButton(form, text="Create VM", width=140, height=36, font=theme.heading_font(),
                      fg_color=theme.PURPLE, hover_color=theme.PURPLE_HOVER, text_color=theme.BG,
                      command=self._on_create).grid(row=6, column=1, sticky="w", pady=(10, 16))

    def _build_output(self):
        ctk.CTkLabel(self, text="Output", text_color=theme.TEXT,
                     font=theme.heading_font()).pack(anchor="w", padx=30)
        self.output = ctk.CTkTextbox(self, height=150, font=theme.mono_font(), fg_color=theme.PANEL,
                                     border_color=theme.LINE, border_width=1, text_color=theme.TEXT)
        self.output.pack(fill="both", expand=True, padx=30, pady=(6, 24))
        self.output.tag_config("error", foreground=theme.ERROR)
        self.output.tag_config("success", foreground=theme.SUCCESS)
        self.output.configure(state="disabled")

    def _add_label(self, form, row, text):
        ctk.CTkLabel(form, text=text, text_color=theme.TEXT, font=theme.body_font()).grid(
            row=row, column=0, sticky="w", padx=16, pady=6)

    def _add_entry(self, form, row, label, default="", placeholder=None):
        self._add_label(form, row, label)
        entry = ctk.CTkEntry(form, font=theme.body_font(), fg_color=theme.BG,
                             border_color=theme.LINE, text_color=theme.TEXT,
                             placeholder_text=placeholder)
        if default:
            entry.insert(0, default)
        entry.grid(row=row, column=1, sticky="ew", padx=(0, 16), pady=6)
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
        """Read the form, check the values and show the VM settings."""
        ok, result = vm_manager.make_vm_config(
            self.name_entry.get(), self.ram_entry.get(), self.cpus_entry.get(),
            self.disk_entry.get(), self.format_menu.get(), self.iso_entry.get())
        if not ok:
            self._show(f"Error: {result}", "error")
            return

        config = result
        lines = ["VM settings ready:"] + [f"  {key}: {value}" for key, value in config.items()]
        lines.append("Starting the VM is connected later to Person 3's QEMU commands.")
        self._show("\n".join(lines), "success")

        # Integration point (Person 3): pass `config` to the QEMU command
        # function here. Run it in a background thread so the window does
        # not freeze. Coordinate with Person 1 before changing this file.

    def _show(self, text, tag):
        """Replace the output area's text, coloured by tag ("error" or "success")."""
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("end", text, tag)
        self.output.configure(state="disabled")
