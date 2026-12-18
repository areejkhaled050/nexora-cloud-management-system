"""Docker management: images, containers and DockerHub.

Team rule: each person writes separate, clearly named functions in their
own section only. Talk to the owner before changing another section.
"""
import json
import subprocess

# ============================================================
# Person 1: Create Dockerfile + Build Image
# ============================================================


# ============================================================
# Person 2: List Images + Search Local Image
# ============================================================


# ============================================================
# Person 3: List Running Containers + Stop Container
# ============================================================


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
            command, capture_output=True, text=True, timeout=30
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
            command, capture_output=True, text=True, timeout=300
        )
    except FileNotFoundError:
        return {"success": False, "error": "Docker is not installed."}
    except subprocess.TimeoutExpired:
        return {"success": False, "error": "Pull timed out. Check your internet."}

    if result.returncode != 0:
        return {"success": False, "error": result.stderr.strip()}

    return {"success": True, "message": f"Image '{image_name}' pulled successfully."}
