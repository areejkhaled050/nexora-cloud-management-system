"""Part B tests for Person 1's Dockerfile and Build Image functions.

Needs Docker running. Run from the project folder:
    python ~/test_docker_part_b.py

Creates /tmp/p1_part_b and the image p1-test:1.0, then removes both.
"""
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.getcwd())
import docker_manager as dm  # noqa: E402

BASE = "/tmp/p1_part_b"
TAG = "p1-test:1.0"
results = []


def check(title, condition, detail=""):
    results.append(bool(condition))
    print(f"[{'PASS' if condition else 'FAIL'}] {title}")
    if detail:
        print("       " + detail.strip().replace("\n", "\n       ")[-600:])


def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, text=True)


shutil.rmtree(BASE, ignore_errors=True)
try:
    # B1. Create a Dockerfile and build it
    ok, path = dm.create_dockerfile(f"{BASE}/good", "alpine:latest",
                                    run_commands=["echo 'Building Nexora test image'"],
                                    start_command=["echo", "Person 1 build test OK"])
    check("B1a. create_dockerfile", ok, open(path).read() if ok else path)
    ok, output = dm.build_image(f"{BASE}/good", TAG)
    exists = docker("image", "inspect", TAG).returncode == 0
    check("B1b. build_image succeeds and the image exists", ok and exists, output)

    # B2. Run the built image (manual check, done here for convenience)
    run = docker("run", "--rm", TAG)
    check("B2. Container prints the test message",
          run.stdout.strip() == "Person 1 build test OK", run.stdout + run.stderr)

    # B3. Base image that does not exist
    dm.create_dockerfile(f"{BASE}/bad_base", "nexora-image-that-does-not-exist:0.0")
    ok, output = dm.build_image(f"{BASE}/bad_base", "p1-bad-base:1.0")
    check("B3. Unknown base image: (False, Docker error)", not ok and "Build failed" in output, output)

    # B4. Invalid tag
    ok, output = dm.build_image(f"{BASE}/good", "Bad Tag")
    check("B4. Invalid tag: (False, Docker error)", not ok and "Build failed" in output, output)

    # B5. Failing RUN command
    dm.create_dockerfile(f"{BASE}/bad_run", "alpine:latest", run_commands=["exit 1"])
    ok, output = dm.build_image(f"{BASE}/bad_run", "p1-bad-run:1.0")
    check("B5. Failing RUN command: (False, Docker error)", not ok and "Build failed" in output, output)
finally:
    # B7. Clean up
    for image in (TAG, "p1-bad-base:1.0", "p1-bad-run:1.0"):
        docker("rmi", "-f", image)
    shutil.rmtree(BASE, ignore_errors=True)
    gone = docker("image", "inspect", TAG).returncode != 0 and not os.path.exists(BASE)
    check("B7. Cleanup: test image and folder removed", gone)

print(f"\n{sum(results)}/{len(results)} Part B tests passed")
