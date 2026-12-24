"""Docker management: images, containers and DockerHub.

Team rule: each person writes separate, clearly named functions in their
own section only. Talk to the owner before changing another section.
"""

import json
import os
import subprocess
import tempfile


# ============================================================
# Person 1: Create Dockerfile + Build Image
# ============================================================

def create_dockerfile(folder, base_image, run_commands=None, workdir=None,
                      copy_files=False, expose_port=None, start_command=None,
                      overwrite=False):
    """Write a Dockerfile into `folder`.

    The Dockerfile lines are written in this order:
        FROM <base_image>
        WORKDIR <workdir>              (if workdir is given)
        COPY . .                       (if copy_files is True)
        RUN <command>                  (one line per item in run_commands)
        EXPOSE <expose_port>           (if expose_port is given)
        CMD ["arg1", "arg2", ...]      (if start_command is given, JSON exec form)

    Args:
        folder (str): Folder for the Dockerfile. Created if it does not exist.
        base_image (str): Base image, for example "alpine:latest". One word, no spaces.
        run_commands (list of str): Commands to run while building. Optional.
        workdir (str): Working folder inside the image, for example "/app". Optional.
        copy_files (bool): Copy the folder's files into the image.
        expose_port (int): Port number from 1 to 65535. Optional.
        start_command (list of str): Command run when a container starts,
            for example ["python", "app.py"]. Optional.
        overwrite (bool): Replace an existing Dockerfile. If False, an
            existing Dockerfile is never touched.

    Input values cannot contain line breaks, and run commands cannot end
    with a backslash, so a value can never add extra Dockerfile instructions.

    Returns:
        tuple: (True, full path of the Dockerfile) or (False, error message).
        On failure no Dockerfile is written or changed, and a failed write
        never leaves a partial Dockerfile behind.
    """
    ok, text = _dockerfile_text(base_image, run_commands, workdir, copy_files,
                                expose_port, start_command)
    if not ok:
        return False, text

    if not isinstance(folder, str) or not folder.strip():
        return False, "Folder must be a non-empty path."
    folder = os.path.abspath(os.path.expanduser(folder.strip()))
    path = os.path.join(folder, "Dockerfile")

    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as error:
        return False, f"Could not create folder {folder}: {error}"

    if overwrite:
        # Write a temporary file first, then swap it in with one atomic step,
        # so the old Dockerfile stays intact if anything fails.
        temp_path = None
        try:
            fd, temp_path = tempfile.mkstemp(dir=folder, prefix=".Dockerfile.", suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as temp_file:
                temp_file.write(text)
            os.replace(temp_path, path)
        except OSError as error:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
            return False, f"Could not write {path}: {error}"
    else:
        # "x" mode creates the file only if it does not exist yet, so an
        # existing Dockerfile can never be modified.
        try:
            with open(path, "x", encoding="utf-8", newline="\n") as new_file:
                try:
                    new_file.write(text)
                except OSError:
                    new_file.close()
                    os.remove(path)  # remove our own partial file
                    raise
        except FileExistsError:
            return False, f"{path} already exists. Use overwrite=True to replace it."
        except OSError as error:
            return False, f"Could not write {path}: {error}"

    return True, path


def build_image(folder, tag):
    """Build a Docker image from folder/Dockerfile.

    Runs: docker build -t <tag> <folder>

    This function is synchronous: it waits until the build finishes, which
    can take minutes. When called from the CustomTkinter GUI, call it from
    a background thread so the window does not freeze.

    Args:
        folder (str): Folder that contains the Dockerfile.
        tag (str): Image name and tag, for example "nexora-demo:1.0".

    Returns:
        tuple: (True, build output) or (False, error message). Docker's own
        error text is included when Docker reports one (unknown base image,
        invalid tag, failing RUN command, Docker daemon not running).
    """
    if not isinstance(folder, str) or not folder.strip():
        return False, "Folder must be a non-empty path."
    folder = os.path.abspath(os.path.expanduser(folder.strip()))
    if not os.path.isdir(folder):
        return False, f"Folder not found: {folder}"
    if not os.path.isfile(os.path.join(folder, "Dockerfile")):
        return False, f"No Dockerfile found in {folder}"
    if not isinstance(tag, str) or not tag.strip():
        return False, "Image tag must not be empty."

    try:
        process = subprocess.run(
                ["docker", "build", "-t", tag.strip(), folder],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace"
        )
    except FileNotFoundError:
        return False, "Docker is not installed or not in PATH."
    except OSError as error:
        return False, f"Could not run Docker: {error}"

    output = (process.stdout + process.stderr).strip()
    if process.returncode != 0:
        return False, f"Build failed:\n{output}"
    return True, output


def _dockerfile_text(base_image, run_commands, workdir, copy_files,
                     expose_port, start_command):
    """Build the Dockerfile text without writing a file.

    Returns:
        tuple: (True, Dockerfile text) or (False, error message).
    """
    def check_text(value, field):
        if not isinstance(value, str) or not value.strip():
            return f"{field} must be non-empty text."
        if any(char in value for char in "\n\r\x00"):
            return f"{field} must not contain line breaks."
        return None

    error = check_text(base_image, "base_image")
    if error:
        return False, error
    base_image = base_image.strip()
    if any(char.isspace() for char in base_image):
        return False, "base_image must be one word without spaces, for example alpine:latest."
    lines = [f"FROM {base_image}"]

    if workdir is not None:
        error = check_text(workdir, "workdir")
        if error:
            return False, error
        lines.append(f"WORKDIR {workdir.strip()}")

    if copy_files:
        lines.append("COPY . .")

    if run_commands is not None:
        if not isinstance(run_commands, (list, tuple)):
            return False, "run_commands must be a list of commands."
        for number, command in enumerate(run_commands, start=1):
            error = check_text(command, f"run_commands item {number}")
            if error:
                return False, error
            command = command.strip()
            if command.endswith("\\"):
                return False, f"run_commands item {number} must not end with a backslash."
            lines.append(f"RUN {command}")

    if expose_port is not None:
        if isinstance(expose_port, bool):
            return False, "expose_port must be a whole number from 1 to 65535."
        if isinstance(expose_port, str) and expose_port.strip().isdigit():
            expose_port = int(expose_port.strip())
        if not isinstance(expose_port, int) or not 1 <= expose_port <= 65535:
            return False, "expose_port must be a whole number from 1 to 65535."
        lines.append(f"EXPOSE {expose_port}")

    if start_command is not None:
        if (not isinstance(start_command, (list, tuple)) or not start_command
                or not all(isinstance(arg, str) and arg.strip() for arg in start_command)):
            return False, 'start_command must be a non-empty list of text, for example ["python", "app.py"].'
        lines.append(f"CMD {json.dumps(list(start_command))}")

    return True, "\n".join(lines) + "\n"


# ============================================================
# Person 2: List Images + Search Local Image
# ============================================================

class DockerError(RuntimeError):
    """Docker is missing, not running, or the command failed.

    The message is written for the user, so the GUI can show it as is.
    """


def list_images():
    """Return all local Docker images as a list of dicts.

    Each dict has the keys: repository, tag, id, size, created.
    Raises DockerError if Docker cannot be used.
    """
    try:
        result = subprocess.run(
            ["docker", "image", "ls", "--format", "{{json .}}"],
            capture_output=True, text=True, timeout=30,
        )
    except FileNotFoundError:
        raise DockerError("Docker is not installed (the 'docker' command was not found).")
    except subprocess.TimeoutExpired:
        raise DockerError("Docker did not answer in time. Is the Docker service running?")
    except OSError as e:
        raise DockerError(f"Could not run Docker: {e}")

    if result.returncode != 0:
        error = result.stderr.strip()
        lowered = error.lower()
        if "permission denied" in lowered:
            raise DockerError(
                   "Permission denied while accessing Docker."
                   "Check your Docker Desktop permissions."
            )
        if "cannot connect" in lowered or "daemon running" in lowered:
            raise DockerError("Cannot connect to Docker. Make sure Docker Desktop is running.")
        raise DockerError(error or "Docker command failed.")

    images = []
    for line in result.stdout.splitlines():
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError:
            raise DockerError("Could not read the image list returned by Docker.")
        # Normalise Docker's field names to the lowercase keys the GUI uses
        images.append({
            "repository": raw.get("Repository", ""),
            "tag": raw.get("Tag", ""),
            "id": raw.get("ID", ""),
            "size": raw.get("Size", ""),
            "created": raw.get("CreatedSince", ""),
        })
    return images


def search_local_image(query):
    """Search the local images by name and/or tag (case-insensitive).

    "nginx"        -> name OR tag contains "nginx"
    "3.19"         -> name OR tag contains "3.19"  (finds alpine:3.19)
    "nginx:latest" -> name contains "nginx" AND tag contains "latest"
    ":3.19"        -> tag contains "3.19"

    Returns a list of image dicts (same format as list_images), which is
    empty when nothing matches. Raises ValueError for an empty query and
    DockerError if Docker cannot be used.
    """
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Please type an image name or tag to search for.")

    query = query.strip().lower()
    images = list_images()

    if ":" in query:
        name_part, _, tag_part = query.partition(":")
        name_part, tag_part = name_part.strip(), tag_part.strip()
        return [
            image for image in images
            if name_part in image["repository"].lower()
            and tag_part in image["tag"].lower()
        ]

    return [
        image for image in images
        if query in image["repository"].lower() or query in image["tag"].lower()
    ]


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
    """Start a detached container using a locally available image only."""
    if not isinstance(image, str):
        raise ValueError("Please enter a valid image name.")
    image = image.strip()
    if not image or image.startswith("-") or any(ch.isspace() for ch in image):
        raise ValueError("Enter a valid image name, for example nginx:latest.")
    # Check if the image exists locally
    output = _run_docker(
        ["images", "--format", "{{.Repository}}:{{.Tag}}"])
    local_images = output.splitlines()
    if image not in local_images:
        raise DockerError(
            f"Image '{image}' is not available locally. "
            "Please use an image that already exists on your device.")
    # Run container without pulling any image
    return _run_docker(
        ["run", "--pull=never", "-d", image],
        timeout=120).strip()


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
