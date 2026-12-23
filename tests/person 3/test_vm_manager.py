"""Automated tests for Person 3's QEMU/virtual-disk functions.

Run from the project root:
    python -m unittest discover -s tests -v

These tests mock external QEMU processes, so they do not create a real VM
or require QEMU to be installed. A separate manual boot test is described
at the bottom of this file.
"""

import os
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch

import sys
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import vm_manager


class TestQemuCommand(unittest.TestCase):
    def setUp(self):
        self.config = {
            "name": "alpine-test",
            "ram_mb": 512,
            "cpus": 1,
            "disk_size_gb": 2,
            "disk_format": "qcow2",
            "iso_path": "isos/alpine-x86_64.iso",
        }

    def test_command_contains_vm_settings(self):
        command = vm_manager.build_qemu_command(self.config, "vms/alpine-test.qcow2")

        self.assertEqual(command[0], "qemu-system-x86_64")
        self.assertIn("-name", command)
        self.assertIn("alpine-test", command)
        self.assertIn("-m", command)
        self.assertIn("512", command)
        self.assertIn("-smp", command)
        self.assertIn("1", command)
        self.assertIn("-cdrom", command)
        self.assertIn("isos/alpine-x86_64.iso", command)
        self.assertIn("-boot", command)
        self.assertNotIn("-enable-kvm", command)

    def test_disk_path_commas_are_escaped(self):
        command = vm_manager.build_qemu_command(self.config, "vms/my,vm.qcow2")
        drive_index = command.index("-drive")
        self.assertEqual(command[drive_index + 1], "file=vms/my,,vm.qcow2,format=qcow2")


class TestCreateDisk(unittest.TestCase):
    def setUp(self):
        self.config = {
            "name": "unit-test-vm",
            "ram_mb": 512,
            "cpus": 1,
            "disk_size_gb": 2,
            "disk_format": "qcow2",
            "iso_path": "test.iso",
        }

    @patch("vm_manager.subprocess.run")
    def test_creates_disk_with_qemu_img(self, mock_run):
        mock_run.return_value = subprocess.CompletedProcess([], 0, "", "")

        with tempfile.TemporaryDirectory() as temp_dir:
            success, result = vm_manager.create_disk(self.config, folder=temp_dir)

        self.assertTrue(success)
        self.assertEqual(result, os.path.join(temp_dir, "unit-test-vm.qcow2"))
        command = mock_run.call_args.args[0]
        self.assertEqual(command[:4], ["qemu-img", "create", "-f", "qcow2"])
        self.assertEqual(command[-1], "2G")

    def test_rejects_existing_disk(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            disk_path = os.path.join(temp_dir, "unit-test-vm.qcow2")
            with open(disk_path, "w", encoding="utf-8") as disk:
                disk.write("existing disk")

            success, message = vm_manager.create_disk(self.config, folder=temp_dir)

        self.assertFalse(success)
        self.assertIn("Disk already exists", message)

    def test_rejects_invalid_vm_name(self):
        config = dict(self.config, name="bad/name")

        with tempfile.TemporaryDirectory() as temp_dir:
            success, message = vm_manager.create_disk(config, folder=temp_dir)

        self.assertFalse(success)
        self.assertIn("VM name", message)


class TestStartVm(unittest.TestCase):
    def setUp(self):
        self.config = {
            "name": "unit-test-vm",
            "ram_mb": 512,
            "cpus": 1,
            "disk_size_gb": 2,
            "disk_format": "qcow2",
            "iso_path": "test.iso",
        }

    @patch("vm_manager.subprocess.Popen")
    def test_returns_success_when_qemu_stays_running(self, mock_popen):
        fake_process = Mock()
        fake_process.wait.side_effect = subprocess.TimeoutExpired(cmd="qemu", timeout=1)
        fake_process.pid = 12345
        mock_popen.return_value = fake_process

        with tempfile.TemporaryDirectory() as temp_dir:
            disk_path = os.path.join(temp_dir, "unit-test-vm.qcow2")
            success, result = vm_manager.start_vm(self.config, disk_path)
            log_path = os.path.join(temp_dir, "unit-test-vm.log")

            self.assertTrue(os.path.isfile(log_path))

        self.assertTrue(success)
        self.assertIs(result, fake_process)
        mock_popen.assert_called_once()

    @patch("vm_manager.subprocess.Popen", side_effect=OSError("QEMU not found"))
    def test_reports_qemu_start_error(self, mock_popen):
        with tempfile.TemporaryDirectory() as temp_dir:
            disk_path = os.path.join(temp_dir, "unit-test-vm.qcow2")
            success, message = vm_manager.start_vm(self.config, disk_path)

        self.assertFalse(success)
        self.assertIn("Could not start QEMU", message)


if __name__ == "__main__":
    unittest.main(verbosity=2)


# MANUAL END-TO-END CHECK (real QEMU + Alpine ISO):
# 1. Run the app and create a VM using an x86_64 Alpine Standard ISO.
# 2. Confirm the QEMU window reaches "Welcome to Alpine Linux" and
#    displays the "localhost login:" prompt.
# 3. Log in as root. The prompt should become "localhost:~#".
# 4. Run: cat /etc/os-release
# This manual check proves the guest OS booted. The automated tests above
# only test our Python/QEMU command integration; they do not boot Alpine.
