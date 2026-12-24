# Person 4 (Marwa) - Test Results

## Summary

| Area | Test type | Result |
|---|---|---:|
| VM validation (`vm_validation.py`) | Automated (unittest) | PASS |
| VM manager Person 4 section (`validate_vm_config`, `count_vms`) | Automated (unittest) | PASS |
| Docker manager Person 4 section (search/pull/count helpers) | Automated (unittest, mocked Docker) | PASS |
| DockerHub / Overview GUI | Manual (screenshots) | Evidence attached |

**Automated total:** 16 tests, 16 passed, 0 failed.

## Automated execution

- **Date:** 2026-12-24
- **OS:** Windows
- **Python:** 3.13.0
- **Command (from the project root):**
  ```powershell
  python -m unittest discover -s "tests/person 4" -p "test_person4.py" -v
  ```

## Observed output

```text
................
----------------------------------------------------------------------
Ran 16 tests in 0.010s

OK
```

## Notes

- Docker subprocess calls were mocked in unit tests, so automated tests do not require Docker Desktop to be running.
- During test creation, a small bug was found in `vm_manager.validate_vm_config()`: it called `validate_vm_name`/`validate_disk_format`/`validate_vm_settings` without importing them from `vm_validation.py`. This was fixed by adding a local import inside `validate_vm_config()`.
- `vm_validation.py` was later updated to use dynamic upper limits (free RAM via `free_ram_mb()`, CPU count via `os.cpu_count()`, and free disk space). The Person 4 tests and documentation were updated to match that version.

## Manual test status

Screenshots are uploaded in `docs/person4/` alongside this file.

| ID | Result | Evidence |
|---|---|---|
| G01 DockerHub search | Evidence attached | [`01_dockerhub_search.png`](01_dockerhub_search.png) |
| G02 DockerHub pull | Evidence attached | [`02_dockerhub_pull.png`](02_dockerhub_pull.png) |
| G03 DockerHub error | Evidence attached | [`03_dockerhub_error.png`](03_dockerhub_error.png) |
| G04 Overview page | Evidence attached | [`04_overview_page.png`](04_overview_page.png) |
| G06 Test run screenshot | Evidence attached | [`05_person4_tests.png`](05_person4_tests.png) |
