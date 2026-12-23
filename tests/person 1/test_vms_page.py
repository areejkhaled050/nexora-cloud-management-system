"""Step 4 tests: make_vm_config() and the Virtual Machines page.
Run from the project folder:  python ~/test_vms_page.py
"""
import os, sys
sys.path.insert(0, os.getcwd())
import vm_manager

results = []
def check(title, cond, detail=""):
    results.append(bool(cond)); print(f"[{'PASS' if cond else 'FAIL'}] {title}" + (f"\n       {detail}" if detail else ""))

# ---- make_vm_config (no GUI) ----
ok, cfg = vm_manager.make_vm_config("alpine-test", "512", "1", "2", "qcow2", "isos/alpine.iso")
check("C1. Form defaults give the config.json format",
      ok and cfg == {"name": "alpine-test", "ram_mb": 512, "cpus": 1, "disk_size_gb": 2,
                     "disk_format": "qcow2", "iso_path": "isos/alpine.iso"}, cfg)
ok, cfg = vm_manager.make_vm_config("  web1 ", " 1024 ", 2, "10", " RAW ", "~/isos/a.iso")
check("C2. Spaces trimmed, numbers as text or int, format case, ~ expanded",
      ok and cfg["name"] == "web1" and cfg["ram_mb"] == 1024 and cfg["cpus"] == 2
      and cfg["disk_format"] == "raw" and not cfg["iso_path"].startswith("~"), cfg)
bad = [("C3. Empty name", ("  ", "512", "1", "2", "qcow2", "x.iso")),
       ("C4. RAM 'abc'", ("vm", "abc", "1", "2", "qcow2", "x.iso")),
       ("C5. CPUs 0", ("vm", "512", "0", "2", "qcow2", "x.iso")),
       ("C6. Disk -5", ("vm", "512", "1", "-5", "qcow2", "x.iso")),
       ("C7. RAM 1.5", ("vm", "1.5", "1", "2", "qcow2", "x.iso")),
       ("C8. Format vmdk", ("vm", "512", "1", "2", "vmdk", "x.iso")),
       ("C9. Empty ISO path", ("vm", "512", "1", "2", "qcow2", " ")),
       ("C10. RAM True (not a number)", ("vm", True, "1", "2", "qcow2", "x.iso"))]
for title, args in bad:
    ok, msg = vm_manager.make_vm_config(*args)
    check(title, not ok, msg)

# ---- The page (GUI) ----
if os.environ.get("DISPLAY"):
    import customtkinter as ctk, theme, main
    theme.apply_theme()
    app = main.App()
    app.show_page("Virtual Machines"); app.update()
    page = app.pages["Virtual Machines"]

    def out():
        return page.output.get("1.0", "end").strip()

    page.name_entry.insert(0, "alpine-test"); page._on_create(); app.update()
    check("G1. Create with defaults shows the settings", out().startswith("VM settings ready:")
          and "ram_mb: 512" in out() and "success" in page.output.tag_names("1.0"), out().splitlines()[0])
    page.ram_entry.delete(0, "end"); page.ram_entry.insert(0, "abc"); page._on_create(); app.update()
    check("G2. RAM 'abc' shows an error", out() == "Error: RAM in MB must be a whole number greater than 0."
          and "error" in page.output.tag_names("1.0"), out())
    page.ram_entry.delete(0, "end"); page.ram_entry.insert(0, "512")
    page.name_entry.delete(0, "end"); page._on_create(); app.update()
    check("G3. Empty name shows an error", out() == "Error: VM name cannot be empty.", out())
    check("G4. Output area is read-only", page.output.cget("state") == "disabled")
    for name, _ in main.PAGES:
        app.show_page(name); app.update()
    app.show_page("Virtual Machines"); app.update()
    check("G5. Switching pages still works", True)
    if len(sys.argv) > 1:
        page.name_entry.insert(0, "alpine-test"); page._on_create(); app.update()
        import subprocess; subprocess.run(["import", "-window", "root", sys.argv[1]])
    app.destroy()
else:
    print("(No display: GUI checks skipped)")

print(f"\n{sum(results)}/{len(results)} tests passed")
