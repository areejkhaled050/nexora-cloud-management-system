# Person 1: Test Cases

**Components tested:** Interactive VM Creation (`prompt_vm_config`), Dockerfile + Build Image (`create_dockerfile`, `build_image`) and the Virtual Machines GUI page (`make_vm_config`, `pages/vms_page.py`).

**Environment:** Ubuntu 24.04.4 LTS in VirtualBox, Python 3.12.3, CustomTkinter 6.0.0, Docker 29.1.3, QEMU 8.2.2 (software emulation, TCG).

**How results are recorded:**
- **Automated tests** are run with `run_person1_tests.py`. Their actual results are written to [`test_results.md`](test_results.md).
- **Manual tests** were done by hand. Their actual results are recorded in the tables below, and the matching screenshots are in [`screenshots/`](screenshots/).

**Not tested here (other members' parts):** creating the disk and starting QEMU (Person 3), and checking the ISO exists, RAM/CPU limits and permissions (Person 4).

---

## 1. Interactive VM Creation: `prompt_vm_config()`

### Automated (`test_vm_input.py`)

| ID | Input | Expected result |
|---|---|---|
| V1 | Name `alpine-test`, Enter for everything else | `{name: alpine-test, ram_mb: 512, cpus: 1, disk_size_gb: 2, disk_format: qcow2, iso_path: isos/alpine.iso}` |
| V2 | Empty name, `abc`/`-5`/`0`/`1.5` for RAM, `two` for CPUs, `x` for disk, `vmdk` for format, then valid values | Each invalid answer is asked again; the valid values are returned |
| V3 | Format `RAW`, ISO path `~/isos/alpine.iso` | `disk_format: raw`; `~` expanded to the home folder |
| V4 | Ctrl+C at a question | `KeyboardInterrupt` passed to the caller |

### Manual

| ID | Steps | Expected result | Actual result | Pass/Fail | Screenshot |
|---|---|---|---|---|---|
| M1 | Run `python -c "import vm_manager; print(vm_manager.prompt_vm_config())"`. Type an empty name, then `alpine-test`, then `abc` for RAM, then Enter for the rest | Empty name and `abc` are rejected with a message and asked again; the final settings dict is printed | Empty VM name and invalid RAM were rejected and asked again; then `alpine-test` was accepted with the defaults: 512 MB RAM, 1 CPU, 2 GB disk, `qcow2`, `isos/alpine.iso` | Pass | `01_vm_input_terminal.png` |

---

## 2. Dockerfile + Build Image: `create_dockerfile()` and `build_image()`

### Automated, no Docker needed (`test_docker_part_a.py`)

| ID | Input | Expected result |
|---|---|---|
| A1 | Base image `alpine:latest` only | Dockerfile contains only `FROM alpine:latest` |
| A2 | All options (workdir, copy, two run commands, port 5000, start command) | `FROM`, `WORKDIR`, `COPY`, two `RUN` lines, `EXPOSE`, `CMD` in JSON form, in that order |
| A3 | Start command with quotes `say "hi"` | Quotes escaped correctly in `CMD` |
| A4 | Folder that does not exist | Folder created; full Dockerfile path returned |
| A5–A6 | Run command containing a line break / carriage return (injection attempt) | Rejected; no file written |
| A7 | Run command ending with `\` | Rejected; no file written |
| A8 | Line break in workdir | Rejected; no file written |
| A9 | Empty run command | Rejected; no file written |
| A10 | Run commands given as text instead of a list | Rejected; no file written |
| A11 | Port `0`, `70000`, `"8080; RUN x"`, `True` | All rejected; no file written |
| A12 | Start command `[]`, `"python app.py"`, `["python", ""]` | All rejected; no file written |
| A13 | Base image empty, spaces only, `alpine AS evil`, `None` | All rejected; no file written |
| A14 | Port given as text `"8080"` | Accepted: `EXPOSE 8080` |
| A15 | Existing Dockerfile, `overwrite=False` | Error returned; existing file unchanged |
| A16 | Existing Dockerfile, `overwrite=True` | File replaced; no temporary files left |
| A17 | Simulated failure while replacing | Old Dockerfile intact; temporary file removed |
| A18 | Simulated failure while writing a new file | No partial Dockerfile left |
| A19 | `build_image` with a folder that does not exist | `(False, "Folder not found: …")` |
| A20 | `build_image` with a folder without a Dockerfile | `(False, "No Dockerfile found in …")` |
| A21 | `build_image` with an empty tag | `(False, "Image tag must not be empty.")` |
| A22 | `build_image` when Docker is not installed | `(False, "Docker is not installed or not in PATH.")` |

### Automated, real Docker (`test_docker_part_b.py`)

| ID | Input | Expected result |
|---|---|---|
| B1a | Create a Dockerfile: `alpine:latest`, one `RUN`, `CMD ["echo", "Person 1 build test OK"]` | `(True, path)` |
| B1b | Build it as `p1-test:1.0` | `(True, build output)`; image exists |
| B2 | Run the built image | Prints `Person 1 build test OK` |
| B3 | Base image that does not exist | `(False, "Build failed: …")` with Docker's error |
| B4 | Invalid tag `Bad Tag` | `(False, "Build failed: …")` with Docker's error |
| B5 | Failing run command `exit 1` | `(False, "Build failed: …")` with Docker's error |
| B7 | Cleanup | Test images and folder removed |

### Manual

| ID | Steps | Expected result | Actual result | Pass/Fail | Screenshot |
|---|---|---|---|---|---|
| M2 | Create a demo Dockerfile and show its contents (command in the instructions) | Dockerfile with `FROM`, `RUN`, `CMD` lines | `/tmp/nexora_demo/Dockerfile` created with `FROM`, `RUN` and `CMD` instructions | Pass | `02_dockerfile_created.png` |
| M3 | Build the demo image and list it with `docker images` | `(True, …)`, and `nexora-demo:1.0` appears in the list | `nexora-demo:1.0` built successfully. Note: the first attempt hit a DNS resolution problem in the VM; after switching the VM to Google DNS, the build succeeded | Pass | `03_docker_build.png` |
| M4 | Run the demo image | Prints `Hello from Nexora` | Printed `Hello from Nexora` | Pass | `04_docker_run.png` |
| B6 | Stop Docker, call `build_image`, restart Docker | `(False, "Build failed: … Docker daemon …")`; Docker `active` again afterwards | `build_image()` returned the expected Docker daemon connection error; Docker was restarted successfully afterwards | Pass | `09_docker_daemon_stopped.png` |

---

## 3. Virtual Machines GUI page

### Automated (`test_vms_page.py`)

| ID | Input | Expected result |
|---|---|---|
| C1 | Form defaults with name `alpine-test` | Settings dict in the `config.json` format |
| C2 | Extra spaces, numbers as text, format `RAW`, `~` in path | Spaces trimmed, numbers converted, `raw`, `~` expanded |
| C3 | Empty name | `VM name cannot be empty.` |
| C4 | RAM `abc` | `RAM in MB must be a whole number greater than 0.` |
| C5 | CPUs `0` | `Number of CPUs must be a whole number greater than 0.` |
| C6 | Disk `-5` | `Disk size in GB must be a whole number greater than 0.` |
| C7 | RAM `1.5` | Rejected (whole numbers only) |
| C8 | Format `vmdk` | `Disk format must be qcow2 or raw.` |
| C9 | Empty ISO path | `ISO path cannot be empty.` |
| C10 | RAM `True` | Rejected (not a number) |
| G1 | Page: name `alpine-test`, click Create VM | Settings shown in green |
| G2 | Page: RAM `abc`, click Create VM | Error shown in red |
| G3 | Page: empty name, click Create VM | Error shown in red |
| G4 | Page: output area | Read-only |
| G5 | Switch through all sidebar pages and back | Navigation keeps working |

### Manual

| ID | Steps | Expected result | Actual result | Pass/Fail | Screenshot |
|---|---|---|---|---|---|
| M5 | `python main.py` → Virtual Machines → name `alpine-test` → Create VM | Green "VM settings ready" with all six settings | All VM settings were displayed after clicking Create VM | Pass | `05_vms_page_success.png` |
| M6 | Set RAM to `abc` → Create VM | Red error: RAM must be a whole number greater than 0 | The expected validation error was displayed for `abc` | Pass | `06_vms_page_error.png` |
| M7 | Click Browse… | File picker opens, filtered to ISO images | File picker opened, filtered to ISO images. No file was selected | Pass | `07_vms_page_browse.png` |
| M8 | Set disk format to `raw` → Create VM | Output shows `disk_format: raw` | `raw` was accepted and the output showed `disk_format: raw` | Pass | `M8 — Raw Disk Format.png` |
| M9 | Switch between Virtual Machines and Docker Management, in both directions | Navigation works in both directions without crashing | Navigation between Virtual Machines and Docker Management worked in both directions without crashing | Pass | (none) |

---

## Automated test summary

| Group | IDs | Result |
|---|---|---|
| Interactive VM input | V1–V4 | 4/4 passed |
| VM settings from the form and Virtual Machines page | C1–C10, G1–G5 | 15/15 passed (GUI tests G1–G5 ran, not skipped) |
| Dockerfile and Build Image, no Docker needed | A1–A22 | 22/22 passed |
| Dockerfile and Build Image, real Docker | B1a, B1b, B2, B3, B4, B5, B7 | 7/7 passed |
| **Total** | | **48/48 passed** |

**Manual tests:** M1–M9 and B6, all passed (10/10).

Automated results were generated by `run_person1_tests.py`; the detailed report is in [`test_results.md`](test_results.md).
