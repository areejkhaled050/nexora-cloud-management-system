# Person 4 (Marwa) – Test Results

## Summary

| Area | Test type | Result |
|---|---|---:|
| VM validation (`vm_validation.py`) | Automated (unittest) | PASS |
| VM manager Person 4 section (`validate_vm_config`, `count_vms`) | Automated (unittest) | PASS |
| Docker manager Person 4 section (search/pull/count helpers) | Automated (unittest, mocked Docker) | PASS |
| DockerHub / Overview GUI | Manual | PENDING (screenshots required) |

**Automated total:** 16 tests, 16 passed, 0 failed.

## Automated execution

- **Date:** 2026-12-24
- **OS:** Windows
- **Python:** 3.13.0
- **Command:**
  ```powershell
  cd C:\Users\Ezzat\nexora-cloud-management-system
  $env:PYTHONPATH='.'
  python "tests/person 4/test_person4.py"
  ```

## Observed output

```text
................
----------------------------------------------------------------------
Ran 16 tests in 0.007s

OK
```

## Notes

- Docker subprocess calls were mocked in unit tests, so automated tests do not require Docker Desktop to be running.
- GUI behavior (DockerHub search/pull and Overview dashboard) should be verified manually and evidenced with screenshots listed in `test_cases.md`.
- During test creation, a small bug was found in `vm_manager.validate_vm_config()`: it called `validate_vm_name`/`validate_disk_format`/`validate_vm_settings` without importing them from `vm_validation.py`. This was fixed by adding a local import inside `validate_vm_config()`.

## Manual test status

| ID | Result | Evidence |
|---|---|---|
| G01 DockerHub search | PENDING | `screenshots/01_dockerhub_search.png` |
| G02 DockerHub pull | PENDING | `screenshots/02_dockerhub_pull.png` |
| G03 DockerHub error | PENDING | `screenshots/03_dockerhub_error.png` |
| G04 Overview page | PENDING | `screenshots/04_overview_page.png` |
| G05 Overview refresh (optional) | PENDING | `screenshots/05_overview_refresh.png` |
| G06 Test run screenshot (optional) | PENDING | `screenshots/06_person4_tests.png` |

