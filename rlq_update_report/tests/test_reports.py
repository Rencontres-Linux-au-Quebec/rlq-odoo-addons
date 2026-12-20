# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""reports.py without Odoo: python3 -m unittest discover -s rlq_update_report/tests -p test_reports.py"""
import importlib.util
import os
import shutil
import tempfile
import unittest

_spec = importlib.util.spec_from_file_location("update_reports", os.path.join(os.path.dirname(__file__), "..", "reports.py"))
reports = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(reports)

META = ('<!DOCTYPE html><html><head><meta name="rlq-update-report" content="{&quot;host&quot;: &quot;pve.example.org&quot;, '
        '&quot;machines&quot;: 4, &quot;score&quot;: 88, &quot;to_update&quot;: 2, &quot;unreachable&quot;: 0, '
        '&quot;verdict&quot;: &quot;update&quot;, &quot;version&quot;: &quot;1.63&quot;}"></head><body>x</body></html>')
LATEST, OLDER = "pve-security-audit-pve-20261220-063700.html", "pve-security-audit-pve-2-20261219-063700.html"


class TestReports(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test-rlq-update-report-")
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)

    def write(self, name, text=META):
        with open(os.path.join(self.folder, name), "w", encoding="utf-8") as f:
            f.write(text)

    def test_latest_first_with_information(self):
        self.write(OLDER, "<html>no meta</html>")
        self.write(LATEST)
        self.write("notes.txt")
        self.write("." + LATEST + ".tmp")
        found, problem = reports.list_reports(self.folder)
        self.assertEqual(problem, "")
        self.assertEqual([r["name"] for r in found], [LATEST, OLDER])
        self.assertEqual((found[0]["generated"], found[0]["host"], found[0]["verdict"]), ("2026-12-20 06:37", "pve.example.org", "update"))
        self.assertEqual((found[0]["machines"], found[0]["to_update"], found[0]["score"]), (4, 2, 88))
        self.assertEqual((found[1]["host"], found[1]["verdict"], found[1]["score"]), ("pve-2", "", None))     # no <meta>: from the name

    def test_protected_report(self):
        self.write(LATEST, '<meta name="rlq-update-report" content="{&quot;protected&quot;: true}">')
        self.write(OLDER)
        self.assertEqual([r["protected"] for r in reports.list_reports(self.folder)[0]], [True, False])

    def test_damaged_meta_ignored(self):
        for content in ("{", "[1]", "{&quot;verdict&quot;: &quot;x&quot;, &quot;score&quot;: &quot;&lt;b&gt;&quot;}"):
            self.write(LATEST, '<meta name="rlq-update-report" content="%s">' % content)
            info = reports.list_reports(self.folder)[0][0]
            self.assertEqual((info["verdict"], info["score"], info["host"]), ("", None, "pve"), content)

    def test_kinds_are_kept_apart(self):
        logs = "collect-all-advise-pve-20261220-070000.html"
        self.write(LATEST)
        self.write(logs, '<meta name="rlq-update-report" content="{&quot;protected&quot;: true}">')
        self.assertEqual([r["name"] for r in reports.list_reports(self.folder)[0]], [LATEST])
        self.assertEqual([(r["name"], r["protected"]) for r in reports.list_reports(self.folder, "logs")[0]], [(logs, True)])
        self.assertEqual([reports.kind_of(n) for n in (LATEST, logs, "collect-all-advise-x.html", None)], ["update", "logs", None, None])

    def test_missing_folder(self):
        self.assertEqual(reports.list_reports(os.path.join(self.folder, "absent")), ([], "missing"))

    def test_only_a_report_of_the_folder_is_served(self):
        self.write(LATEST)
        outside = tempfile.mkdtemp(prefix="test-rlq-update-report-out-")
        self.addCleanup(shutil.rmtree, outside, ignore_errors=True)
        with open(os.path.join(outside, "secret.html"), "w") as f:
            f.write("x")
        link = "pve-security-audit-link-20261220-063700.html"
        os.symlink(os.path.join(outside, "secret.html"), os.path.join(self.folder, link))
        self.assertTrue(reports.report_path(self.folder, LATEST))
        for name in ("../etc/passwd", LATEST + "/../x", "notes.txt", link, OLDER, "", None):
            self.assertIsNone(reports.report_path(self.folder, name), name)


if __name__ == "__main__":
    unittest.main()
