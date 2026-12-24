"""Virtual machine management with QEMU.

QEMU runs in software emulation mode (TCG). Do NOT use -enable-kvm:
KVM is not available on the team's machines.

Team rule: each person writes separate, clearly named functions in their
own section only. Talk to the owner before changing another section.
"""

import os
import json
import subprocess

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
VM_FOLDER = "vms"

def create_disk(config, folder=VM_FOLDER):
    #Create the VM's virtual disk. Returns (True, path) or (False, error)
    name = config["name"]
    if not all(c.isalnum() or c in "-_." for c in name):
        return False, "VM name may only contain letters, digits, '-', '_' and '.'."

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VM_FOLDER = os.path.join(BASE_DIR, "vms")

def create_disk(config, folder=VM_FOLDER):
    #Create the VM's virtual disk. Returns (True, path) or (False, error)
    name = config["name"]
    if not all(c.isalnum() or c in "-_." for c in name):
        return False, "VM name may only contain letters, digits, '-', '_' and '.'."

    path = os.path.join(folder, f"{name}.{config['disk_format']}")
    if os.path.exists(path):
        return False, f"Disk already exists: {path}"

    command = ["qemu-img", "create", "-f", config["disk_format"],
               path, f"{config['disk_size_gb']}G"]
    try:
        os.makedirs(folder, exist_ok=True)
        result = subprocess.run(command, capture_output=True, text=True)
    except OSError as e:
        return False, f"Could not run qemu-img: {e}"

    if result.returncode != 0:
        return False, result.stderr.strip()
    return True, path


def build_qemu_command(config, disk_path):
    #Return the qemu-system-x86_64 command as a list (no KVM)
    # QEMU splits -drive options on commas, so a comma in a path is doubled
    safe_disk = disk_path.replace(",", ",,")
    return [
        "qemu-system-x86_64",
        "-name", config["name"],
        "-m", str(config["ram_mb"]),
        "-smp", str(config["cpus"]),
        "-drive", f"file={safe_disk},format={config['disk_format']}",
        "-cdrom", config["iso_path"],
        "-boot", "d",
    ]


def start_vm(config, disk_path):
    #Start the VM without waiting for it. Returns (True, process) or (False, error)
    log_path = os.path.splitext(disk_path)[0] + ".log"
    try:
        with open(log_path, "w") as log:
            process = subprocess.Popen(build_qemu_command(config, disk_path),
                                       stdout=log, stderr=log)
    except OSError as e:
        return False, f"Could not start QEMU: {e}"

    try:
        process.wait(timeout=1)  # a bad ISO or setting makes QEMU quit at once
    except subprocess.TimeoutExpired:
        return True, process     # still running, so it started

    if process.returncode != 0:
        with open(log_path) as log:
            return False, log.read().strip() or "QEMU exited with an error."
    return True, process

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
    from vm_validation import validate_disk_format, validate_vm_name, validate_vm_settings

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

VM_DISK_DIR = VM_FOLDER                 # folder where VM disk files are saved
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

# ============================================================
# Person 3: open, stop and delete existing VMs
# ============================================================
_running = {}  # VM name -> QEMU process started by this app


def register_vm(config, process):
    """Remember a started VM and save its settings for next time."""
    _running[config["name"]] = process
    with open(os.path.join(VM_FOLDER, config["name"] + ".json"), "w") as f:
        json.dump(config, f, indent=2)


def list_vms():
    """One entry for every disk file in the VM folder, with or without settings."""
    if not os.path.isdir(VM_FOLDER):
        return []
    vms = []
    for filename in sorted(os.listdir(VM_FOLDER)):
        name, ext = os.path.splitext(filename)
        if ext not in VM_DISK_EXTENSIONS:
            continue
        vm = {"ram_mb": 512, "cpus": 1, "iso_path": ""}
        try:
            with open(os.path.join(VM_FOLDER, name + ".json")) as f:
                vm.update(json.load(f))
        except (OSError, ValueError):
            pass  # no saved settings: use the defaults
        path = os.path.join(VM_FOLDER, filename)
        try:
            used = os.path.getsize(path) / 1024 ** 2
        except OSError:
            continue
        process = _running.get(name)
        vm.update(name=name, disk_format=ext[1:], path=path, used_mb=used,
                  running=process is not None and process.poll() is None)
        vms.append(vm)
    return vms


def open_vm(vm):
    """Boot an existing disk (the ISO is used only if the disk cannot boot)."""
    command = build_qemu_command(vm, vm["path"])
    cut = command.index("-cdrom")
    command[cut:] = ["-boot", "order=cd"]
    if os.path.isfile(vm["iso_path"]):
        command += ["-cdrom", vm["iso_path"]]
    log_path = os.path.splitext(vm["path"])[0] + ".log"
    try:
        with open(log_path, "w") as log:
            process = subprocess.Popen(command, stdout=log, stderr=log)
        try:
            process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            _running[vm["name"]] = process
            return True, f"{vm['name']} is running."
        with open(log_path) as log:
            return False, log.read().strip() or "QEMU closed immediately."
    except OSError as e:
        return False, f"Could not start QEMU: {e}"


def stop_vm(vm):
    process = _running.pop(vm["name"], None)
    if process is None or process.poll() is not None:
        return False, f"{vm['name']} is not running."
    process.terminate()
    return True, f"{vm['name']} stopped."


def delete_vm(vm):
    if vm["running"]:
        return False, f"Stop {vm['name']} before deleting it."
    stem = os.path.splitext(vm["path"])[0]
    try:
        os.remove(vm["path"])
        for path in (stem + ".log", stem + ".json"):
            if os.path.exists(path):
                os.remove(path)
    except OSError as e:
        return False, f"Could not delete (is it still open?): {e}"
    return True, f"{vm['name']} deleted."
