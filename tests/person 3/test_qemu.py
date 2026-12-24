"""Person 3 tests: qemu-img / qemu-system-x86_64, open, stop and delete VMs.

Run from the project folder:  python -m unittest discover -s tests/person3 -v
QEMU is simulated, so no VM is started and your vms folder is not touched.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
import vm_manager as vm


class VMTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = temp.name
        patcher = mock.patch.object(vm, "VM_FOLDER", self.folder)
        patcher.start()
        self.addCleanup(patcher.stop)
        vm._running.clear()
        self.config = {"name": "test", "ram_mb": 512, "cpus": 2, "disk_size_gb": 2,
                       "disk_format": "qcow2", "iso_path": "missing.iso"}

    def make_disk(self):
        with open(os.path.join(self.folder, "test.qcow2"), "w") as f:
            f.write("disk")
        return vm.list_vms()[0]

    def fake_process(self):
        process = mock.Mock()
        process.poll.return_value = None
        process.wait.side_effect = subprocess.TimeoutExpired("qemu", 1)
        return process

    @mock.patch("vm_manager.subprocess.run")
    def test_create_disk_command(self, run):
        run.return_value.returncode = 0
        ok, path = vm.create_disk(self.config, self.folder)
        self.assertTrue(ok)
        self.assertEqual(run.call_args[0][0],
                         ["qemu-img", "create", "-f", "qcow2", path, "2G"])

    @mock.patch("vm_manager.subprocess.run")
    def test_existing_disk_is_not_overwritten(self, run):
        self.make_disk()
        ok, message = vm.create_disk(self.config, self.folder)
        self.assertFalse(ok)
        self.assertIn("already exists", message)
        run.assert_not_called()

    def test_qemu_command(self):
        command = vm.build_qemu_command(self.config, "a,b.qcow2")
        self.assertEqual(command[0], "qemu-system-x86_64")
        self.assertEqual(command[command.index("-m") + 1], "512")
        self.assertEqual(command[command.index("-smp") + 1], "2")
        self.assertIn("file=a,,b.qcow2,format=qcow2", command)
        self.assertNotIn("-enable-kvm", command)

    def test_list_without_saved_settings(self):
        found = self.make_disk()
        self.assertEqual((found["name"], found["ram_mb"], found["running"]),
                         ("test", 512, False))

    @mock.patch("vm_manager.subprocess.Popen")
    def test_open_then_stop(self, popen):
        popen.return_value = self.fake_process()
        ok, _ = vm.open_vm(self.make_disk())
        self.assertTrue(ok)
        self.assertTrue(vm.list_vms()[0]["running"])
        self.assertNotIn("-cdrom", popen.call_args[0][0])  # ISO does not exist
        ok, _ = vm.stop_vm(vm.list_vms()[0])
        self.assertTrue(ok)
        popen.return_value.terminate.assert_called_once()

    @mock.patch("vm_manager.subprocess.Popen", side_effect=FileNotFoundError("qemu"))
    def test_open_without_qemu(self, _popen):
        ok, message = vm.open_vm(self.make_disk())
        self.assertFalse(ok)
        self.assertIn("Could not start QEMU", message)

    def test_delete_stopped_vm(self):
        ok, _ = vm.delete_vm(self.make_disk())
        self.assertTrue(ok)
        self.assertEqual(vm.list_vms(), [])

    def test_running_vm_is_not_deleted(self):
        found = self.make_disk()
        found["running"] = True
        ok, _ = vm.delete_vm(found)
        self.assertFalse(ok)
        self.assertTrue(os.path.exists(found["path"]))


if __name__ == "__main__":
    unittest.main()
