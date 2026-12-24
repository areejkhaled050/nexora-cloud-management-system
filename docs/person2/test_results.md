
# Person 2 – Docker Images Test Results

## 1. Scope

This document records the tests for Person 2's Docker Images functionality:

- `list_images()`
- `search_local_image(query)`

The tests focus on reading local Docker images, searching by repository and tag, and handling invalid input and Docker errors.

## 2. Test Environment

- Operating System: Windows
- Python: 3.12
- Docker Engine: Docker Desktop
- Test Framework: Python unittest
- Test File: `tests/test_docker_images.py`

## 3. Test Results

| Test Category | Tests | Passed | Failed |
|---|---:|---:|---:|
| Docker image listing | 10 | 10 | 0 |
| Local image search | 8 | 8 | 0 |
| **Total** | **18** | **18** | **0** |

## 4. Tested Scenarios

### 4.1 list_images()

- Successfully retrieves and formats Docker image information.
- Returns an empty list when Docker returns no images.
- Ignores blank output lines.
- Handles missing JSON fields.
- Rejects invalid JSON output.
- Handles Docker not being installed.
- Handles command timeout.
- Handles operating system errors.
- Handles permission errors.
- Handles Docker connection errors.

### 4.2 search_local_image(query)

- Searches by repository name.
- Searches by image tag.
- Searches by repository and tag together.
- Supports case-insensitive search.
- Returns an empty list when no image matches.
- Supports tag-only searches.
- Rejects empty, whitespace, and non-string queries.
- Propagates Docker errors.

## 5. How to Run the Tests

Run the following command from the project root:

```powershell
python -m unittest discover -s tests -p "test_docker_images.py" -v
```

## 6. Final Result

**18 out of 18 tests passed.**

No failures or errors were reported.

The Docker Images functionality passed all implemented unit tests.
