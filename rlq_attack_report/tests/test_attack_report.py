# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Viewer and isolated page (Odoo test runner). The report files go to a temporary folder (system parameter rlq_attack_report.folder)."""
import os
import shutil
import tempfile

from odoo.exceptions import UserError
from odoo.tests.common import HttpCase, TransactionCase, new_test_user, tagged

PAGE = "<!DOCTYPE html><html><head></head><body><h1>Attack report</h1><script>document.title='x'</script></body></html>"


def folder_with_reports(env):
    folder = tempfile.mkdtemp(prefix="test-rlq-attack-report-")
    for name in ("NetworkAttacks-odoo18-202611.html", "NetworkAttacks-odoo18-202612.html"):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write(PAGE)
    env["ir.config_parameter"].sudo().set_param("rlq_attack_report.folder", folder)
    return folder


class TestViewer(TransactionCase):
    def setUp(self):
        super().setUp()
        self.folder = folder_with_reports(self.env)
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)

    def test_latest_report_in_a_sandboxed_frame(self):
        viewer = self.env["rlq.attack.report.viewer"].create({})
        self.assertEqual(viewer.report_name, "NetworkAttacks-odoo18-202612.html")
        self.assertEqual((viewer.generated, viewer.host, viewer.count), ("2026-12", "odoo18", 2))   # no meta in the test page: from the name
        self.assertIn("/rlq_attack_report/file/NetworkAttacks-odoo18-202612.html", viewer.frame)
        self.assertIn('sandbox="allow-scripts"', viewer.frame)

    def test_protected_report(self):
        """18.0.1.8.0: an encrypted report is announced as such."""
        viewer = self.env["rlq.attack.report.viewer"].create({})
        self.assertFalse(viewer.protected)
        with open(os.path.join(self.folder, "NetworkAttacks-odoo18-202611.html"), "w", encoding="utf-8") as f:
            f.write('<html><head><meta name="rlq-attack-report" content="{&quot;protected&quot;: true}"></head></html>')
        self.assertTrue(self.env["rlq.attack.report.viewer"].create({"report_name": "NetworkAttacks-odoo18-202611.html"}).protected)

    def test_home_of_the_menu_rlq(self):
        """18.0.1.9.0: an administrator of the system opens the hourly report; another user, the first sub-menu he may open."""
        home = self.env.ref("rlq_attack_report.action_rlq_home")
        self.assertEqual(self.env.ref("rlq_attack_report.menu_rlq_root").action, home)
        self.assertEqual(home.run()["res_model"], "rlq.attack.report.viewer")
        user = self.env["res.users"].create({"name": "RLQ home", "login": "rlq-home", "groups_id": [(6, 0, [self.env.ref("base.group_user").id])]})
        self.assertFalse(home.with_user(user).run())

    def test_another_report_picked(self):
        viewer = self.env["rlq.attack.report.viewer"].create({"report_name": "NetworkAttacks-odoo18-202611.html"})
        self.assertEqual(viewer.generated, "2026-11")

    def test_hourly_default_and_kind_from_the_name(self):
        """18.0.1.6.0: the hourly menu picks an hourly file by default; the frame and the download follow the kind of the file."""
        hourly = os.path.join(self.folder, "hourly")
        os.makedirs(hourly)
        with open(os.path.join(hourly, "NetworkAttacks-odoo18-20261217.html"), "w", encoding="utf-8") as f:
            f.write(PAGE)
        viewer = self.env["rlq.attack.report.viewer"].with_context(rlq_report_kind="hourly").create({})
        self.assertEqual(viewer.report_name, "NetworkAttacks-odoo18-20261217.html")
        self.assertIn("/rlq_attack_report/hourly/NetworkAttacks-odoo18-20261217.html", viewer.frame)
        self.assertEqual(viewer.action_download_report()["url"], "/rlq_attack_report/hourly/NetworkAttacks-odoo18-20261217.html?download=1")

    def test_last_displayed_report_is_the_default(self):
        """18.0.1.7.0: the page shown the last time is the default; the first time, the latest daily report."""
        self.env["rlq.attack.report.viewer"].create({"report_name": "NetworkAttacks-odoo18-202611.html"})
        viewer = self.env["rlq.attack.report.viewer"].create({})
        self.assertEqual(viewer.report_name, "NetworkAttacks-odoo18-202611.html")

    def test_empty_folder_explained(self):
        self.env["ir.config_parameter"].sudo().set_param("rlq_attack_report.folder", os.path.join(self.folder, "absent"))
        viewer = self.env["rlq.attack.report.viewer"].create({})
        self.assertFalse(viewer.report_name)
        self.assertIn("attack-daily-report.py --html-odoo", viewer.frame)

    def test_buttons_outside_the_frame(self):
        """18.0.1.5.0: the download and the documentation are actions of the viewer, not links in the sandboxed frame."""
        viewer = self.env["rlq.attack.report.viewer"].create({})
        action = viewer.action_download_report()
        self.assertEqual(action["url"], "/rlq_attack_report/file/NetworkAttacks-odoo18-202612.html?download=1")
        self.assertEqual(viewer.action_open_documentation()["target"], "new")
        self.assertIn("doc/fr/33-attack-daily-report.md", viewer.action_open_documentation()["url"])
        empty = self.env["rlq.attack.report.viewer"].create({"report_name": False})
        with self.assertRaises(UserError):
            empty.action_download_report()


@tagged("post_install", "-at_install")
class TestPage(HttpCase):
    def test_page_isolated_and_reserved_to_administrators(self):
        folder = folder_with_reports(self.env)
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        new_test_user(self.env, login="attack-reader", password="attack-reader-pw", groups="base.group_user")
        self.authenticate("attack-reader", "attack-reader-pw")
        self.assertEqual(self.url_open("/rlq_attack_report/file/NetworkAttacks-odoo18-202612.html").status_code, 404)
        self.authenticate("admin", "admin")
        response = self.url_open("/rlq_attack_report/file/NetworkAttacks-odoo18-202612.html")
        self.assertEqual(response.status_code, 200)
        self.assertIn("sandbox allow-scripts", response.headers.get("Content-Security-Policy", ""))
        self.assertIn("<h1>Attack report</h1>", response.text)
        self.assertEqual(self.url_open("/rlq_attack_report/file/..%2F..%2Fetc%2Fpasswd").status_code, 404)
