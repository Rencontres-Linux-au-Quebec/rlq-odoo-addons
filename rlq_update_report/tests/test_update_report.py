# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Viewer, menu and isolated page (Odoo test runner). The report files go to a temporary folder (parameter rlq_update_report.folder)."""
import os
import shutil
import tempfile

from odoo.exceptions import UserError
from odoo.tests.common import HttpCase, TransactionCase, new_test_user, tagged

PAGE = ('<!DOCTYPE html><html><head><meta name="rlq-update-report" content="{&quot;score&quot;: 88, &quot;to_update&quot;: 2, '
        '&quot;verdict&quot;: &quot;update&quot;}"></head><body><h1>Updates</h1></body></html>')
PROTECTED = '<html><head><meta name="rlq-update-report" content="{&quot;protected&quot;: true}"></head><body>x</body></html>'
LATEST, OLDER = "pve-security-audit-pve-20261220-063700.html", "pve-security-audit-pve-20261219-063700.html"


def folder_with_reports(env):
    folder = tempfile.mkdtemp(prefix="test-rlq-update-report-")
    for name in (OLDER, LATEST):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write(PAGE)
    env["ir.config_parameter"].sudo().set_param("rlq_update_report.folder", folder)
    return folder


class TestViewer(TransactionCase):
    def setUp(self):
        super().setUp()
        self.folder = folder_with_reports(self.env)
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)

    def test_latest_report_in_a_sandboxed_frame(self):
        viewer = self.env["rlq.update.report.viewer"].create({})
        self.assertEqual((viewer.report_name, viewer.verdict, viewer.to_update, viewer.score, viewer.count), (LATEST, "update", 2, "88 %", 2))
        self.assertIn("/rlq_update_report/file/" + LATEST, viewer.frame)
        self.assertIn('sandbox="allow-popups', viewer.frame)
        self.assertNotIn("allow-scripts", viewer.frame)
        self.assertTrue(viewer.action_download_report()["url"].endswith(LATEST + "?download=1"))

    def test_scripts_for_an_encrypted_report_only(self):
        with open(os.path.join(self.folder, LATEST), "w", encoding="utf-8") as f:
            f.write(PROTECTED)
        viewer = self.env["rlq.update.report.viewer"].create({})
        self.assertTrue(viewer.protected)
        self.assertFalse(viewer.verdict)
        self.assertIn('allow-popups-to-escape-sandbox allow-scripts"', viewer.frame)

    def test_another_report_picked(self):
        self.assertEqual(self.env["rlq.update.report.viewer"].create({"report_name": OLDER}).generated, "2026-12-19 06:37")

    def test_empty_folder_explained(self):
        self.env["ir.config_parameter"].sudo().set_param("rlq_update_report.folder", os.path.join(self.folder, "absent"))
        viewer = self.env["rlq.update.report.viewer"].create({})
        self.assertFalse(viewer.report_name)
        self.assertIn("pve-security-audit.py --html-odoo", viewer.frame)
        with self.assertRaises(UserError):
            viewer.action_download_report()

    def test_log_summary_has_its_own_folder(self):
        name = "collect-all-advise-pve-20261220-070000.html"
        logs = tempfile.mkdtemp(prefix="test-rlq-log-summary-")
        self.addCleanup(shutil.rmtree, logs, ignore_errors=True)
        with open(os.path.join(logs, name), "w", encoding="utf-8") as f:
            f.write(PROTECTED)
        self.env["ir.config_parameter"].sudo().set_param("rlq_update_report.logs_folder", logs)
        viewer = self.env["rlq.log.summary.viewer"].create({})
        self.assertEqual((viewer.report_name, viewer.count, viewer.folder), (name, 1, logs))
        self.assertIn("/rlq_update_report/file/" + name, viewer.frame)
        self.assertIn("28-collect-all-advise.md", viewer.action_open_documentation()["url"])
        self.assertEqual(self.env["rlq.update.report.viewer"].create({}).report_name, LATEST)
        menu = self.env.ref("rlq_update_report.menu_rlq_log_summary_viewer")
        self.assertEqual((menu.parent_id, menu.groups_id), (self.env.ref("rlq_attack_report.menu_rlq_root"), self.env.ref("base.group_system")))

    def test_menu_under_rlq(self):
        menu = self.env.ref("rlq_update_report.menu_rlq_update_report_viewer")
        self.assertEqual(menu.parent_id, self.env.ref("rlq_attack_report.menu_rlq_root"))
        self.assertEqual(menu.groups_id, self.env.ref("base.group_system"))


@tagged("post_install", "-at_install")
class TestPage(HttpCase):
    def test_page_isolated_and_reserved_to_administrators(self):
        folder = folder_with_reports(self.env)
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        new_test_user(self.env, login="update-reader", password="update-reader-pw", groups="base.group_user")
        self.authenticate("update-reader", "update-reader-pw")
        self.assertEqual(self.url_open("/rlq_update_report/file/" + LATEST).status_code, 404)
        self.authenticate("admin", "admin")
        response = self.url_open("/rlq_update_report/file/" + LATEST)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers.get("Content-Security-Policy", "").startswith("sandbox allow-popups"))
        self.assertNotIn("allow-scripts", response.headers["Content-Security-Policy"])
        with open(os.path.join(folder, OLDER), "w", encoding="utf-8") as f:
            f.write(PROTECTED)
        policy = self.url_open("/rlq_update_report/file/" + OLDER).headers["Content-Security-Policy"]
        self.assertIn("allow-scripts", policy)
        self.assertNotIn("allow-same-origin", policy)
        self.assertIn("<h1>Updates</h1>", response.text)
        self.assertEqual(self.url_open("/rlq_update_report/file/..%2F..%2Fetc%2Fpasswd").status_code, 404)
