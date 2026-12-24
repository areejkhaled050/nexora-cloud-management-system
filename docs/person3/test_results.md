# Person 3: Automated Test Results

- **Date:** 2026-12-23
- **OS:** Linux (development sandbox)
- **Python:** 3.12.3
- **QEMU and Docker:** simulated (mocked) in these tests

**Overall: 19/21 automated tests passed**

## QEMU commands and VM actions (`test_qemu.py`)

| Test | Result |
|---|---|
| Q1. Create a 2 GB qcow2 disk | PASS |
| Q2. Create a disk that already exists | PASS |
| Q3. Build the start command | PASS |
| Q4. Disk file with no saved settings | PASS |
| Q5. Open a VM, then stop it | PASS |
| Q6. Open when QEMU is missing | PASS |
| Q7. Delete a stopped VM | PASS |
| Q8. Delete a running VM | PASS |

## Containers (`test_containers.py`)

| Test | Result |
|---|---|
| C1. List running containers | PASS |
| C2. No containers | PASS |
| C3. Unreadable Docker output | PASS |
| C4. Stop a container | PASS |
| C5. Empty ID or `--all` | PASS |
| C6. Unknown container | PASS |
| C7. List all containers (GUI page) | FAIL |
| C8. Stop from the GUI page | FAIL |
| C9. Docker not installed | PASS |

## Monitoring page (`test_monitor_page.py`)

Run on 2026-12-24 on Linux with Python 3.12.3 and a virtual display. Docker and the system readings were faked.

| Test | Result |
|---|---|
| N1. Read running container names | PASS |
| N2. Chart label shows the reading | PASS |
| N3. Alert once, then again after dropping below 85% | PASS |
| N4. Stopped container alert | PASS |
