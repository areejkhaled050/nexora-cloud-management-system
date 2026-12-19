"""Virtual machine management with QEMU.

QEMU runs in software emulation mode (TCG). Do NOT use -enable-kvm:
KVM is not available on the team's machines.

Team rule: each person writes separate, clearly named functions in their
own section only. Talk to the owner before changing another section.
"""

import os
import json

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


def make_vm_config(name, ram_mb, cpus, disk_size_gb, disk_format, iso_path):
    """Turn form values (for example from the GUI) into a VM settings dict.

    Applies the same type checks as prompt_vm_config(): the name and ISO
    path must not be empty, RAM, CPUs and disk size must be whole numbers
    greater than 0, and the disk format must be "qcow2" or "raw". Limits
    such as maximum RAM and whether the ISO exists are checked later by
    Person 4's validation.

    Args:
        name, ram_mb, cpus, disk_size_gb, disk_format, iso_path: values as
        typed in a form. Numbers may be given as text, for example "512".

    Returns:
        tuple: (True, settings dict in the config.json format) or
        (False, error message).
    """
    if not isinstance(name, str) or not name.strip():
        return False, "VM name cannot be empty."

    numbers = {}
    for key, label, value in (("ram_mb", "RAM in MB", ram_mb),
                              ("cpus", "Number of CPUs", cpus),
                              ("disk_size_gb", "Disk size in GB", disk_size_gb)):
        if isinstance(value, bool):
            return False, f"{label} must be a whole number greater than 0."
        text = str(value).strip()
        if not text.isdigit() or int(text) <= 0:
            return False, f"{label} must be a whole number greater than 0."
        numbers[key] = int(text)

    disk_format = str(disk_format).strip().lower()
    if disk_format not in ("qcow2", "raw"):
        return False, "Disk format must be qcow2 or raw."

    if not isinstance(iso_path, str) or not iso_path.strip():
        return False, "ISO path cannot be empty."

    return True, {
        "name": name.strip(),
        "ram_mb": numbers["ram_mb"],
        "cpus": numbers["cpus"],
        "disk_size_gb": numbers["disk_size_gb"],
        "disk_format": disk_format,
        "iso_path": os.path.expanduser(iso_path.strip()),
    }


# ============================================================
# Person 2: Create VM from a config file (JSON)
# ============================================================
# This section only READS and CHECKS THE STRUCTURE of the JSON file.
# Value limits and ISO validation belong to Person 4.
# Running QEMU commands belongs to Person 3.

CONFIG_FIELDS = {
    "name": str,
    "ram_mb": int,
    "cpus": int,
    "disk_size_gb": int,
    "disk_format": str,
    "iso_path": str,
}

ALLOWED_DISK_FORMATS = ("qcow2", "raw")


class ConfigError(ValueError):
    """Error raised when the VM config file has invalid content."""


def load_vm_config(path):
    """Read a VM config JSON file and return a checked dictionary."""

    path = os.path.expanduser(str(path).strip())

    if not path:
        raise ConfigError("No config file path was given.")

    if not os.path.isfile(path):
        raise ConfigError(f"Config file not found: {path}")

    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

    except json.JSONDecodeError as e:
        raise ConfigError(
            f"Config file is not valid JSON "
            f"(line {e.lineno}, column {e.colno}): {e.msg}"
        )

    except PermissionError:
        raise ConfigError(f"No permission to read the config file: {path}")

    except UnicodeDecodeError:
        raise ConfigError("Config file is not a UTF-8 text file.")

    except OSError as e:
        raise ConfigError(f"Cannot read the config file: {e.strerror or e}")

    if not isinstance(data, dict):
        raise ConfigError("Config file must contain one JSON object.")

    missing = [key for key in CONFIG_FIELDS if key not in data]

    if missing:
        raise ConfigError(
            "Missing field(s) in config file: " + ", ".join(missing)
        )

    for key, expected in CONFIG_FIELDS.items():
        value = data[key]

        if isinstance(value, bool) or not isinstance(value, expected):
            raise ConfigError(
                f"Field '{key}' has an invalid data type."
            )

    cfg = {key: data[key] for key in CONFIG_FIELDS}

    cfg["name"] = cfg["name"].strip()
    cfg["disk_format"] = cfg["disk_format"].strip().lower()
    cfg["iso_path"] = os.path.expanduser(cfg["iso_path"].strip())

    if not cfg["name"]:
        raise ConfigError("Field 'name' cannot be empty.")

    if not all(c.isalnum() or c in "-_." for c in cfg["name"]):
        raise ConfigError(
            "Field 'name' may only contain letters, digits, '-', '_' and '.'."
        )

    if cfg["disk_format"] not in ALLOWED_DISK_FORMATS:
        raise ConfigError(
            "Field 'disk_format' must be one of: "
            + ", ".join(ALLOWED_DISK_FORMATS)
        )

    if not cfg["iso_path"]:
        raise ConfigError("Field 'iso_path' cannot be empty.")

    if not os.path.isabs(cfg["iso_path"]):
        cfg["iso_path"] = os.path.normpath(
            os.path.join(
                os.path.dirname(os.path.abspath(path)),
                cfg["iso_path"]
            )
        )

    return cfg


def create_vm_from_config(path, validate=None, build=None):
    """Create a VM using settings loaded from a JSON config file."""

    cfg = load_vm_config(path)

    if validate is not None:
        validate(cfg)

    if build is not None:
        return build(cfg)

    return cfg


# ============================================================
# Person 3: Build and run qemu-img and qemu-system-x86_64 commands
# ============================================================


# ============================================================
# Person 4: Validation and error handling
#           (missing ISO, RAM/CPU limits, permissions)
# ============================================================
