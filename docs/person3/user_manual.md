# User Manual: Person 3 Features

For installation, see the project [README](../../README.md). Start the app with `python main.py`.

## 1. Virtual machines

1. Open **Virtual Machines**, fill in the form and click **Create VM**.
2. Under **Existing Virtual Machines**:
   - **Open** boots the VM. If its disk is empty, it boots from the ISO.
   - **Stop** powers it off.
   - **Delete** removes a stopped VM and its disk.

If a VM shows "not a bootable disk", set a valid **ISO path** and open it again.

## 2. Containers

1. Make sure Docker is running, then open **Containers**.
2. **■** stops a running container; **▶** starts a stopped one.
3. Use the search box to filter by name, image or ID, and **Refresh** to reload.
4. **Run Container** asks for an image name, such as `nginx`.

## Common problems

| Message | Fix |
|---|---|
| Cannot connect to Docker | Start Docker (Docker Desktop on Windows) |
| Could not start QEMU | Install QEMU and add it to PATH |
