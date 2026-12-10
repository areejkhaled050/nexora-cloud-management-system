# Project Report: Person 1

**Components:** VM configuration with interactive input, Dockerfile creation and image building, and the Virtual Machines GUI page.

---

## 1. Objectives and implemented features

The project breakdown assigns Person 1 three components:

| Assigned task | Implemented feature | Location |
|---|---|---|
| Create VM with interactive input | Terminal prompts that collect the six VM settings, plus the same checks for GUI form values | `vm_manager.py`, Person 1 section: `prompt_vm_config()`, `make_vm_config()` |
| Create Dockerfile + Build Image | Generating a Dockerfile from given settings, and building a Docker image from it | `docker_manager.py`, Person 1 section: `create_dockerfile()`, `build_image()` |
| Virtual Machines GUI page | A form for the VM settings, with ISO file browsing and colour-coded output | `pages/vms_page.py`: `VMsPage` |

The work stays within the Person 1 sections of the shared files, and in Person 1's own page file. Creating the VM disk and starting QEMU belong to Person 3. Validating limits, a missing ISO and permissions belongs to Person 4.

---

## 2. Technical implementation

### 2.1 VM configuration (`vm_manager.py`)

Both functions produce the same settings dictionary, using the key names from `config.json`:

```python
{"name": "alpine-test", "ram_mb": 512, "cpus": 1,
 "disk_size_gb": 2, "disk_format": "qcow2", "iso_path": "isos/alpine.iso"}
```

- **`prompt_vm_config()`** asks for the name, RAM, CPUs, disk size, disk format and ISO path in the terminal.
  - Pressing Enter accepts the defaults (512 MB, 1 CPU, 2 GB, `qcow2`, `isos/alpine.iso`). The name is required.
  - Invalid answers are rejected with a message and asked again.
  - `~` in the ISO path is expanded to the home folder.
  - Ctrl+C or Ctrl+D is passed on to the caller as `KeyboardInterrupt` or `EOFError`.
- **`make_vm_config(...)`** applies the same checks to form values, which may arrive as text. It returns `(True, settings)` or `(False, error message)`.
- **Scope of checks:**
  - These functions check only input types: non-empty text, whole numbers greater than 0, and `qcow2` or `raw`.
  - Limits, whether the ISO exists, and permissions are left to Person 4's validation, so the responsibilities don't overlap.

### 2.2 Dockerfile creation and image building (`docker_manager.py`)

**`create_dockerfile(folder, base_image, run_commands, workdir, copy_files, expose_port, start_command, overwrite)`**

- **Output format:** writes `FROM`, `WORKDIR`, `COPY . .`, one `RUN` line per command, `EXPOSE`, then `CMD`, in that order. `CMD` is written in JSON exec form using `json.dumps()`, from a list of arguments.
- **Input safety:** these are rejected, so no file is written:
  - values containing line breaks
  - a run command ending in `\`
  - a base image containing spaces
  - a port outside 1–65535
  
  This stops a value from adding extra Dockerfile instructions.
- **File safety:**
  - With `overwrite=False`, the file is opened in create-only mode (`"x"`), so an existing Dockerfile is never modified. A partly written new file is deleted.
  - With `overwrite=True`, the content is written to a temporary file first and swapped in with `os.replace()`. The old file stays intact if anything fails.
- **Folders:** the target folder is created if it doesn't exist.

**`build_image(folder, tag)`**

- It first checks that the folder exists, that it contains a Dockerfile, and that the tag isn't empty.
- It then runs `docker build -t <tag> <folder>` through `subprocess.run()` with a list of arguments, without a shell.
- It returns `(True, build output)` or `(False, "Build failed: …")` with Docker's own error text. A separate message covers Docker not being installed.
- It's synchronous, meaning it waits until the build finishes, so a GUI must call it from a background thread.

All public functions return `(ok, result)`, never call `print()` or `input()`, and report expected problems as messages instead of exceptions. A GUI can therefore display the result directly. (`prompt_vm_config()` is the terminal interface and the deliberate exception.)

### 2.3 Virtual Machines GUI page (`pages/vms_page.py`)

- `VMsPage` is a CustomTkinter frame that uses only the shared colours and fonts from `theme.py`. It's registered in `main.py` from the original project skeleton.
- **The form:**
  - text fields for the name, RAM, CPUs, disk size and ISO path
  - a `qcow2`/`raw` drop-down
  - a **Browse…** button, whose file picker is filtered to `.iso` files
  - a **Create VM** button
- **Create VM** calls `make_vm_config()`. The read-only output box then shows either the settings in green or the error in red.
- **Integration point:** `_on_create()` contains a marked comment, "Integration point (Person 3)", showing where Person 3 connects the QEMU command, which should run in a background thread.

### 2.4 Dependencies

Only Python's standard library and CustomTkinter 6.0.0, which was already in `requirements.txt`. Docker Engine is needed at runtime for building images.

---

## 3. Testing approach and results

**Environment:** Ubuntu 24.04.4 LTS (VirtualBox), Python 3.12.3, CustomTkinter 6.0.0, Docker 29.1.3, QEMU 8.2.2.

**Approach:**
- **Automated tests, run together by one runner script.** Typed answers were simulated for the terminal prompts. The form-value and GUI page tests ran with a real display. The Dockerfile tests ran without Docker, including simulated write failures and Docker not being installed. The build tests used real Docker. The runner counts a crashed, missing or incomplete test script as a failure.
- **Manual tests with screenshots,** for the terminal, the GUI, and the Docker create, build and run steps, plus building while the Docker daemon is stopped.

**Results:**

| Component | Tests | Result |
|---|---|---|
| Interactive VM input | V1–V4 | 4/4 passed |
| Form values and Virtual Machines page | C1–C10, G1–G5 | 15/15 passed |
| Dockerfile and Build Image (no Docker) | A1–A22 | 22/22 passed |
| Dockerfile and Build Image (real Docker) | B1a, B1b, B2, B3, B4, B5, B7 | 7/7 passed |
| **Automated total** | | **48/48 passed** |
| Manual tests | M1–M9, B6 | 10/10 passed |

**Note from testing:** during manual test M3, the first build attempt failed because the VM couldn't resolve Docker Hub's address. After the VM's DNS was set to Google DNS, the build succeeded. This was a network setting in the test environment, not a code change.

Full details are in [`test_cases.md`](test_cases.md) (all cases, with expected and actual results) and [`test_results.md`](test_results.md) (the automated report).

---

## 4. Screenshots and evidence

All in [`screenshots/`](screenshots/):

| Screenshot | Shows | Test |
|---|---|---|
| `01_vm_input_terminal.png` | Terminal prompts rejecting invalid input, then the final settings | M1 |
| `02_dockerfile_created.png` | The generated Dockerfile | M2 |
| `03_docker_build.png` | A successful build, and the image in `docker images` | M3 |
| `04_docker_run.png` | The container printing `Hello from Nexora` | M4 |
| `05_vms_page_success.png` | The Virtual Machines page showing the settings | M5 |
| `06_vms_page_error.png` | The page showing an invalid-RAM error | M6 |
| `07_vms_page_browse.png` | The ISO file picker | M7 |
| `M8 — Raw Disk Format.png` | The page accepting the `raw` disk format | M8 |
| `09_docker_daemon_stopped.png` | The build error with Docker stopped, and Docker restarted | B6 |

---

## 5. Limitations

- **No VM boot in this component.** Person 1's code collects and checks the VM settings. It doesn't create the disk or start QEMU, which is Person 3's part, so a real VM boot wasn't tested here. The Create VM button currently shows the settings ready for that step.
- **Input checks only.** Limits such as maximum RAM, whether the ISO exists, and permissions are not checked here. They're Person 4's validation.
- **Docker Build has no GUI yet.** `create_dockerfile()` and `build_image()` are ready to use, but their controls are planned for Person 2's Docker Management page.
- **The build waits and shows no progress.** `build_image()` returns the output only when the build finishes. The caller has to run it in a background thread.
- **Limited set of Dockerfile instructions.** The generator supports `FROM`, `WORKDIR`, `COPY . .`, `RUN`, `EXPOSE` and `CMD`. `COPY` always copies the whole folder.
- **Test scripts aren't in the repository.** The automated test scripts are kept in Person 1's backup, not the repository. The results are documented in `test_results.md`.
