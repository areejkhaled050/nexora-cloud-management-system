"""Tests for Person 1's interactive VM input: prompt_vm_config().

Typed answers are simulated, so no keyboard input is needed.
Run from the project folder:  python ~/test_vm_input.py
"""
import builtins
import os
import sys

sys.path.insert(0, os.getcwd())
import vm_manager  # noqa: E402

results = []


def check(title, condition, detail=""):
    results.append(bool(condition))
    print(f"[{'PASS' if condition else 'FAIL'}] {title}" + (f"\n       {detail}" if detail else ""))


def run(answers):
    answer_list = iter(answers)
    builtins.input = lambda prompt="": next(answer_list)
    return vm_manager.prompt_vm_config()


real_print = builtins.print
builtins.print = lambda *a, **k: None  # hide the prompt's own messages
try:
    v1 = run(["alpine-test", "", "", "", "", ""])
    v2 = run(["", "  ", "web-vm", "abc", "-5", "0", "1.5", "1024", "two", "2", "x", "10",
              "vmdk", "qcow2", "isos/test.iso"])
    v3 = run(["vm3", "", "", "", "RAW", "~/isos/alpine.iso"])

    def ctrl_c(prompt=""):
        raise KeyboardInterrupt

    builtins.input = ctrl_c
    try:
        vm_manager.prompt_vm_config()
        v4 = False
    except KeyboardInterrupt:
        v4 = True
finally:
    builtins.print = real_print

check("V1. Name only, Enter for the rest: defaults returned in config.json format",
      v1 == {"name": "alpine-test", "ram_mb": 512, "cpus": 1, "disk_size_gb": 2,
             "disk_format": "qcow2", "iso_path": "isos/alpine.iso"}, str(v1))
check("V2. Invalid answers (empty name, abc, -5, 0, 1.5, two, x, vmdk) are asked again",
      v2["name"] == "web-vm" and v2["ram_mb"] == 1024 and v2["cpus"] == 2
      and v2["disk_size_gb"] == 10 and v2["disk_format"] == "qcow2", str(v2))
check("V3. Format 'RAW' accepted as raw; ~ in ISO path expanded",
      v3["disk_format"] == "raw" and not v3["iso_path"].startswith("~"), str(v3))
check("V4. Ctrl+C raises KeyboardInterrupt to the caller", v4)

print(f"\n{sum(results)}/{len(results)} tests passed")
