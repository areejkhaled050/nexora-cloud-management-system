# Person 1: Automated Test Results

- **Date:** 2026-12-10 13:18
- **OS:** Ubuntu 24.04.4 LTS
- **Python:** 3.12.3
- **CustomTkinter:** 6.0.0
- **Docker:** Docker version 29.1.3, build 29.1.3-0ubuntu3~24.04.2
- **QEMU:** qemu-img version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20)

**Overall: 48/48 automated tests passed**

## Interactive VM input (prompt_vm_config)

Script: `test_vm_input.py`. Result: **4/4 passed**

| Test | Result | Details |
|---|---|---|
| V1. Name only, Enter for the rest: defaults returned in config.json format | PASS | {'name': 'alpine-test', 'ram_mb': 512, 'cpus': 1, 'disk_size_gb': 2, 'disk_format': 'qcow2', 'iso_path': 'isos/alpine.iso'} |
| V2. Invalid answers (empty name, abc, -5, 0, 1.5, two, x, vmdk) are asked again | PASS | {'name': 'web-vm', 'ram_mb': 1024, 'cpus': 2, 'disk_size_gb': 10, 'disk_format': 'qcow2', 'iso_path': 'isos/test.iso'} |
| V3. Format 'RAW' accepted as raw; ~ in ISO path expanded | PASS | {'name': 'vm3', 'ram_mb': 512, 'cpus': 1, 'disk_size_gb': 2, 'disk_format': 'raw', 'iso_path': '/home/areej-khaled/isos/alpine.iso'} |
| V4. Ctrl+C raises KeyboardInterrupt to the caller | PASS |  |

## VM settings from the form (make_vm_config) and Virtual Machines page

Script: `test_vms_page.py`. Result: **15/15 passed**

| Test | Result | Details |
|---|---|---|
| C1. Form defaults give the config.json format | PASS | {'name': 'alpine-test', 'ram_mb': 512, 'cpus': 1, 'disk_size_gb': 2, 'disk_format': 'qcow2', 'iso_path': 'isos/alpine.iso'} |
| C2. Spaces trimmed, numbers as text or int, format case, ~ expanded | PASS | {'name': 'web1', 'ram_mb': 1024, 'cpus': 2, 'disk_size_gb': 10, 'disk_format': 'raw', 'iso_path': '/home/areej-khaled/isos/a.iso'} |
| C3. Empty name | PASS | VM name cannot be empty. |
| C4. RAM 'abc' | PASS | RAM in MB must be a whole number greater than 0. |
| C5. CPUs 0 | PASS | Number of CPUs must be a whole number greater than 0. |
| C6. Disk -5 | PASS | Disk size in GB must be a whole number greater than 0. |
| C7. RAM 1.5 | PASS | RAM in MB must be a whole number greater than 0. |
| C8. Format vmdk | PASS | Disk format must be qcow2 or raw. |
| C9. Empty ISO path | PASS | ISO path cannot be empty. |
| C10. RAM True (not a number) | PASS | RAM in MB must be a whole number greater than 0. |
| G1. Create with defaults shows the settings | PASS | VM settings ready: |
| G2. RAM 'abc' shows an error | PASS | Error: RAM in MB must be a whole number greater than 0. |
| G3. Empty name shows an error | PASS | Error: VM name cannot be empty. |
| G4. Output area is read-only | PASS |  |
| G5. Switching pages still works | PASS |  |

## Dockerfile and Build Image, no Docker needed (Part A)

Script: `test_docker_part_a.py`. Result: **22/22 passed**

| Test | Result | Details |
|---|---|---|
| A1. Minimal Dockerfile (FROM only) | PASS | 'FROM alpine:latest\n' |
| A2. Full Dockerfile in the correct order | PASS | FROM python:3.12-slim |
| A3. Quotes inside start_command are escaped | PASS |  |
| A4. Missing folder is created; full path returned | PASS |  |
| A5. Line break in run command (injection) | PASS | run_commands item 1 must not contain line breaks. |
| A6. Carriage return in run command | PASS | run_commands item 1 must not contain line breaks. |
| A7. Run command ending with a backslash | PASS | run_commands item 1 must not end with a backslash. |
| A8. Line break in workdir | PASS | workdir must not contain line breaks. |
| A9. Empty / whitespace run command | PASS | run_commands item 1 must be non-empty text. |
| A10. run_commands given as text, not a list | PASS | run_commands must be a list of commands. |
| A11. Invalid ports (0, 70000, '8080; RUN x', True) | PASS | expose_port must be a whole number from 1 to 65535. |
| A12. Invalid start_command ([], 'python app.py', ['python', '']) | PASS | start_command must be a non-empty list of text, for example ["python", "app.py"]. |
| A13. Invalid base_image ('', spaces, 'alpine AS evil', None) | PASS | base_image must be one word without spaces, for example alpine:latest. |
| A14. expose_port '8080' accepted | PASS |  |
| A15. overwrite=False: existing Dockerfile unchanged | PASS | /tmp/p1_part_a_0gh8y8k8/protect/Dockerfile already exists. Use overwrite=True to replace it. |
| A16. overwrite=True replaces it; no temp files left | PASS |  |
| A17. Write failure (overwrite=True): old file intact, no temp file | PASS | Could not write /tmp/p1_part_a_0gh8y8k8/protect/Dockerfile: simulated disk error |
| A18. Write failure (new file): no partial Dockerfile left | PASS | Could not write /tmp/p1_part_a_0gh8y8k8/partial/Dockerfile: simulated disk full |
| A19. build_image: missing folder | PASS | Folder not found: /tmp/p1_part_a_0gh8y8k8/does-not-exist |
| A20. build_image: folder without Dockerfile | PASS | No Dockerfile found in /tmp/p1_part_a_0gh8y8k8/empty |
| A21. build_image: empty tag | PASS | Image tag must not be empty. |
| A22. build_image: Docker not installed | PASS | Docker is not installed or not in PATH. |

## Dockerfile and Build Image, real Docker (Part B)

Script: `test_docker_part_b.py`. Result: **7/7 passed**

| Test | Result | Details |
|---|---|---|
| B1a. create_dockerfile | PASS | FROM alpine:latest |
| B1b. build_image succeeds and the image exists | PASS | 4e14f6ee done |
| B2. Container prints the test message | PASS | Person 1 build test OK |
| B3. Unknown base image: (False, Docker error) | PASS | on failed |
| B4. Invalid tag: (False, Docker error) | PASS | Build failed: |
| B5. Failing RUN command: (False, Docker error) | PASS | resolve docker.io/library/alpine:latest@sha256:69447917796609cfd4bc55d0e4989e311549510ca3c5ee4eb768e25dce5f78bc 0.0s done |
| B7. Cleanup: test image and folder removed | PASS |  |
