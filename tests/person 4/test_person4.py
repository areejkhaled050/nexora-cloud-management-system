"""Unit tests for Person 4 components.

Covers:
- vm_validation.py (all validation rules)
- vm_manager.validate_vm_config / count_vms
- docker_manager.search_dockerhub / pull_image / count_* / _count_docker_ids

Docker and filesystem effects are mocked so these tests run without Docker.
"""

import json
import os
import subprocess
import tempfile
import unittest
from unittest import mock

import docker_manager as dm
import vm_manager
import vm_validation as vv


class ValidationRulesTests(unittest.TestCase):
    def test_validate_vm_name_rules(self):
        self.assertIsNone(vv.validate_vm_name("alpine-test_1"))
        self.assertEqual(vv.validate_vm_name(""), "VM name cannot be empty.")
        self.assertEqual(vv.validate_vm_name("a" * 51), "VM name must be 50 characters or fewer.")
        self.assertEqual(
            vv.validate_vm_name("bad name!"),
            "VM name can only contain letters, numbers, - and _.",
        )
        self.assertEqual(vv.validate_vm_name("123"), "VM name cannot be a number.")
        self.assertEqual(vv.validate_vm_name("007"), "VM name cannot be a number.")

    def test_validate_disk_format(self):
        self.assertIsNone(vv.validate_disk_format("qcow2"))
        self.assertIsNone(vv.validate_disk_format(" RAW "))
        self.assertEqual(vv.validate_disk_format("vmdk"), "Disk format must be one of: qcow2, raw.")

    def test_validate_ram_cpu_disk_limits(self):
        # Upper limits are read from this machine (free RAM, CPU count, free disk).
        self.assertIn("at least 512 MB", vv.validate_ram(256))
        self.assertEqual(vv.validate_ram("abc"), "RAM must be a whole number (in MB).")
        self.assertIn("free now", vv.validate_ram(vv.free_ram_mb() + 1))

        self.assertIsNone(vv.validate_cpus(1))
        self.assertIn("between 1 and", vv.validate_cpus(0))
        self.assertEqual(vv.validate_cpus("x"), "CPU count must be a whole number.")
        self.assertIn("between 1 and", vv.validate_cpus((os.cpu_count() or 1) + 1))

        self.assertIn("at least 1 GB", vv.validate_disk_size(0))
        self.assertEqual(vv.validate_disk_size("x"), "Disk size must be a whole number (in GB).")
        self.assertIn("free now", vv.validate_disk_size(10 ** 6))

    def test_validate_iso(self):
        with tempfile.TemporaryDirectory() as td:
            iso = os.path.join(td, "test.iso")
            with open(iso, "wb") as f:
                f.write(b"iso")
            self.assertIsNone(vv.validate_iso(iso))
            self.assertEqual(vv.validate_iso(""), "ISO path cannot be empty.")
            self.assertEqual(vv.validate_iso(os.path.join(td, "a.txt")), "The file must end with .iso.")
            self.assertIn("ISO file not found", vv.validate_iso(os.path.join(td, "missing.iso")))

    def test_validate_disk_location(self):
        with tempfile.TemporaryDirectory() as td:
            disk = os.path.join(td, "vm.qcow2")
            self.assertIsNone(vv.validate_disk_location(disk))
            self.assertEqual(vv.validate_disk_location(""), "Disk file path cannot be empty.")
            bad = os.path.join(td, "nodir", "vm.qcow2")
            self.assertIn("Folder does not exist", vv.validate_disk_location(bad))

    def test_validate_vm_settings_collects_errors(self):
        result = vv.validate_vm_settings("", "abc", 0, 0, "")
        self.assertFalse(result["success"])
        self.assertGreaterEqual(len(result["errors"]), 4)


class VmManagerPerson4Tests(unittest.TestCase):
    def test_validate_vm_config_missing_keys(self):
        result = vm_manager.validate_vm_config({"name": "vm"})
        self.assertFalse(result["success"])
        self.assertTrue(any("Missing setting:" in e for e in result["errors"]))
        self.assertFalse(vm_manager.validate_vm_config("nope")["success"])

    def test_validate_vm_config_valid(self):
        with tempfile.TemporaryDirectory() as td:
            iso = os.path.join(td, "alpine.iso")
            with open(iso, "wb") as f:
                f.write(b"x")
            config = {
                "name": "alpine-test",
                "ram_mb": 512,
                "cpus": 1,
                "disk_size_gb": 2,
                "disk_format": "qcow2",
                "iso_path": iso,
            }
            # Free RAM varies between machines, so fix it for a deterministic test.
            with mock.patch("vm_validation.free_ram_mb", return_value=8192):
                result = vm_manager.validate_vm_config(config, disk_dir=td)
            self.assertTrue(result["success"], result)
            self.assertEqual(result["errors"], [])

    def test_validate_vm_config_invalid_values(self):
        config = {
            "name": "bad name",
            "ram_mb": 64,
            "cpus": 0,
            "disk_size_gb": 9999,
            "disk_format": "vmdk",
            "iso_path": "missing.iso",
        }
        result = vm_manager.validate_vm_config(config, disk_dir=".")
        self.assertFalse(result["success"])
        joined = "\n".join(result["errors"])
        self.assertIn("VM name", joined)
        self.assertIn("Disk format", joined)
        self.assertIn("RAM must be at least", joined)

        numeric = dict(config, name="123")
        num_result = vm_manager.validate_vm_config(numeric, disk_dir=".")
        self.assertFalse(num_result["success"])
        self.assertIn("VM name cannot be a number.", num_result["errors"])

    def test_count_vms(self):
        with tempfile.TemporaryDirectory() as td:
            for name in ["a.qcow2", "b.raw", "notes.txt"]:
                open(os.path.join(td, name), "w").close()
            result = vm_manager.count_vms(td)
            self.assertEqual(result, {"success": True, "count": 2})
        self.assertEqual(vm_manager.count_vms(os.path.join(td, "nope")), {"success": True, "count": 0})


class DockerHubPerson4Tests(unittest.TestCase):
    def test_search_dockerhub_empty(self):
        self.assertEqual(dm.search_dockerhub("   "), {"success": False, "error": "Search term cannot be empty."})

    def test_search_dockerhub_success(self):
        payload = "\n".join([
            json.dumps({"Name": "alpine", "Description": "Small", "StarCount": "100", "IsOfficial": "true"}),
            json.dumps({"Name": "alpine/git", "Description": "Git", "StarCount": "5", "IsOfficial": "false"}),
        ])
        fake = mock.Mock(returncode=0, stdout=payload, stderr="")
        with mock.patch("docker_manager.subprocess.run", return_value=fake) as run:
            result = dm.search_dockerhub("alpine", limit=2)
        self.assertTrue(result["success"])
        self.assertEqual(len(result["images"]), 2)
        self.assertEqual(result["images"][0]["name"], "alpine")
        cmd = run.call_args.args[0]
        self.assertEqual(cmd[:3], ["docker", "search", "alpine"])
        self.assertIn("--limit", cmd)

    def test_search_dockerhub_errors(self):
        with mock.patch("docker_manager.subprocess.run", side_effect=FileNotFoundError):
            self.assertIn("Docker is not installed", dm.search_dockerhub("alpine")["error"])
        with mock.patch("docker_manager.subprocess.run", side_effect=subprocess.TimeoutExpired(cmd="docker", timeout=30)):
            self.assertIn("timed out", dm.search_dockerhub("alpine")["error"].lower())
        fake = mock.Mock(returncode=1, stdout="", stderr="daemon down")
        with mock.patch("docker_manager.subprocess.run", return_value=fake):
            result = dm.search_dockerhub("alpine")
            self.assertFalse(result["success"])
            self.assertIn("daemon down", result["error"])

    def test_pull_image_validation_and_success(self):
        self.assertFalse(dm.pull_image("")["success"])
        self.assertFalse(dm.pull_image("-bad")["success"])
        self.assertFalse(dm.pull_image("bad name")["success"])

        fake = mock.Mock(returncode=0, stdout="Downloaded", stderr="")
        with mock.patch("docker_manager.subprocess.run", return_value=fake) as run:
            result = dm.pull_image("alpine:latest")
        self.assertTrue(result["success"])
        self.assertEqual(run.call_args.args[0], ["docker", "pull", "alpine:latest"])

    def test_pull_image_errors(self):
        with mock.patch("docker_manager.subprocess.run", side_effect=FileNotFoundError):
            self.assertIn("Docker is not installed", dm.pull_image("alpine")["error"])
        fake = mock.Mock(returncode=1, stdout="", stderr="not found")
        with mock.patch("docker_manager.subprocess.run", return_value=fake):
            result = dm.pull_image("nosuchimage")
            self.assertFalse(result["success"])

    def test_count_helpers(self):
        fake = mock.Mock(returncode=0, stdout="abc\nabc\n\ndef\n", stderr="")
        with mock.patch("docker_manager.subprocess.run", return_value=fake):
            self.assertEqual(dm._count_docker_ids(["docker", "images", "-q"]), {"success": True, "count": 2})
            self.assertEqual(dm.count_local_images(), {"success": True, "count": 2})
            self.assertEqual(dm.count_running_containers(), {"success": True, "count": 2})

        with mock.patch("docker_manager.subprocess.run", side_effect=FileNotFoundError):
            self.assertFalse(dm.count_local_images()["success"])
        bad = mock.Mock(returncode=1, stdout="", stderr="Docker is not running")
        with mock.patch("docker_manager.subprocess.run", return_value=bad):
            res = dm.count_running_containers()
            self.assertFalse(res["success"])
            self.assertIn("Docker is not running", res["error"])


if __name__ == "__main__":
    unittest.main()
