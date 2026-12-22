"""Virtual machine management with QEMU.

QEMU runs in software emulation mode (TCG). Do NOT use -enable-kvm:
KVM is not available on the team's machines.

Team rule: each person writes separate, clearly named functions in their
own section only. Talk to the owner before changing another section.
"""

import os

from vm_validation import (
    validate_disk_format,
    validate_vm_name,
    validate_vm_settings,
)

# ============================================================
# Person 1: Create VM with interactive input
# ============================================================

def prompt_vm_config():
    """Ask the user for the VM settings in the terminal.

    Press Enter to accept the default shown in [brackets]. This function
    only checks that each answer has the right type (text, a whole number
    greater than 0, or one of the listed choices). Limits such as maximum
    RAM and whether the ISO exists are checked later by Person 4's
    validation.

    Returns:
        dict: VM settings in the same format as config.json, for example
        {"name": "alpine-test", "ram_mb": 512, "cpus": 1,
         "disk_size_gb": 2, "disk_format": "qcow2",
         "iso_path": "isos/alpine.iso"}

    Raises:
        KeyboardInterrupt or EOFError if the user presses Ctrl+C or Ctrl+D.
    """
    print("\n=== Create a new virtual machine ===")
    print("Press Enter to accept the value in [brackets].\n")
    return {
        "name": _prompt_text("VM name"),
        "ram_mb": _prompt_positive_int("RAM in MB", default=512),
        "cpus": _prompt_positive_int("Number of CPUs", default=1),
        "disk_size_gb": _prompt_positive_int("Disk size in GB", default=2),
        "disk_format": _prompt_choice("Disk format", ["qcow2", "raw"], default="qcow2"),
        "iso_path": os.path.expanduser(_prompt_text("ISO path", default="isos/alpine.iso")),
    }


def _prompt_text(label, default=None):
    """Ask until the user types something, or accepts the default."""
    hint = f" [{default}]" if default is not None else ""
    while True:
        answer = input(f"{label}{hint}: ").strip()
        if answer:
            return answer
        if default is not None:
            return default
        print(f"  {label} cannot be empty. Please try again.")


def _prompt_positive_int(label, default):
    """Ask until the user enters a whole number greater than 0."""
    while True:
        answer = _prompt_text(label, default=str(default))
        if answer.isdigit() and int(answer) > 0:
            return int(answer)
        print(f"  Please enter a whole number greater than 0 (for example {default}).")


def _prompt_choice(label, choices, default):
    """Ask until the user picks one of the allowed choices."""
    options = "/".join(choices)
    while True:
        answer = _prompt_text(f"{label} ({options})", default=default).lower()
        if answer in choices:
            return answer
        print(f"  Please choose one of: {', '.join(choices)}.")


# ============================================================
# Person 2: Create VM from a config file (JSON)
# ============================================================


# ============================================================
# Person 3: Build and run qemu-img and qemu-system-x86_64 commands
# ============================================================


# ============================================================
# Person 4: Validation and error handling
#           (missing ISO, RAM/CPU limits, permissions)
# ============================================================

def validate_vm_config(config, disk_dir="."):
    """Check a VM settings dictionary before the VM is created.

    config is the dictionary from prompt_vm_config() or from a JSON file:
    {"name", "ram_mb", "cpus", "disk_size_gb", "disk_format", "iso_path"}.
    disk_dir is the folder where the VM disk file will be created.

    Returns {"success": True/False, "errors": [list of messages]}.
    """
    if not isinstance(config, dict):
        return {"success": False, "errors": ["VM settings must be a dictionary."]}

    required = ["name", "ram_mb", "cpus", "disk_size_gb", "disk_format", "iso_path"]
    missing = [key for key in required if key not in config]
    if missing:
        return {"success": False,
                "errors": [f"Missing setting: {key}" for key in missing]}

    errors = []
    for problem in (validate_vm_name(config["name"]),
                    validate_disk_format(config["disk_format"])):
        if problem:
            errors.append(problem)

    disk_name = f"{str(config['name']).strip()}.{str(config['disk_format']).strip().lower()}"
    disk_path = os.path.join(disk_dir, disk_name)

    result = validate_vm_settings(
        config["iso_path"], config["ram_mb"], config["cpus"],
        config["disk_size_gb"], disk_path)
    errors.extend(result["errors"])

    return {"success": len(errors) == 0, "errors": errors}

VM_DISK_DIR = "vms"                    # folder where VM disk files are saved
VM_DISK_EXTENSIONS = (".qcow2", ".raw")


def count_vms(vm_dir=VM_DISK_DIR):
    """Count the VMs by counting the disk files in the VM folder."""
    if not os.path.isdir(vm_dir):
        return {"success": True, "count": 0}
    try:
        names = os.listdir(vm_dir)
    except OSError as error:
        return {"success": False, "error": f"Cannot read the VM folder: {error}"}
    count = sum(1 for name in names if name.lower().endswith(VM_DISK_EXTENSIONS))
    return {"success": True, "count": count}