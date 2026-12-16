# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""reports.py without Odoo: python3 -m unittest discover -s rlq_attack_report/tests -p test_reports.py"""
import importlib.util
import os
import shutil
import tempfile
import unittest

_spec = importlib.util.spec_from_file_location("reports", os.path.join(os.path.dirname(__file__), "..", "reports.py"))
reports = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reports)

META = ('<!DOCTYPE html><html><head><title>t</title><meta name="rlq-attack-report" content="{&quot;abnormal&quot;: 3, &quot;days&quot;: 30, '
        '&quot;host&quot;: &quot;odoo18&quot;, &quot;period&quot;: &quot;2026-11-15 -&gt; 2026-12-14&quot;, &quot;version&quot;: &quot;0.10&quot;}"></head>'
        '<body>x</body></html>')


class TestReports(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test-rlq-attack-report-")
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)

    def write(self, name, text=META):
        with open(os.path.join(self.folder, name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_latest_first_with_information(self):
        self.write("2026-12-13_101500_odoo18.html")
        self.write("2026-12-14_160512_odoo18.html")
        self.write("2026-12-14_160512_bbb.html", "<html>no meta</html>")
        self.write("notes.txt")
        self.write("2026-12-14_160512_odoo18.html.tmp")
        found, problem = reports.list_reports(self.folder)
        self.assertEqual(problem, "")
        self.assertEqual([r["name"] for r in found], ["2026-12-14_160512_odoo18.html", "2026-12-14_160512_bbb.html", "2026-12-13_101500_odoo18.html"])
        self.assertEqual(found[0]["generated"], "2026-12-14 16:05:12")
        self.assertEqual((found[0]["host"], found[0]["abnormal"], found[0]["period"]), ("odoo18", 3, "2026-11-15 -> 2026-12-14"))
        self.assertEqual(found[1]["abnormal"], 0)                     # a page without <meta>: still listed

    def test_missing_folder(self):
        self.assertEqual(reports.list_reports(os.path.join(self.folder, "absent")), ([], "missing"))

    def test_only_a_report_of_the_folder_is_served(self):
        self.write("2026-12-14_160512_odoo18.html")
        outside = tempfile.mkdtemp(prefix="test-rlq-attack-report-out-")
        self.addCleanup(shutil.rmtree, outside, ignore_errors=True)
        with open(os.path.join(outside, "secret.html"), "w") as f:
            f.write("x")
        os.symlink(os.path.join(outside, "secret.html"), os.path.join(self.folder, "2026-12-14_170000_link.html"))
        self.assertTrue(reports.report_path(self.folder, "2026-12-14_160512_odoo18.html"))
        for name in ("../etc/passwd", "2026-12-14_160512_odoo18.html/../x", "notes.txt", "2026-12-14_170000_link.html",
                     "2026-12-14_160512_absent.html", ""):
            self.assertIsNone(reports.report_path(self.folder, name), name)


    def write_hourly(self, name, text=META):
        os.makedirs(os.path.join(self.folder, "hourly"), exist_ok=True)
        with open(os.path.join(self.folder, "hourly", name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_hourly_reports_read_from_the_subfolder(self):
        self.write_hourly("rapport-20261214_16.html")
        self.write_hourly("rapport-20261214_17.html")
        self.write_hourly("notes.txt")
        self.write("2026-12-14_160512_odoo18.html")                # a daily report is not an hourly one
        found, problem = reports.list_reports(self.folder, hourly=True)
        self.assertEqual(problem, "")
        self.assertEqual([r["name"] for r in found], ["rapport-20261214_17.html", "rapport-20261214_16.html"])
        self.assertEqual(found[0]["generated"], "2026-12-14 17:00:00")
        self.assertEqual(found[0]["host"], "odoo18")               # from the page itself

    def test_hourly_daily_and_missing(self):
        self.write("2026-12-14_160512_odoo18.html")
        self.assertEqual(reports.list_reports(self.folder, hourly=True), ([], "missing"))   # no hourly subfolder yet
        self.assertEqual(reports.list_reports(self.folder)[0][0]["name"], "2026-12-14_160512_odoo18.html")

    def test_hourly_report_path_only_for_hourly_names(self):
        self.write_hourly("rapport-20261214_16.html")
        self.write("2026-12-14_160512_odoo18.html")
        self.assertTrue(reports.report_path(self.folder, "rapport-20261214_16.html", hourly=True))
        for name in ("2026-12-14_160512_odoo18.html", "../rapport-20261214_16.html", "rapport-20261214_16.html/../x", ""):
            self.assertIsNone(reports.report_path(self.folder, name, hourly=True), name)
        self.assertIsNone(reports.report_path(self.folder, "rapport-20261214_16.html"))   # daily kind: not in the root folder

if __name__ == "__main__":
    unittest.main()
