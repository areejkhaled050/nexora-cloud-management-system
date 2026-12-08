# Nexora Cloud Management System

A desktop app for managing QEMU virtual machines and Docker images and containers, built with Python and CustomTkinter.

## Requirements

- Ubuntu 24.04
- Python 3.12, with `python3-venv` and `python3-tk`
- QEMU 8.2 (`qemu-system-x86`, `qemu-utils`). VMs run in software emulation (TCG), without KVM.
- Docker Engine, with your user in the `docker` group

## Setup

```bash
sudo apt install -y python3-venv python3-tk qemu-system-x86 qemu-utils docker.io docker-buildx
git clone git@github.com:areejkhaled050/nexora-cloud-management-system.git
cd nexora-cloud-management-system
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Project structure

| File | Purpose | Owner |
|---|---|---|
| `main.py` | App window and sidebar navigation | Shared |
| `theme.py` | Shared colours and fonts | Shared |
| `vm_manager.py` | VM functions, one section per person | All |
| `docker_manager.py` | Docker functions, one section per person | All |
| `config.json` | Example VM configuration | Shared |
| `pages/vms_page.py` | Virtual Machines page | Person 1 |
| `pages/docker_page.py` | Docker Management page | Person 2 |
| `pages/containers_page.py` | Containers page | Person 3 |
| `pages/dockerhub_page.py` | DockerHub and Overview pages | Person 4 |

## Git workflow

- `main` holds the stable, integrated project. Nobody pushes to it directly.
- Each member works only on their own branch: `person1`, `person2`, `person3` or `person4`.
- To merge work, open a Pull Request into `main`. It is merged after review.
- Review rotation: Person 1 reviews Person 2, Person 2 reviews Person 3, Person 3 reviews Person 4, Person 4 reviews Person 1.
- After a merge, update your branch: `git switch personX` then `git pull origin main`.
