# Person 4 (Marwa) – Project Report

## 1. Scope

My assigned Person 4 components (per team split):

| Area | What I own | Files |
|---|---|---|
| VM validation & error handling | Validation rules for missing ISO, RAM/CPU limits, permissions, name/format checks | `vm_validation.py` (whole file) |
| VM manager (Person 4 section) | Validate a full VM config dict; count VM disk files | `vm_manager.py` (`validate_vm_config`, `count_vms`) |
| DockerHub + Pull | Search DockerHub and pull an image | `docker_manager.py` (`search_dockerhub`, `pull_image`, `_count_docker_ids`, `count_local_images`, `count_running_containers`) |
| DockerHub GUI page | Search box, results list, Pull buttons, status messages | `pages/dockerhub_page.py` (whole file) |
| Overview page | Dashboard page loaded by app | `pages/overview_page.py` (assigned; app loads this file) |

I also reviewed the integration points: DockerHub/Overview use my Docker/VM count functions and run slow operations in background threads.

## 2. What I implemented / responsible for

### 2.1 VM validation (`vm_validation.py`)

This module centralizes validation so GUI/VM creation can show clear errors before running QEMU.

Implemented checks:
- **ISO checks** (`validate_iso`): path not empty, ends with `.iso`, file exists, file is readable.
- **Resource limits (dynamic, read from this machine)**: RAM at least 512 MB and at most free RAM (`free_ram_mb()`, `validate_ram`), CPUs 1 to `os.cpu_count()` (`validate_cpus`), disk at least 1 GB and at most free disk space in the target folder (`validate_disk_size`).
- **Permissions/location** (`validate_disk_location`): disk folder must exist and be writable.
- **Name/format checks**: `validate_vm_name` (non-empty, <= 50 chars, safe chars only, not all digits), `validate_disk_format` (`qcow2` or `raw`).
- **Aggregate check** (`validate_vm_settings`): collects all errors and returns `{"success": bool, "errors": [...]}`.

Design choice: return friendly error messages (not exceptions) so the GUI can display them directly.

### 2.2 VM config validation and VM counting (`vm_manager.py`)

- `validate_vm_config(config, disk_dir=".")`
  - accepts a config dict (from interactive input or JSON).
  - checks required keys.
  - validates name/format and delegates resource/file checks to `vm_validation`.
  - builds the expected disk path (`<name>.<format>`) and validates the destination location.
  - returns all errors together.
- `count_vms(vm_dir=VM_DISK_DIR)`
  - counts VM disks by file extension (`.qcow2`, `.raw`).
  - returns a structured success/error result (safe for Overview cards).

### 2.3 DockerHub search/pull and Docker counts (`docker_manager.py`)

- `search_dockerhub(query, limit=10)`
  - validates query is not empty.
  - runs `docker search <query> --limit N --format {{json .}}`.
  - parses JSON lines into `{name, description, stars, official}`.
  - handles Docker missing, timeout, and Docker command errors.
- `pull_image(image_name)`
  - validates image name (non-empty, no spaces, not option-like).
  - runs `docker pull <image>`.
  - uses a longer timeout (300s) because pulls can be slow.
- `_count_docker_ids(command)` helper
  - runs Docker commands that output IDs (`docker images -q`, `docker ps -q`).
  - counts unique non-empty IDs.
- `count_local_images()` / `count_running_containers()`
  - small wrappers used by Overview.

Design choice: return dicts with `success`/`error` for GUI-facing DockerHub/count functions.

### 2.4 DockerHub page (`pages/dockerhub_page.py`)

The page provides a simple GUI for DockerHub:
- Search entry + Search button (also Enter key).
- Scrollable results area.
- For each result: name, official marker, description, stars, and Pull button.
- Status label for progress/success/error.
- Background threads for slow Docker operations.
- Pull guard (`self._pulling`) prevents overlapping pulls.

Also contains a simple card-style `OverviewPage` class (VM/image/container counts) using the count functions.

### 2.5 Overview page (`pages/overview_page.py`)

This is the Overview page the app currently loads. It shows:
- summary cards (VMs, running containers, local images, host disk used)
- charts (container status donut, running-over-time lines, VM disk sizes, largest images)
- auto-refresh every 5 seconds while visible
- background data collection via `collect()`.

## 3. How to explain it in the discussion (short)

- "I handled validation and error handling for VM settings, and the DockerHub/Overview features."
- "For VMs, I check name/format/ISO/RAM/CPU/disk/permissions before QEMU runs, and I return clear error messages."
- "For DockerHub, the GUI calls my `search_dockerhub()` and `pull_image()` functions, which wrap Docker CLI commands and handle empty input, missing Docker, timeouts, and command errors."
- "I used threads in the GUI so Docker search/pull doesn't freeze the CustomTkinter window."

## 4. Testing

Automated unit tests were added in `tests/person 4/test_person4.py` and all passed (16/16).

Manual GUI screenshots are uploaded in `docs/person4/` (see `docs/person4/test_cases.md` and `docs/person4/test_results.md`).

## 5. Issues found / notes

- Found and fixed a real bug while writing tests: `vm_manager.validate_vm_config()` referenced `validate_vm_name`, `validate_disk_format`, and `validate_vm_settings` but did not import them. Fixed with a local import inside `validate_vm_config()`.
- `pages/overview_page.py` has no "Owner: Person 4" comment, but it is assigned to Person 4 in the team split and is the Overview page loaded by the app.
- There is also an `OverviewPage` class inside `pages/dockerhub_page.py`; this can be confusing. The app currently uses `pages/overview_page.py`.

## 6. Limitations

- DockerHub features depend on Docker being installed and internet access.
- Validation checks filesystem permissions/existence but cannot guarantee QEMU/Docker will succeed in every environment.
- Overview charts depend on Docker/QEMU-related data sources; errors are shown in status but some cards may be empty when tools are unavailable.
