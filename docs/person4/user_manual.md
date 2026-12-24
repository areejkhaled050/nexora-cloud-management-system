# Person 4 – User Manual

## Scope (Marwa / Person 4)
This manual covers the features I am responsible for:

- **DockerHub page** (`pages/dockerhub_page.py`): search DockerHub and pull images.
- **Overview page** (`pages/overview_page.py`): dashboard summary of VMs, containers, images, and host disk usage (this is the Overview page the app loads).
- **VM validation rules** (`vm_validation.py`): checks for VM name, RAM/CPU/disk limits, ISO file, disk format, and disk location.
- **VM manager (my section)** (`vm_manager.py`): `validate_vm_config()` and `count_vms()`.
- **Docker manager (my section)** (`docker_manager.py`): `search_dockerhub()`, `pull_image()`, `count_local_images()`, `count_running_containers()`, and helper `_count_docker_ids()`.

> Note: `pages/dockerhub_page.py` also contains a simpler `OverviewPage` class (cards only). The app currently imports/loads `OverviewPage` from `pages/overview_page.py` (`pages/__init__.py`).

---

## 1. Prerequisites

- Python 3.12+ (project was developed on Python 3.12; it also runs on newer Python versions).
- Project dependencies installed:
  ```bash
  pip install -r requirements.txt
  ```
- Docker installed and running (Docker Desktop on Windows, or Docker Engine on Linux).
- For VM validation features: a valid ISO file and a writable VM disk folder.

Run the app from the project folder:
```bash
python main.py
```

---

## 2. DockerHub Page (search + pull)

**Owner:** Person 4 (`pages/dockerhub_page.py`)

### How to use
1. Open the app and click **DockerHub** in the sidebar.
2. Type an image name in the search box (example: `alpine`, `ubuntu`, `nginx`).
3. Click **Search** or press **Enter**.
4. Results show:
   - image name
   - `(official)` marker when DockerHub marks it official
   - description
   - star count
5. Click **Pull** on a result to download it to your machine.
6. Watch the status line:
   - “Searching DockerHub...” while searching
   - “Found N images.” on success
   - “Pulling 'name'. This can take a few minutes...” while pulling
   - green success message when pull completes
   - red error message when something fails

### What happens behind the scenes
- Search calls `docker_manager.search_dockerhub(query, limit=15)`.
- Pull calls `docker_manager.pull_image(image_name)`.
- Both run in a background thread (`threading.Thread`) so the GUI does not freeze.
- UI updates are scheduled back on the main thread with `self.after(0, ...)`.

### Common errors
| Message / situation | Meaning | What to do |
|---|---|---|
| Search term cannot be empty. | You clicked Search with an empty box. | Type an image name. |
| Docker is not installed. | `docker` command not found. | Install Docker / Docker Desktop and restart terminal/app. |
| Search timed out. Check your internet. | DockerHub search took too long. | Check internet and try again. |
| Pull timed out. Check your internet. | Image download took too long. | Check internet; try a smaller image. |
| Please wait: another pull is still running. | A pull is already in progress. | Wait for the current pull to finish. |

Screenshots:
- [`01_dockerhub_search.png`](01_dockerhub_search.png)
- [`02_dockerhub_pull.png`](02_dockerhub_pull.png)
- [`03_dockerhub_error.png`](03_dockerhub_error.png)

---

## 3. Overview Page (dashboard)

**Assigned to:** Person 4 (`pages/overview_page.py`, loaded by the app)

### How to use
1. Open the app; Overview is the default page (or click **Overview**).
2. The page shows summary cards:
   - Virtual machines (count)
   - Containers running (count)
   - Local images (count)
   - Host disk used (percent)
3. The page shows charts:
   - Container status (running/stopped donut)
   - Running over time (containers and VMs line chart)
   - VM disk files (MB)
   - Largest Docker images (MB)
4. The page refreshes automatically every 5 seconds while visible.
5. If Docker/QEMU data cannot be read, an error message is shown in the status label.

### What happens behind the scenes
- `collect()` gathers data using:
  - `vm_manager.list_vms()`
  - `docker_manager.list_all_containers()`
  - `docker_manager.list_images()`
  - `shutil.disk_usage(".")` for host disk
- Data collection runs in a background thread.
- The page keeps a small history (`self.history`) for the “Running over time” chart.

Screenshot:
- [`04_overview_page.png`](04_overview_page.png)

---

## 4. VM Validation (Person 4 rules)

**Owner:** Person 4 (`vm_validation.py` and Person 4 section in `vm_manager.py`)

These functions are used to check VM settings before creating a VM.

### Validation rules (`vm_validation.py`)
| Field | Rule |
|---|---|
| VM name | not empty, max 50 chars, only letters/numbers/`-`/`_`, cannot be only digits |
| RAM | whole number, at least 512 MB and at most the free RAM on this machine |
| CPUs | whole number, at least 1 and at most `os.cpu_count()` |
| Disk size | whole number, at least 1 GB and at most the free disk space in the VM folder |
| ISO path | not empty, ends with `.iso`, file exists, readable |
| Disk format | `qcow2` or `raw` |
| Disk location | folder exists and is writable |

Main functions:
- `validate_iso(path)`
- `validate_ram(ram_mb)`
- `validate_cpus(cpus)`
- `validate_disk_size(disk_gb)`
- `validate_disk_location(disk_path)`
- `validate_vm_settings(iso_path, ram_mb, cpus, disk_gb, disk_path)` – returns all errors at once.
- `validate_vm_name(name)`
- `validate_disk_format(disk_format)`

### VM manager integration (`vm_manager.py`)
- `validate_vm_config(config, disk_dir=".")`
  - checks config is a dict
  - checks required keys: `name`, `ram_mb`, `cpus`, `disk_size_gb`, `disk_format`, `iso_path`
  - validates name and disk format
  - validates ISO/RAM/CPU/disk size/disk location via `vm_validation.validate_vm_settings(...)`
  - returns: `{"success": True/False, "errors": [...]}`
- `count_vms(vm_dir=VM_DISK_DIR)`
  - counts `.qcow2` and `.raw` files in the VM folder
  - returns `{"success": True, "count": N}` or an error dict

### Quick manual check (terminal)
```bash
python -c "from vm_validation import validate_vm_settings; print(validate_vm_settings('isos/alpine.iso', 512, 1, 2, 'vms/test.qcow2'))"
```

---

## 5. Docker counts (used by Overview)

Functions in `docker_manager.py` (Person 4 section):
- `_count_docker_ids(command)` – runs a Docker command that prints IDs and counts unique IDs.
- `count_local_images()` – counts local images (`docker images -q`).
- `count_running_containers()` – counts running containers (`docker ps -q`).

They return:
- `{"success": True, "count": N}` on success
- `{"success": False, "error": "..."}` on failure

These are used by the Overview page card summary (the simple OverviewPage in `dockerhub_page.py` also uses them).
