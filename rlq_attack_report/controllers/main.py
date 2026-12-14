# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Serves the HTML page of a report to the viewer frame, isolated from Odoo."""
from odoo import http
from odoo.http import request

# sandbox without allow-same-origin: the page gets an opaque origin, its script (column choice of the report) can run but cannot
# read the cookies of Odoo nor call it; nothing is loaded from elsewhere (the report is self-contained).
CSP = ("sandbox allow-scripts; default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; "
       "frame-ancestors 'self'")


class RlqAttackReportController(http.Controller):

    @http.route("/rlq_attack_report/<int:report_id>/html", type="http", auth="user", methods=["GET"])
    def report_html(self, report_id, **_kw):
        if not request.env.user.has_group("base.group_system"):
            return request.not_found()
        report = request.env["rlq.attack.report"].sudo().browse(report_id).exists()
        if not report:
            return request.not_found()
        return request.make_response(report.html or "", headers=[
            ("Content-Type", "text/html; charset=utf-8"),
            ("Content-Security-Policy", CSP),
            ("X-Content-Type-Options", "nosniff"),
            ("Referrer-Policy", "no-referrer"),
            ("Cache-Control", "no-store"),
        ])
