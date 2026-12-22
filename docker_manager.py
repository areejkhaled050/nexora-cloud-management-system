"""Docker management: images, containers and DockerHub.

Team rule: each person writes separate, clearly named functions in their
own section only. Talk to the owner before changing another section.
"""


# ============================================================
# Person 1: Create Dockerfile + Build Image
# ============================================================


# ============================================================
# Person 2: List Images + Search Local Image
# ============================================================


# ============================================================
# Person 3: List Running Containers + Stop Container
# ============================================================

def _run_docker(args, merge=False, timeout=30):
    """Run a Docker CLI command safely with a bounded timeout."""
    try:
        result = subprocess.run(
            ["docker", *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except FileNotFoundError:
        raise DockerError("Docker is not installed or is not available in PATH.")
    except subprocess.TimeoutExpired:
        raise DockerError("Docker is taking too long to respond. Check Docker Desktop.")
    except OSError as error:
        raise DockerError(f"Could not run Docker: {error}")

    if result.returncode != 0:
        error = (result.stderr or result.stdout).strip()
        lowered = error.lower()
        if "permission denied" in lowered:
            raise DockerError("Permission denied while accessing Docker.")
        if "cannot connect" in lowered or "daemon" in lowered and "not" in lowered:
            raise DockerError("Cannot connect to Docker. Make sure Docker Desktop is running.")
        raise DockerError(error or "Docker command failed.")

    return result.stdout + (result.stderr if merge else "")


def list_all_containers():
    """Return running and stopped containers in a GUI-friendly format."""
    output = _run_docker(["ps", "-a", "--format", "{{json .}}"])
    containers = []

    for line in output.splitlines():
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError:
            raise DockerError("Could not read the container list returned by Docker.")

        containers.append({
            "id": raw.get("ID", ""),
            "name": raw.get("Names", ""),
            "image": raw.get("Image", ""),
            "running": raw.get("State", "").lower() == "running",
            "ports": raw.get("Ports", "") or "-",
            "created": raw.get("RunningFor", ""),
            "status": raw.get("Status", ""),
        })

    return containers


def container_action(action, container_id):
    """Start, stop, restart or remove a specific container."""
    if action not in ("start", "stop", "restart", "rm"):
        raise ValueError(f"Unknown action: {action}")

    container_id = str(container_id).strip()
    if not container_id or container_id.startswith("-"):
        raise ValueError("Please select a valid container first.")

    _run_docker([action, container_id], timeout=45)


def run_container(image):
    """Start a detached container from a local image."""
    if not isinstance(image, str):
        raise ValueError("Please enter a valid image name.")
    image = image.strip()
    if not image or image.startswith("-") or any(ch.isspace() for ch in image):
        raise ValueError("Enter a valid image name, for example nginx:latest.")

    return _run_docker(["run", "-d", image], timeout=120).strip()


def container_logs(container_id, lines=80):
    """Fetch a limited number of recent log lines for a container."""
    container_id = str(container_id).strip()
    if not container_id or container_id.startswith("-"):
        raise ValueError("Please select a valid container first.")
    try:
        lines = max(1, min(int(lines), 500))
    except (TypeError, ValueError):
        raise ValueError("Log line count must be a number.")

    return _run_docker(
        ["logs", "--tail", str(lines), container_id],
        merge=True,
        timeout=15,
    )


def list_running_containers():
    """Return running containers as dictionaries."""
    output = _run_docker(["ps", "--format", "{{json .}}"])
    containers = []
    for line in output.splitlines():
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError:
            raise DockerError("Could not read the container list returned by Docker.")
        containers.append({
            "id": raw.get("ID", ""),
            "name": raw.get("Names", ""),
            "image": raw.get("Image", ""),
            "status": raw.get("Status", ""),
            "ports": raw.get("Ports", "") or "-",
        })
    return containers


def stop_container(container_id):
    """Stop one container. Returns (True, message) or (False, error)."""
    try:
        container_action("stop", container_id)
    except (DockerError, ValueError) as error:
        return False, str(error)
    return True, f"Stopped container {str(container_id).strip()}."

# ============================================================
# Person 4: Search DockerHub + Pull Image
# ============================================================
def search_dockerhub(query, limit=10):
    """Search DockerHub and return a list of matching images."""
    query = query.strip()
    if not query:
        return {"success": False, "error": "Search term cannot be empty."}

    command = [
        "docker", "search", query,
        "--limit", str(limit),
        "--format", "{{json .}}",
    ]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
        )
    except FileNotFoundError:
        return {"success": False, "error": "Docker is not installed."}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Search timed out. Check your internet."}

    if result.returncode != 0:
        return {"success": False, "error": result.stderr.strip()}

    images = []
    for line in result.stdout.splitlines():
        if line.strip():
            item = json.loads(line)
            images.append({
                "name": item["Name"],
                "description": item["Description"],
                "stars": item["StarCount"],
                "official": item["IsOfficial"],
            })

    return {"success": True, "images": images}


def pull_image(image_name):
    """Download an image from DockerHub (like: docker pull alpine)."""
    image_name = image_name.strip()
    if not image_name:
        return {"success": False, "error": "Image name cannot be empty."}
    if " " in image_name or image_name.startswith("-"):
        return {"success": False, "error": "Invalid image name."}

    command = ["docker", "pull", image_name]

    try:
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300
        )
    except FileNotFoundError:
        return {"success": False, "error": "Docker is not installed."}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Pull timed out. Check your internet."}

    if result.returncode != 0:
        return {"success": False, "error": result.stderr.strip()}

    return {"success": True, "message": f"Image '{image_name}' pulled successfully."}


def _count_docker_ids(command):
    """Run a Docker command that prints one ID per line, and count the unique IDs."""
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
        )
    except FileNotFoundError:
        return {"success": False, "error": "Docker is not installed."}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Docker did not respond in time."}

    if result.returncode != 0:
        return {"success": False,
                "error": result.stderr.strip() or "Docker is not running."}

    ids = {line.strip() for line in result.stdout.splitlines() if line.strip()}
    return {"success": True, "count": len(ids)}


def count_local_images():
    """Count the Docker images stored on this machine."""
    return _count_docker_ids(["docker", "images", "-q"])


def count_running_containers():
    """Count the Docker containers that are running right now."""
    return _count_docker_ids(["docker", "ps", "-q"])