# User Manual: Person 3 Features

For installation, see the project [README](../../README.md). The Monitoring page also needs `psutil` (`pip install psutil`). Start the app with `python main.py`.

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

## 3. Monitoring

1. Open **Monitoring** in the sidebar.
2. The four charts show CPU, RAM and disk use (%) and network traffic (KB/s, sent plus received), updated every second.
3. A pop-up appears when CPU, RAM or disk reaches 90%, or a running container stops. The pop-up closes after 5 seconds and is visible from any page.
4. The **Alerts** box keeps the history, newest first, until you close the app.

Container alerts need Docker running and can take about 5 seconds to appear.

## Common problems

| Message | Fix |
|---|---|
| Cannot connect to Docker | Start Docker (Docker Desktop on Windows) |
| Could not start QEMU | Install QEMU and add it to PATH |
| No module named 'psutil' | `pip install psutil` |
