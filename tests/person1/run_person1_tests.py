"""Run all of Person 1's automated tests and write the results report.

Run from the project folder:
    cd ~/cloud-management-system
    python ~/run_person1_tests.py

Needs the four test scripts next to this file (in your home folder),
Docker running, and the desktop (for the GUI tests).
Writes: docs/person1/test_results.md
"""
import datetime
import os
import platform
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
GROUPS = [
    ("Interactive VM input (prompt_vm_config)", "test_vm_input.py",
     [f"V{i}" for i in range(1, 5)]),
    ("VM settings from the form (make_vm_config) and Virtual Machines page", "test_vms_page.py",
     [f"C{i}" for i in range(1, 11)] + [f"G{i}" for i in range(1, 6)]),
    ("Dockerfile and Build Image, no Docker needed (Part A)", "test_docker_part_a.py",
     [f"A{i}" for i in range(1, 23)]),
    ("Dockerfile and Build Image, real Docker (Part B)", "test_docker_part_b.py",
     ["B1a", "B1b", "B2", "B3", "B4", "B5", "B7"]),
]


def version(command):
    try:
        out = subprocess.run(command, capture_output=True, text=True)
        return (out.stdout or out.stderr).strip().splitlines()[0]
    except (OSError, IndexError):
        return "not found"


def os_name():
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return platform.platform()


def cell(text):
    return text.replace("|", "\\|").replace("\n", " ").strip()[:160]


def parse(output):
    """Return [(result, title, detail)] from [PASS]/[FAIL] lines."""
    rows = []
    for line in output.splitlines():
        if line.startswith(("[PASS] ", "[FAIL] ")):
            rows.append([line[1:5], line[7:], ""])
        elif rows and line.startswith("       ") and not rows[-1][2]:
            rows[-1][2] = line.strip()
    return rows


try:
    import customtkinter
    ctk_version = customtkinter.__version__
except ImportError:
    ctk_version = "not found"

report = [
    "# Person 1: Automated Test Results",
    "",
    f"- **Date:** {datetime.datetime.now():%Y-%m-%d %H:%M}",
    f"- **OS:** {os_name()}",
    f"- **Python:** {platform.python_version()}",
    f"- **CustomTkinter:** {ctk_version}",
    f"- **Docker:** {version(['docker', '--version'])}",
    f"- **QEMU:** {version(['qemu-img', '--version'])}",
    "",
]
total = passed = 0

for title, script, expected_ids in GROUPS:
    print(f"\n=== {title} ===")
    script_path = os.path.join(HERE, script)
    if os.path.isfile(script_path):
        process = subprocess.run([sys.executable, script_path],
                                 capture_output=True, text=True, cwd=os.getcwd())
        output = process.stdout + process.stderr
        exit_code = process.returncode
    else:
        output, exit_code = f"Script not found: {script_path}", None
    print(output.strip())
    rows = parse(output)

    # A crashed or incomplete script must never count as passed.
    if exit_code != 0:
        reason = "script not found" if exit_code is None else f"script exited with code {exit_code}"
        last_line = output.strip().splitlines()[-1] if output.strip() else ""
        rows.append(["FAIL", f"Script run ({reason})", last_line])
    reported = {r[1].split(".")[0] for r in rows}
    for test_id in expected_ids:
        if test_id not in reported:
            rows.append(["FAIL", f"{test_id}. Missing: no result reported", ""])

    group_passed = sum(1 for r in rows if r[0] == "PASS")
    total += len(rows)
    passed += group_passed
    report += [f"## {title}", "", f"Script: `{script}`. Result: **{group_passed}/{len(rows)} passed**", "",
               "| Test | Result | Details |", "|---|---|---|"]
    report += [f"| {cell(t)} | {r} | {cell(d)} |" for r, t, d in rows]
    for row in rows:
        if row[0] == "FAIL" and ("Missing" in row[1] or "Script run" in row[1]):
            print(f"[FAIL] {row[1]}")
    report.append("")

report.insert(9, f"**Overall: {passed}/{total} automated tests passed**\n")
os.makedirs("docs/person1", exist_ok=True)
with open("docs/person1/test_results.md", "w", encoding="utf-8") as f:
    f.write("\n".join(report))

print(f"\nOVERALL: {passed}/{total} automated tests passed")
print("Report written to docs/person1/test_results.md")
