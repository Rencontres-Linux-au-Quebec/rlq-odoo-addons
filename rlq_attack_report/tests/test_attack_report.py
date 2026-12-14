# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Reports kept, rights of the publisher account, viewer and isolated page (Odoo test runner)."""
from datetime import datetime, timedelta

from odoo.exceptions import AccessError
from odoo.tests.common import HttpCase, TransactionCase, new_test_user, tagged

PAGE = "<!DOCTYPE html><html><body><h1>Attack report</h1><script>document.title='x'</script></body></html>"


class TestKeep(TransactionCase):
    def setUp(self):
        super().setUp()
        self.reports = self.env["rlq.attack.report"].sudo()
        self.env["ir.config_parameter"].sudo().set_param("rlq_attack_report.keep", "3")

    def add(self, host, hours_ago):
        return self.reports.create({"host": host, "html": PAGE, "generated_at": datetime(2026, 12, 14, 12) - timedelta(hours=hours_ago)})

    def test_latest_reports_kept_per_server(self):
        for hours in range(5):
            self.add("odoo18", hours)
        self.add("yuno", 0)
        kept = self.reports.search([("host", "=", "odoo18")])
        self.assertEqual(len(kept), 3)
        self.assertEqual(kept.mapped("generated_at")[0], datetime(2026, 12, 14, 12))     # the latest first
        self.assertEqual(self.reports.search_count([("host", "=", "yuno")]), 1)           # another server is not touched

    def test_invalid_parameter_gives_the_default(self):
        self.env["ir.config_parameter"].sudo().set_param("rlq_attack_report.keep", "beaucoup")
        from odoo.addons.rlq_attack_report.models.rlq_attack_report import KEEP_DEFAULT, keep_count
        self.assertEqual(keep_count(self.env), KEEP_DEFAULT)

    def test_label_holds_date_and_server(self):
        report = self.add("odoo18", 0)
        report.period = "2026-11-15 -> 2026-12-14"
        self.assertIn("odoo18", report.display_label)
        self.assertIn("2026-11-15", report.display_label)


class TestRights(TransactionCase):
    def setUp(self):
        super().setUp()
        self.robot = new_test_user(self.env, login="attack-robot", groups="base.group_user,rlq_attack_report.group_rlq_attack_report_publisher")
        self.other = new_test_user(self.env, login="attack-other", groups="base.group_user")

    def test_publisher_creates_and_reads_only_its_reports(self):
        mine = self.env["rlq.attack.report"].with_user(self.robot).create({"host": "odoo18", "html": PAGE})
        theirs = self.env["rlq.attack.report"].sudo().create({"host": "bbb", "html": PAGE})
        visible = self.env["rlq.attack.report"].with_user(self.robot).search([])
        self.assertIn(mine, visible)
        self.assertNotIn(theirs, visible)

    def test_ordinary_user_has_no_access(self):
        with self.assertRaises(AccessError):
            self.env["rlq.attack.report"].with_user(self.other).create({"host": "x", "html": PAGE})
        with self.assertRaises(AccessError):
            self.env["rlq.attack.report"].with_user(self.other).search([])

    def test_viewer_shows_the_latest_report_in_a_sandboxed_frame(self):
        self.env["rlq.attack.report"].sudo().create({"host": "odoo18", "html": PAGE, "generated_at": datetime(2026, 12, 13, 12)})
        latest = self.env["rlq.attack.report"].sudo().create({"host": "odoo18", "html": PAGE, "generated_at": datetime(2026, 12, 14, 12)})
        viewer = self.env["rlq.attack.report.viewer"].create({})
        self.assertEqual(viewer.report_id, latest)
        self.assertIn(f"/rlq_attack_report/{latest.id}/html", viewer.frame)
        self.assertIn('sandbox="allow-scripts"', viewer.frame)


@tagged("post_install", "-at_install")
class TestPage(HttpCase):
    def test_page_isolated_and_reserved_to_administrators(self):
        report = self.env["rlq.attack.report"].sudo().create({"host": "odoo18", "html": PAGE})
        new_test_user(self.env, login="attack-reader", password="attack-reader-pw", groups="base.group_user")
        self.authenticate("attack-reader", "attack-reader-pw")
        self.assertEqual(self.url_open(f"/rlq_attack_report/{report.id}/html").status_code, 404)
        self.authenticate("admin", "admin")
        response = self.url_open(f"/rlq_attack_report/{report.id}/html")
        self.assertEqual(response.status_code, 200)
        self.assertIn("sandbox allow-scripts", response.headers.get("Content-Security-Policy", ""))
        self.assertIn("<h1>Attack report</h1>", response.text)
