import ctypes
import os
import shutil

# Limits live here. The maximums are read from this computer when checking.
MIN_RAM_MB = 512
MIN_CPUS = 1
MIN_DISK_GB = 1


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


def _to_int(value):
    """Turn a value into a whole number, or return None if it isn't one."""
    try:
        return int(str(value).strip())
    except ValueError:
        return None


def validate_iso(path):
    """Check the ISO file. Returns an error message, or None if OK."""
    path = str(path).strip()
    if not path:
        return "ISO path cannot be empty."
    if not path.lower().endswith(".iso"):
        return "The file must end with .iso."
    if not os.path.isfile(path):
        return f"ISO file not found: {path}"
    if not os.access(path, os.R_OK):
        return f"No permission to read the ISO file: {path}"
    return None


def validate_ram(ram_mb):
    """Check the RAM amount (in MB). Returns an error message, or None."""
    ram = _to_int(ram_mb)
    if ram is None:
        return "RAM must be a whole number (in MB)."
    high = free_ram_mb()
    if ram < MIN_RAM_MB or ram > high:
        return f"RAM must be at least {MIN_RAM_MB} MB and at most {high} MB (free now)."
    return None


def validate_cpus(cpus):
    """Check the CPU count. Returns an error message, or None."""
    count = _to_int(cpus)
    if count is None:
        return "CPU count must be a whole number."
    high = os.cpu_count() or 1
    if count < MIN_CPUS or count > high:
        return f"CPU count must be between {MIN_CPUS} and {high}."
    return None


def validate_disk_size(disk_gb, folder="."):
    """Check the disk size (in GB). Returns an error message, or None."""
    size = _to_int(disk_gb)
    if size is None:
        return "Disk size must be a whole number (in GB)."
    folder = folder if os.path.isdir(folder) else "."
    high = shutil.disk_usage(folder).free // 1024 ** 3
    if size < MIN_DISK_GB or size > high:
        return f"Disk size must be at least {MIN_DISK_GB} GB and at most {high} GB (free now)."
    return None


def validate_disk_location(disk_path):
    """Check we can create the VM disk file there. Returns an error or None."""
    disk_path = str(disk_path).strip()
    if not disk_path:
        return "Disk file path cannot be empty."
    folder = os.path.dirname(os.path.abspath(disk_path))
    if not os.path.isdir(folder):
        return f"Folder does not exist: {folder}"
    if not os.access(folder, os.W_OK):
        return f"No permission to write in folder: {folder}"
    return None


def validate_vm_settings(iso_path, ram_mb, cpus, disk_gb, disk_path):
    """Run every check and return all the problems at once."""
    results = [
        validate_iso(iso_path),
        validate_ram(ram_mb),
        validate_cpus(cpus),
        validate_disk_size(disk_gb, os.path.dirname(os.path.abspath(disk_path))),
        validate_disk_location(disk_path),
    ]
    errors = [message for message in results if message]
    return {"success": len(errors) == 0, "errors": errors}


ALLOWED_DISK_FORMATS = ("qcow2", "raw")


def validate_vm_name(name):
    """Check the VM name. Returns an error message, or None if OK."""
    name = str(name).strip()
    if not name:
        return "VM name cannot be empty."
    if len(name) > 50:
        return "VM name must be 50 characters or fewer."
    for ch in name:
        if not ((ch.isascii() and ch.isalnum()) or ch in "-_"):
            return "VM name can only contain letters, numbers, - and _."
    if name.isdigit():
        return "VM name cannot be a number."
    return None


def validate_disk_format(disk_format):
    """Check the disk format. Returns an error message, or None if OK."""
    if str(disk_format).strip().lower() not in ALLOWED_DISK_FORMATS:
        return "Disk format must be one of: qcow2, raw."
    return None