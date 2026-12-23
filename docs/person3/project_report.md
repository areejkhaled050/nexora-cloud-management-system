# Project Report: Person 3

**Components:** building and running `qemu-img` and `qemu-system-x86_64` commands, listing and stopping containers, and the Containers page.

## 1. Objectives and implemented features

| Assigned task | Implemented feature | Location |
|---|---|---|
| `qemu-img` and `qemu-system-x86_64` commands | Disk creation, VM start, open, stop, delete | `vm_manager.py`: `create_disk()`, `build_qemu_command()`, `start_vm()`, `list_vms()`, `open_vm()`, `stop_vm()`, `delete_vm()` |
| List Running Containers + Stop Container | List and stop functions | `docker_manager.py` |
| Containers GUI page | Container table with stop and start actions, search, details and logs | `pages/containers_page.py` |

The existing-VM list in `pages/vms_page.py` (Person 1's page) was added to connect these VM functions.

## 2. Technical implementation

- **Commands** are passed to `subprocess` as lists, without a shell.
- **Disk creation** refuses to overwrite an existing disk, because `qemu-img create` would replace it.
- **Running a VM:** `Popen` starts QEMU without blocking the app. If QEMU exits within one second, its error is read from the log file.
- **No KVM:** QEMU uses software emulation, so guests boot slowly.
- **GUI:** Docker calls and opening a VM run in background threads.
- **Containers page:** it uses `list_all_containers()` (running and stopped) and `container_action()`. `list_running_containers()` and `stop_container()` implement the core task as separate functions.

## 3. Testing

15 of 17 automated tests passed with QEMU and Docker simulated. Manual tests with the real tools are listed in [`test_cases.md`](test_cases.md).

## 4. Limitations

- A VM left running when the app closes shows as Stopped after reopening.
- **Stop** powers the VM off immediately, so unsaved guest data is lost.
