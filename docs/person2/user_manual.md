
# Person 2 – Docker Images User Manual

## 1. Overview

The Docker Images section allows users to browse and search Docker images stored locally on their machine.

It is available in the **Docker Management** page under the **Images** tab.

## 2. Opening the Images Tab

1. Open the Nexora Cloud Management System.
2. Navigate to **Docker Management** from the sidebar.
3. Select the **Images** tab.
4. The application automatically loads the available local Docker images.

Make sure Docker Desktop or Docker Engine is running.

## 3. Viewing Local Images

The Images tab displays information about locally available Docker images, including:

- Repository: Image name.
- Tag: Image version or tag.
- Image ID: Docker image identifier.
- Size: Image storage size.
- Created: How long ago the image was created.

The page also displays summary information about the available local images.

## 4. Searching for an Image

1. Locate the search field.
2. Enter an image name or tag.
3. Click **Search** or press Enter.

Examples:

- `nginx`
- `python`
- `nginx:latest`
- `python:3.12-alpine`

The search supports partial names and is case-insensitive.

If no image matches the search, the application displays a message indicating that no matching image was found.

## 5. Showing All Images

Click **Show all** to clear the current search and display all locally available images again.

## 6. Refreshing the Image List

Click **Refresh** to reload the local Docker image list.

This is useful after building or pulling a new image.

## 7. Troubleshooting

| Problem | Suggested Action |
|---|---|
| Cannot load images | Make sure Docker Desktop or Docker Engine is running |
| Docker is not installed | Install Docker and ensure its command is available |
| Permission denied | Check Docker access permissions |
| No images found | Pull or build an image first |
| Search returns no results | Check the image name or tag |

## 8. Notes

- This section displays images stored locally.
- Searching does not download images from Docker Hub.
- DockerHub search and image pulling are handled separately in the DockerHub section.

