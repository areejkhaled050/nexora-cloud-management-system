
# Person 2 – Docker Images Test Cases

## 1. Test Information

- Test file: `tests/test_docker_images.py`
- Framework: Python unittest
- Total test cases: 18

## 2. list_images() Test Cases

| ID | Test Case | Expected Result |
|---|---|---|
| L01 | Retrieve Docker images successfully | Returns image dictionaries with repository, tag, ID, size, and creation date |
| L02 | Empty Docker output | Returns an empty list |
| L03 | Blank output lines | Ignores blank lines |
| L04 | Missing JSON fields | Uses empty strings for missing fields |
| L05 | Invalid JSON output | Raises DockerError |
| L06 | Docker is not installed | Raises DockerError |
| L07 | Docker command timeout | Raises DockerError |
| L08 | Operating system error | Raises DockerError |
| L09 | Permission denied | Raises DockerError |
| L10 | Docker connection failure | Raises DockerError |

## 3. search_local_image(query) Test Cases

| ID | Test Case | Expected Result |
|---|---|---|
| S01 | Search by repository name | Returns matching images |
| S02 | Search by tag | Returns images with matching tags |
| S03 | Search by repository and tag | Returns images matching both conditions |
| S04 | Case-insensitive search | Matches regardless of letter case |
| S05 | Search with no matching image | Returns an empty list |
| S06 | Search by tag only | Returns images with the requested tag |
| S07 | Empty or invalid query | Raises ValueError |
| S08 | Docker error during search | Propagates DockerError |

## 4. Test Execution

Run from the project root:

```powershell id="z7xv9a"
python -m unittest discover -s tests -p "test_docker_images.py" -v
```

## 5. Test Status

All 18 test cases passed successfully.
