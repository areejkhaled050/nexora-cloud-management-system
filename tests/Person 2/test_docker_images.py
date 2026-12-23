
import json
import os
import sys
import subprocess
import unittest
from unittest import mock

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
))

import docker_manager as dm


def completed(stdout="", stderr="", returncode=0):
    return subprocess.CompletedProcess(
        args=[],
        returncode=returncode,
        stdout=stdout,
        stderr=stderr
    )


class TestListImages(unittest.TestCase):

    @mock.patch("docker_manager.subprocess.run")
    def test_list_images_success(self, mock_run):
        mock_run.return_value = completed(
            stdout=(
                '{"Repository":"python","Tag":"3.12-alpine",'
                '"ID":"abc123","Size":"50MB","CreatedSince":"2 days ago"}\n'
            )
        )

        result = dm.list_images()

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0], {
            "repository": "python",
            "tag": "3.12-alpine",
            "id": "abc123",
            "size": "50MB",
            "created": "2 days ago"
        })

    @mock.patch("docker_manager.subprocess.run")
    def test_empty_output(self, mock_run):
        mock_run.return_value = completed(stdout="")

        self.assertEqual(dm.list_images(), [])

    @mock.patch("docker_manager.subprocess.run")
    def test_blank_lines_are_ignored(self, mock_run):
        mock_run.return_value = completed(
            stdout="\n  \n"
        )

        self.assertEqual(dm.list_images(), [])

    @mock.patch("docker_manager.subprocess.run")
    def test_missing_json_fields(self, mock_run):
        mock_run.return_value = completed(
            stdout='{"Repository":"ubuntu"}\n'
        )

        result = dm.list_images()

        self.assertEqual(result[0]["repository"], "ubuntu")
        self.assertEqual(result[0]["tag"], "")
        self.assertEqual(result[0]["id"], "")

    @mock.patch("docker_manager.subprocess.run")
    def test_invalid_json(self, mock_run):
        mock_run.return_value = completed(
            stdout="invalid json\n"
        )

        with self.assertRaises(dm.DockerError):
            dm.list_images()

    @mock.patch("docker_manager.subprocess.run")
    def test_docker_not_installed(self, mock_run):
        mock_run.side_effect = FileNotFoundError

        with self.assertRaises(dm.DockerError):
            dm.list_images()

    @mock.patch("docker_manager.subprocess.run")
    def test_timeout(self, mock_run):
        mock_run.side_effect = subprocess.TimeoutExpired(
            cmd="docker", timeout=30
        )

        with self.assertRaises(dm.DockerError):
            dm.list_images()

    @mock.patch("docker_manager.subprocess.run")
    def test_os_error(self, mock_run):
        mock_run.side_effect = OSError("Test error")

        with self.assertRaises(dm.DockerError):
            dm.list_images()

    @mock.patch("docker_manager.subprocess.run")
    def test_permission_denied(self, mock_run):
        mock_run.return_value = completed(
            stderr="permission denied",
            returncode=1
        )

        with self.assertRaises(dm.DockerError):
            dm.list_images()

    @mock.patch("docker_manager.subprocess.run")
    def test_docker_connection_error(self, mock_run):
        mock_run.return_value = completed(
            stderr="Cannot connect to the Docker daemon",
            returncode=1
        )

        with self.assertRaises(dm.DockerError):
            dm.list_images()


class TestSearchLocalImage(unittest.TestCase):

    def setUp(self):
        self.images = [
            {
                "repository": "python",
                "tag": "3.12-alpine",
                "id": "abc123",
                "size": "50MB",
                "created": "2 days ago"
            },
            {
                "repository": "mypythonapp",
                "tag": "1.0",
                "id": "def456",
                "size": "100MB",
                "created": "3 days ago"
            },
            {
                "repository": "nginx",
                "tag": "latest",
                "id": "ghi789",
                "size": "150MB",
                "created": "5 days ago"
            }
        ]

    @mock.patch("docker_manager.list_images")
    def test_search_by_repository(self, mock_list):
        mock_list.return_value = self.images

        result = dm.search_local_image("python")

        self.assertEqual(len(result), 2)

    @mock.patch("docker_manager.list_images")
    def test_search_by_tag(self, mock_list):
        mock_list.return_value = self.images

        result = dm.search_local_image("3.12")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["repository"], "python")

    @mock.patch("docker_manager.list_images")
    def test_search_repository_and_tag(self, mock_list):
        mock_list.return_value = self.images

        result = dm.search_local_image("python:3.12")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["tag"], "3.12-alpine")

    @mock.patch("docker_manager.list_images")
    def test_search_case_insensitive(self, mock_list):
        mock_list.return_value = self.images

        result = dm.search_local_image("PYTHON")

        self.assertEqual(len(result), 2)

    @mock.patch("docker_manager.list_images")
    def test_search_no_match(self, mock_list):
        mock_list.return_value = self.images

        result = dm.search_local_image("not_found")

        self.assertEqual(result, [])

    @mock.patch("docker_manager.list_images")
    def test_search_tag_only(self, mock_list):
        mock_list.return_value = self.images

        result = dm.search_local_image(":latest")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["repository"], "nginx")

    @mock.patch("docker_manager.list_images")
    def test_empty_query(self, mock_list):
        for query in ["", "   ", None, 123]:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    dm.search_local_image(query)

        mock_list.assert_not_called()

    @mock.patch("docker_manager.list_images")
    def test_docker_error_propagates(self, mock_list):
        mock_list.side_effect = dm.DockerError("Docker unavailable")

        with self.assertRaises(dm.DockerError):
            dm.search_local_image("python")


if __name__ == "__main__":
    unittest.main()
