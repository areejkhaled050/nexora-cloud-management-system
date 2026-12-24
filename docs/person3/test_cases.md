# Person 3: Test Cases

**Components tested:** QEMU disk and VM commands, container list and stop, Monitoring page.

Automated results are in [`test_results.md`](test_results.md).

## QEMU commands and VM actions (`test_qemu.py`)

| ID | Input | Expected result |
|---|---|---|
| Q1 | Create a 2 GB qcow2 disk | Runs `qemu-img create -f qcow2 <path> 2G` |
| Q2 | Create a disk that already exists | Error; `qemu-img` not run |
| Q3 | Build the start command | Correct RAM, CPUs and drive; no KVM |
| Q4 | Disk file with no saved settings | Listed with 512 MB, Stopped |
| Q5 | Open a VM, then stop it | Shows Running; process is terminated |
| Q6 | Open when QEMU is missing | Error message, no crash |
| Q7 | Delete a stopped VM | Disk removed from the list |
| Q8 | Delete a running VM | Refused; disk kept |

## Containers (`test_containers.py`)

| ID | Input | Expected result |
|---|---|---|
| C1 | List running containers | Container returned; uses `docker ps` |
| C2 | No containers | Empty list |
| C3 | Unreadable Docker output | `DockerError` |
| C4 | Stop a container | Runs `docker stop`; success |
| C5 | Empty ID or `--all` | Rejected; Docker not run |
| C6 | Unknown container | Docker's error returned |
| C7 | List all containers (GUI page) | Stopped state and port `8080:80` read correctly |
| C8 | Stop from the GUI page | Runs `docker stop -- <id>` |
| C9 | Docker not installed | `DockerError` |

## Monitoring page (`test_monitor_page.py`)

| ID | Input | Expected result |
|---|---|---|
| N1 | Read running container names; Docker missing | Names returned; no result when Docker is missing |
| N2 | CPU reading of 42% | Chart label shows `CPU   42%` |
| N3 | CPU 95, 96, 87, 95, then 84, 90 | One alert while high; a second after dropping below 85% |
| N4 | `web` leaves the running list, with one failed Docker check | Alert for `web` only |

## Manual tests (real QEMU and Docker)

| ID | Steps | Expected result | Actual result | Pass/Fail | Screenshot |
|---|---|---|---|---|---|
| M1 | Create a VM from the Virtual Machines page | Disk created and QEMU window opens | | | `01_vm_create.png` |
| M2 | Click **Open** on an existing VM | QEMU window opens; status Running | | | `02_vm_open.png` |
| M3 | Click **Stop** | VM powers off; status Stopped | | | `03_vm_stop.png` |
| M4 | Click **Delete** on a stopped VM | Removed after confirmation | | | `04_vm_delete.png` |
| M5 | `docker run -d --name web nginx`, open **Containers** | `web` listed as Running | | | `05_containers_list.png` |
| M6 | Click **■** on `web` | Status changes to Stopped | | | `06_container_stop.png` |
| M7 | Open **Monitoring** and wait a few seconds | Four charts update every second | | | `07_monitor_charts.png` |
| M8 | Raise CPU use to 90% or more | Pop-up and entry in **Alerts** | | | `08_monitor_cpu_alert.png` |
| M9 | With `web` running, run `docker stop web` | Alert `Container stopped: web` | | | `09_monitor_container_alert.png` |
