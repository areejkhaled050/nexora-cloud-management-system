# Person 4 (Marwa) – Test Cases

**Components tested (Person 4 scope):**
- `vm_validation.py` (whole file): `validate_vm_name`, `validate_disk_format`, `validate_ram`, `validate_cpus`, `validate_disk_size`, `validate_iso`, `validate_disk_location`, `validate_vm_settings`
- `vm_manager.py` (Person 4 section): `validate_vm_config()`, `count_vms()`
- `docker_manager.py` (Person 4 section): `search_dockerhub()`, `pull_image()`, `count_local_images()`, `count_running_containers()`, `_count_docker_ids()`
- GUI pages (manual): `pages/dockerhub_page.py` (DockerHub page + OverviewPage class in that file), `pages/overview_page.py` (Overview page loaded by the app)

**Environment:** Windows, Python 3.13.0, Docker Desktop 29.1.3 (CLI available). Automated tests mock Docker/filesystem where needed.

**How results are recorded:**
- Automated tests: `tests/person 4/test_person4.py` (see `test_results.md`).
- Manual GUI tests: run the app and capture screenshots listed below.

---

## 1. VM validation rules (`vm_validation.py`)

### Automated

| ID | Test | Input / scenario | Expected result |
|---|---|---|---|
| V01 | `validate_vm_name` valid | `"alpine-test_1"` | `None` |
| V02 | `validate_vm_name` empty | `""` | `"VM name cannot be empty."` |
| V03 | `validate_vm_name` too long | 51 chars | `"VM name must be 50 characters or fewer."` |
| V04 | `validate_vm_name` bad chars | `"bad name!"` | `"VM name can only contain letters, numbers, - and _."` |
| V05 | `validate_disk_format` valid | `"qcow2"`, `" RAW "` | `None` |
| V06 | `validate_disk_format` invalid | `"vmdk"` | `"Disk format must be one of: qcow2, raw."` |
| V07 | `validate_ram` valid/invalid | `256`, `"abc"`, free RAM + 1 | low value returns "at least 512 MB"; text returns type error; value above free RAM returns "free now" error |
| V08 | `validate_cpus` valid/invalid | `1`, `0`, `"x"`, CPU count + 1 | valid returns `None`; invalid returns "between 1 and ..." / type error |
| V09 | `validate_disk_size` valid/invalid | `0`, `"x"`, very large size | low value returns "at least 1 GB"; text returns type error; too large returns "free now" error |
| V10 | `validate_iso` valid | existing temp `.iso` file | `None` |
| V11 | `validate_iso` empty | `""` | `"ISO path cannot be empty."` |
| V12 | `validate_iso` wrong extension | existing `.txt` | `"The file must end with .iso."` |
| V13 | `validate_iso` missing | missing `.iso` path | `"ISO file not found: ..."` |
| V14 | `validate_disk_location` valid | writable temp folder | `None` |
| V15 | `validate_disk_location` empty | `""` | `"Disk file path cannot be empty."` |
| V16 | `validate_disk_location` missing folder | path inside non-existent folder | `"Folder does not exist: ..."` |
| V17 | `validate_vm_settings` collects errors | bad ISO/RAM/CPUs/disk/path | `success=False` and multiple error messages |
| V18 | `validate_vm_name` all digits | `"123"`, `"007"` | `"VM name cannot be a number."` |

## 2. VM manager – Person 4 section (`vm_manager.py`)

### Automated

| ID | Test | Input / scenario | Expected result |
|---|---|---|---|
| M01 | `validate_vm_config` not a dict | `"nope"` | `success=False`, `"VM settings must be a dictionary."` |
| M02 | `validate_vm_config` missing keys | `{"name":"vm"}` | `success=False`, errors list missing settings |
| M03 | `validate_vm_config` valid config | valid dict + real temp ISO + temp disk dir | `success=True`, `errors=[]` |
| M04 | `validate_vm_config` invalid values | bad name (including all-digit name)/ram/cpus/disk/format/iso | `success=False`, errors include name/format/RAM messages |
| M05 | `count_vms` counts disks | folder with `a.qcow2`, `b.raw`, `notes.txt` | `{"success": True, "count": 2}` |
| M06 | `count_vms` missing folder | non-existent dir | `{"success": True, "count": 0}` |

## 3. Docker manager – Person 4 section (`docker_manager.py`)

### Automated (mocked subprocess)

| ID | Test | Input / scenario | Expected result |
|---|---|---|---|
| D01 | `search_dockerhub` empty query | `"   "` | `success=False`, "Search term cannot be empty." |
| D02 | `search_dockerhub` success | mocked JSON lines from `docker search` | `success=True`, parsed image list, command includes `docker search alpine --limit ...` |
| D03 | `search_dockerhub` Docker missing | `FileNotFoundError` | error "Docker is not installed." |
| D04 | `search_dockerhub` timeout | `TimeoutExpired` | error mentions timed out / internet |
| D05 | `search_dockerhub` command fails | returncode != 0, stderr message | `success=False` with stderr |
| D06 | `pull_image` invalid names | empty / starts with `-` / contains space | `success=False` with validation error |
| D07 | `pull_image` success | mocked successful `docker pull` | `success=True`, message contains image name, command is `docker pull <name>` |
| D08 | `pull_image` Docker missing / fail | `FileNotFoundError` / returncode != 0 | `success=False` with error |
| D09 | `_count_docker_ids` counts unique IDs | output with duplicates/blanks | count 2 |
| D10 | `count_local_images` / `count_running_containers` success | mocked output | `success=True` with count |
| D11 | count helpers error handling | Docker missing / command error | `success=False` with error message |

## 4. Manual GUI test cases (screenshots required)

| ID | Steps | Expected result | Screenshot to capture |
|---|---|---|---|
| G01 | Open app → DockerHub page. Type `alpine` → click Search / press Enter. | Status shows searching then results list appears (names, descriptions, stars, Pull buttons). | [`01_dockerhub_search.png`](01_dockerhub_search.png) |
| G02 | From search results click **Pull** on a small image (e.g. `alpine`). Wait. | Button becomes “Pulling...”, status shows pulling message, then green success message; button returns to normal. | [`02_dockerhub_pull.png`](02_dockerhub_pull.png) |
| G03 | Trigger an error (empty search, or stop Docker Desktop then search). | Red error status message is shown; app does not crash. | [`03_dockerhub_error.png`](03_dockerhub_error.png) |
| G04 | Open **Overview** page (default page). | Cards/charts show VM/image/container/disk summary; no crash. | [`04_overview_page.png`](04_overview_page.png) |
| G06 | Run Person 4 automated tests in terminal. | `Ran 16 tests ... OK`. | [`05_person4_tests.png`](05_person4_tests.png) |

## 5. Manual validation smoke test (optional terminal evidence)

```powershell
cd C:\Users\Ezzat\nexora-cloud-management-system
$env:PYTHONPATH='.'
python -c "from vm_validation import validate_vm_settings; print(validate_vm_settings('missing.iso', 64, 0, 0, 'vms/test.qcow2'))"
python "tests/person 4/test_person4.py"
```

Expected: first command prints `success=False` with a list of errors; second prints `OK`.
