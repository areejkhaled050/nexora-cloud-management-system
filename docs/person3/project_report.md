# Project Report: Person 3

**Components:** building and running `qemu-img` and `qemu-system-x86_64` commands, listing and stopping containers, the Containers page, and the Monitoring page.

## 1. Objectives and implemented features

| Assigned task | Implemented feature | Location |
|---|---|---|
| `qemu-img` and `qemu-system-x86_64` commands | Disk creation, VM start, open, stop, delete | `vm_manager.py`: `create_disk()`, `build_qemu_command()`, `start_vm()`, `list_vms()`, `open_vm()`, `stop_vm()`, `delete_vm()` |
| List Running Containers + Stop Container | List and stop functions | `docker_manager.py` |
| Containers GUI page | Container table with stop and start actions, search, details and logs | `pages/containers_page.py` |
| Monitoring GUI page | Live CPU, RAM, disk and network charts, and alerts | `pages/monitor_page.py` |

The existing-VM list in `pages/vms_page.py` (Person 1's page) was added to connect these VM functions.

## 2. Technical implementation

- **Commands** are passed to `subprocess` as lists, without a shell.
- **Disk creation** refuses to overwrite an existing disk, because `qemu-img create` would replace it.
- **Running a VM:** `Popen` starts QEMU without blocking the app. If QEMU exits within one second, its error is read from the log file.
- **No KVM:** QEMU uses software emulation, so guests boot slowly.
- **GUI:** Docker calls and opening a VM run in background threads.
- **Containers page:** it uses `list_all_containers()` (running and stopped) and `container_action()`. `list_running_containers()` and `stop_container()` implement the core task as separate functions.
- **Monitoring page:** `psutil` readings update every second, and each chart keeps the last 60. Running containers are checked every 5 seconds in a background thread.
- **Alerts:** raised when CPU, RAM or disk reaches 90%, and again only after it drops below 85%, which avoids repeated alerts. A container that leaves the running list also raises one.

## 3. Testing

15 of 17 automated tests passed with QEMU and Docker simulated. The Monitoring page was tested separately: 4 of 4 tests passed with Docker and the system readings faked. Manual tests with the real tools are listed in [`test_cases.md`](test_cases.md).

## 4. Limitations

- A VM left running when the app closes shows as Stopped after reopening.
- **Stop** powers the VM off immediately, so unsaved guest data is lost.
- Alerts are not saved after the app closes.
- Pop-ups appear in the same place, so simultaneous alerts cover each other. The Alerts box lists them all.
- A container that stops and restarts between two checks is not detected.
- The Monitoring page needs `psutil`, which is missing from `requirements.txt`.
