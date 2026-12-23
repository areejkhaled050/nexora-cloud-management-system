"""Part A tests for Person 1's Dockerfile and Build Image functions.

No Docker needed. Run from the project folder:
    python ~/test_docker_part_a.py

All test files are created in a temporary folder and deleted at the end.
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.getcwd())
import docker_manager as dm  # noqa: E402

work = tempfile.mkdtemp(prefix="p1_part_a_")
results = []


def check(title, condition, detail=""):
    results.append(bool(condition))
    print(f"[{'PASS' if condition else 'FAIL'}] {title}" + (f"\n       {detail}" if detail else ""))


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def folder(name):
    return os.path.join(work, name)


try:
    # A1. Minimal Dockerfile
    ok, path = dm.create_dockerfile(folder("minimal"), "alpine:latest")
    check("A1. Minimal Dockerfile (FROM only)",
          ok and read(path) == "FROM alpine:latest\n", repr(read(path)) if ok else path)

    # A2. Full Dockerfile, correct order, one RUN per command, JSON CMD
    ok, path = dm.create_dockerfile(
        folder("full"), "python:3.12-slim", run_commands=["pip install flask", "echo done"],
        workdir="/app", copy_files=True, expose_port=5000, start_command=["python", "app.py"])
    expected = ("FROM python:3.12-slim\nWORKDIR /app\nCOPY . .\nRUN pip install flask\n"
                "RUN echo done\nEXPOSE 5000\nCMD [\"python\", \"app.py\"]\n")
    check("A2. Full Dockerfile in the correct order", ok and read(path) == expected)
    if ok:
        print("       " + read(path).replace("\n", "\n       ").rstrip())

    # A3. CMD argument with quotes is escaped by JSON
    ok, path = dm.create_dockerfile(folder("quotes"), "alpine:latest",
                                    start_command=["echo", 'say "hi"'])
    check("A3. Quotes inside start_command are escaped",
          ok and 'CMD ["echo", "say \\"hi\\""]' in read(path))

    # A4. Folder is created automatically, and the full path is returned
    target = folder("new/sub/folder")
    ok, path = dm.create_dockerfile(target, "alpine:latest")
    check("A4. Missing folder is created; full path returned",
          ok and path == os.path.join(os.path.abspath(target), "Dockerfile") and os.path.isfile(path))

    # A5-A12. Rejected inputs: error returned and no file written
    bad_inputs = [
        ("A5. Line break in run command (injection)", dict(run_commands=["echo hi\nUSER root"])),
        ("A6. Carriage return in run command", dict(run_commands=["echo hi\rUSER root"])),
        ("A7. Run command ending with a backslash", dict(run_commands=["apt-get install \\"])),
        ("A8. Line break in workdir", dict(workdir="/app\nUSER root")),
        ("A9. Empty / whitespace run command", dict(run_commands=["   "])),
        ("A10. run_commands given as text, not a list", dict(run_commands="echo hi")),
        ("A11. Invalid ports (0, 70000, '8080; RUN x', True)", None),
        ("A12. Invalid start_command ([], 'python app.py', ['python', ''])", None),
    ]
    for title, kwargs in bad_inputs:
        if kwargs is not None:
            target = folder("rejected_" + title.split(".")[0])
            ok, message = dm.create_dockerfile(target, "alpine:latest", **kwargs)
            check(title, not ok and not os.path.exists(os.path.join(target, "Dockerfile")), message)
    port_results = [dm.create_dockerfile(folder("port"), "alpine:latest", expose_port=p)
                    for p in (0, 70000, "8080; RUN x", True)]
    check("A11. Invalid ports (0, 70000, '8080; RUN x', True)",
          all(not ok for ok, _ in port_results) and not os.path.exists(folder("port")),
          port_results[0][1])
    cmd_results = [dm.create_dockerfile(folder("cmd"), "alpine:latest", start_command=c)
                   for c in ([], "python app.py", ["python", ""])]
    check("A12. Invalid start_command ([], 'python app.py', ['python', ''])",
          all(not ok for ok, _ in cmd_results) and not os.path.exists(folder("cmd")),
          cmd_results[0][1])

    # A13. base_image checks
    base_results = [dm.create_dockerfile(folder("base"), b) for b in ("", "   ", "alpine AS evil", None)]
    check("A13. Invalid base_image ('', spaces, 'alpine AS evil', None)",
          all(not ok for ok, _ in base_results) and not os.path.exists(folder("base")),
          base_results[2][1])

    # A14. Port given as a digit string is accepted
    ok, path = dm.create_dockerfile(folder("port_str"), "alpine:latest", expose_port="8080")
    check("A14. expose_port '8080' accepted", ok and "EXPOSE 8080\n" in read(path))

    # A15. Existing Dockerfile is never modified when overwrite=False
    target = folder("protect")
    dm.create_dockerfile(target, "alpine:latest")
    before = read(os.path.join(target, "Dockerfile"))
    ok, message = dm.create_dockerfile(target, "ubuntu:24.04")
    after = read(os.path.join(target, "Dockerfile"))
    check("A15. overwrite=False: existing Dockerfile unchanged", not ok and before == after, message)

    # A16. overwrite=True replaces it, with no temp files left behind
    ok, path = dm.create_dockerfile(target, "ubuntu:24.04", overwrite=True)
    check("A16. overwrite=True replaces it; no temp files left",
          ok and read(path) == "FROM ubuntu:24.04\n" and os.listdir(target) == ["Dockerfile"])

    # A17. Failed replace keeps the old Dockerfile and removes the temp file
    real_replace = dm.os.replace

    def failing_replace(src, dst):
        raise OSError("simulated disk error")

    dm.os.replace = failing_replace
    try:
        ok, message = dm.create_dockerfile(target, "debian:12", overwrite=True)
    finally:
        dm.os.replace = real_replace
    check("A17. Write failure (overwrite=True): old file intact, no temp file",
          not ok and read(path) == "FROM ubuntu:24.04\n" and os.listdir(target) == ["Dockerfile"],
          message)

    # A18. Failed write of a new file leaves no partial Dockerfile
    class FailingFile:
        def __init__(self, real):
            self.real = real

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.real.close()

        def write(self, text):
            self.real.write(text[:5])  # partial write, then failure
            raise OSError("simulated disk full")

        def close(self):
            self.real.close()

    def failing_open(file, mode="r", *args, **kwargs):
        return FailingFile(open(file, mode, *args, **kwargs))

    dm.open = failing_open
    try:
        target = folder("partial")
        ok, message = dm.create_dockerfile(target, "alpine:latest")
    finally:
        del dm.open
    check("A18. Write failure (new file): no partial Dockerfile left",
          not ok and not os.path.exists(os.path.join(target, "Dockerfile")), message)

    # A19-A21. build_image checks that run before Docker
    ok, message = dm.build_image(folder("does-not-exist"), "p1-test:1.0")
    check("A19. build_image: missing folder", not ok and "Folder not found" in message, message)
    os.makedirs(folder("empty"))
    ok, message = dm.build_image(folder("empty"), "p1-test:1.0")
    check("A20. build_image: folder without Dockerfile", not ok and "No Dockerfile" in message, message)
    ok, message = dm.build_image(folder("minimal"), "   ")
    check("A21. build_image: empty tag", not ok and "tag" in message, message)

    # A22. Docker not installed (PATH without docker)
    real_path = os.environ.get("PATH", "")
    os.environ["PATH"] = folder("empty")
    try:
        ok, message = dm.build_image(folder("minimal"), "p1-test:1.0")
    finally:
        os.environ["PATH"] = real_path
    check("A22. build_image: Docker not installed",
          not ok and message == "Docker is not installed or not in PATH.", message)
finally:
    shutil.rmtree(work, ignore_errors=True)

print(f"\n{sum(results)}/{len(results)} Part A tests passed")
