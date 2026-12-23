"""Person 3 tests: list running containers and stop a container.

Docker is simulated, so nothing on your machine is changed.
"""

import json
import os
import subprocess
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import docker_manager as dm


def result(out="", err="", code=0):
    return subprocess.CompletedProcess([], code, stdout=out, stderr=err)


@mock.patch("docker_manager.subprocess.run")
class ContainerTests(unittest.TestCase):
    def test_list_running(self, run):
        run.return_value = result(json.dumps(
            {"ID": "abc", "Names": "web", "Image": "nginx",
             "Status": "Up 1 minute", "Ports": ""}) + "\n")
        containers = dm.list_running_containers()
        self.assertEqual(containers[0]["name"], "web")
        self.assertEqual(containers[0]["ports"], "-")
        self.assertEqual(run.call_args[0][0][:2], ["docker", "ps"])
        self.assertNotIn("-a", run.call_args[0][0])

    def test_no_containers(self, run):
        run.return_value = result()
        self.assertEqual(dm.list_running_containers(), [])

    def test_bad_output(self, run):
        run.return_value = result("not json")
        with self.assertRaises(dm.DockerError):
            dm.list_running_containers()

    def test_stop(self, run):
        run.return_value = result("abc\n")
        ok, _ = dm.stop_container("abc")
        self.assertTrue(ok)
        self.assertEqual(run.call_args[0][0], ["docker", "stop", "abc"])

    def test_stop_invalid_id(self, run):
        for bad in ("", "   ", "--all"):
            self.assertFalse(dm.stop_container(bad)[0])
        run.assert_not_called()

    def test_stop_unknown_container(self, run):
        run.return_value = result(err="No such container: x", code=1)
        ok, message = dm.stop_container("x")
        self.assertFalse(ok)
        self.assertIn("No such container", message)

    def test_docker_not_installed(self, run):
        run.side_effect = FileNotFoundError
        with self.assertRaises(dm.DockerError):
            dm.list_running_containers()


if __name__ == "__main__":
    unittest.main()
