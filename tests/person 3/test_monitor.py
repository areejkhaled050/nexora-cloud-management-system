"""Run from the project root: python -m unittest tests/test_monitor_page.py -v"""
import os
import sys
import unittest
from types import SimpleNamespace as NS
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import customtkinter as ctk

from pages import monitor_page as mp


class MonitorPageTests(unittest.TestCase):
    def setUp(self):
        self.root = ctk.CTk()
        self.page = mp.MonitorPage(self.root)

    def tearDown(self):
        self.root.destroy()

    def log(self):
        return self.page.log.get("1.0", "end")

    def tick(self, cpu):
        with patch.object(mp.psutil, "cpu_percent", return_value=cpu), \
             patch.object(mp.psutil, "virtual_memory", return_value=NS(percent=10)), \
             patch.object(mp.psutil, "disk_usage", return_value=NS(percent=10)), \
             patch.object(self.page, "after"):
            self.page.tick()

    def test_running_names(self):
        with patch.object(mp.subprocess, "run", return_value=NS(returncode=0, stdout="web\ndb\n")):
            self.assertEqual(mp.running_names(), {"web", "db"})
        with patch.object(mp.subprocess, "run", side_effect=FileNotFoundError):
            self.assertIsNone(mp.running_names())

    def test_label_shows_reading(self):
        self.tick(42)
        self.assertEqual(self.page.charts["cpu"][1].cget("text"), "CPU   42%")

    def test_alert_once_then_rearms(self):
        for cpu in (95, 96, 87, 95):   # stays high: one alert
            self.tick(cpu)
        self.assertEqual(self.log().count("CPU reached"), 1)
        for cpu in (84, 90):           # drops below 85, then rises
            self.tick(cpu)
        self.assertEqual(self.log().count("CPU reached"), 2)

    def test_stopped_container_alert(self):
        self.page.compare({"web", "db"})
        self.page.compare(None)        # Docker unavailable: ignored
        self.page.compare({"db"})
        self.assertIn("Container stopped: web", self.log())
        self.assertNotIn("Container stopped: db", self.log())


if __name__ == "__main__":
    unittest.main()