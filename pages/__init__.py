"""GUI pages. Each file in this folder is owned by one team member."""

from pages.vms_page import VMsPage                          # Person 1
from pages.docker_page import DockerPage                    # Person 2
from pages.containers_page import ContainersPage            # Person 3
from pages.dockerhub_page import DockerHubPage                # Person 4
from pages.overview_page import OverviewPage

__all__ = ["VMsPage", "DockerPage", "ContainersPage", "DockerHubPage", "OverviewPage"]
