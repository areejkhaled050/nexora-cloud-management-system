"""Actions for the selected image: run, inspect, history, tag, delete, prune."""
import subprocess
from tkinter import messagebox

import customtkinter as ctk

import theme
from .ui import in_background


def docker(*args):
    try:
        r = subprocess.run(["docker", *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired) as error:
        return False, f"Could not run Docker: {error}"
    return r.returncode == 0, (r.stdout if r.returncode == 0 else r.stderr).strip()


def add_image_actions(page, box):
    bar = ctk.CTkFrame(box, fg_color="transparent")
    bar.pack(side="bottom", fill="x", padx=18, pady=(0, 16))

    def selected():
        picked = page.tree.selection()
        if not picked:
            messagebox.showinfo("Nexora", "Select an image in the table first.")
            return None
        repo, tag, image_id = [str(v) for v in page.tree.item(picked[0], "values")][:3]
        return image_id if "<none>" in (repo, tag) else f"{repo}:{tag}"

    def start(args, done):
        in_background(page, lambda: docker(*args), done)

    def report(success):
        def done(result):
            ok, text = result
            if ok:
                messagebox.showinfo("Nexora", success)
                page.refresh()
            else:
                messagebox.showerror("Docker", text)
        return done

    def show(title, result):
        ok, text = result
        window = ctk.CTkToplevel(page)
        window.title(title)
        window.geometry("820x520")
        view = ctk.CTkTextbox(window, font=theme.mono_font(), wrap="none",
                              fg_color=theme.PANEL, text_color=theme.TEXT)
        view.pack(fill="both", expand=True, padx=12, pady=12)
        view.insert("1.0", text)
        view.configure(state="disabled")
        window.after(100, window.lift)

    def view(command):
        ref = selected()
        if ref:
            start((*command, ref), lambda r: show(f"{command[-1].title()}: {ref}", r))

    def run():
        ref = selected()
        if ref:
            start(("run", "-d", ref), report(f"Started a container from {ref}."))

    def tag():
        ref = selected()
        if not ref:
            return
        name = ctk.CTkInputDialog(title="Tag image", text=f"New name:tag for {ref}").get_input()
        if name and name.strip() and not name.strip().startswith("-"):
            start(("tag", ref, name.strip()), report(f"Tagged as {name.strip()}."))

    def delete():
        ref = selected()
        if not ref or not messagebox.askyesno("Delete image", f"Delete {ref}?"):
            return

        def done(result):
            ok, text = result
            in_use = "being used" in text or "must be forced" in text
            if not ok and in_use and messagebox.askyesno(
                    "Image in use", f"{text}\n\nForce delete? Containers are not removed."):
                start(("rmi", "-f", ref), report(f"Deleted {ref}."))
            else:
                report(f"Deleted {ref}.")(result)

        start(("rmi", ref), done)

    def prune():
        if messagebox.askyesno("Prune", "Delete all dangling (untagged, unused) images?"):
            start(("image", "prune", "-f"), report("Dangling images removed."))

    for text, command, make in (
            ("▶  Run", run, theme.primary_button),
            ("Inspect", lambda: view(("image", "inspect")), theme.ghost_button),
            ("History", lambda: view(("history",)), theme.ghost_button),
            ("Tag", tag, theme.ghost_button),
            ("Delete", delete, theme.danger_button),
            ("Prune unused", prune, theme.ghost_button)):
        make(bar, text, command, width=100).pack(side="left", padx=(0, 8))
