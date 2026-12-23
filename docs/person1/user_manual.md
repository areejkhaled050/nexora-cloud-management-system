# User Manual: Person 1 Features

Person 1's features are VM configuration, the Virtual Machines page, and Dockerfile creation and image building.

For installation and setup, see the project [README](../../README.md). Run every command below from the project folder with the virtual environment active:

```bash
cd ~/cloud-management-system
source .venv/bin/activate
```

---

## 1. VM configuration in the terminal

```bash
python -c "import vm_manager; print(vm_manager.prompt_vm_config())"
```

Answer each question. Press **Enter** to accept the default shown in `[brackets]`.

| Question | Default | Allowed values |
|---|---|---|
| VM name | (none, required) | Any text |
| RAM in MB | 512 | Whole number greater than 0 |
| Number of CPUs | 1 | Whole number greater than 0 |
| Disk size in GB | 2 | Whole number greater than 0 |
| Disk format | qcow2 | `qcow2` or `raw` |
| ISO path | isos/alpine.iso | Any path (`~` is allowed) |

- If an answer is invalid, a short message explains why and the question is asked again.
- The result is the VM settings, printed as a dictionary.
- Press **Ctrl+C** to cancel.

> Creating the disk and starting the VM is part of Person 3's component.

---

## 2. Virtual Machines page

1. Start the app with `python main.py`.
2. Click **Virtual Machines** in the sidebar.
3. Fill in the form. The defaults are the same as in the terminal version.
   - **Disk format:** choose `qcow2` or `raw` from the list.
   - **ISO path:** type a path, or click **Browse…** to pick an `.iso` file.
4. Click **Create VM**.

The **Output** box shows the result:
- **Green, "VM settings ready":** the settings are valid and listed.
- **Red, "Error: …":** something needs fixing, for example *"RAM in MB must be a whole number greater than 0."*

Screenshots: [`05_vms_page_success.png`](screenshots/05_vms_page_success.png), [`06_vms_page_error.png`](screenshots/06_vms_page_error.png), [`07_vms_page_browse.png`](screenshots/07_vms_page_browse.png).

---

## 3. Creating a Dockerfile and building an image

These are Python functions in `docker_manager.py`. In the full app, the Build controls are on the Docker Management page (Person 2).

**Create a Dockerfile:**
```bash
python -c "import docker_manager as dm; print(dm.create_dockerfile('/tmp/nexora_demo', 'alpine:latest', run_commands=['echo Building Nexora demo'], start_command=['echo', 'Hello from Nexora']))"
cat /tmp/nexora_demo/Dockerfile
```

**Build the image:**
```bash
python -c "import docker_manager as dm; ok, out = dm.build_image('/tmp/nexora_demo', 'nexora-demo:1.0'); print(ok); print(out[-600:])"
docker images nexora-demo
```

**Run it:**
```bash
docker run --rm nexora-demo:1.0
```
This should print `Hello from Nexora`.

Both functions return `(True, result)` on success, or `(False, error message)` on failure. Building can take a few minutes.

Screenshots: [`02_dockerfile_created.png`](screenshots/02_dockerfile_created.png), [`03_docker_build.png`](screenshots/03_docker_build.png), [`04_docker_run.png`](screenshots/04_docker_run.png).
