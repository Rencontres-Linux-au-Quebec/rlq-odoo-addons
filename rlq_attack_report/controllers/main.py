# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Serves the HTML page of a report file to the viewer frame, isolated from Odoo."""
from odoo import http
from odoo.http import request

from ..models.rlq_attack_report_viewer import report_folder
from ..reports import report_path

# sandbox without allow-same-origin: the page gets an opaque origin, its script (column choice of the report) can run but cannot
# read the cookies of Odoo nor call it; nothing is loaded from elsewhere (the report is self-contained).
CSP = ("sandbox allow-scripts; default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; "
       "frame-ancestors 'self'")


class RlqAttackReportController(http.Controller):

    @http.route("/rlq_attack_report/file/<string:name>", type="http", auth="user", methods=["GET"])
    def report_file(self, name, download=None, **_kw):
        return self._serve(name, hourly=False, download=bool(download))

    @http.route("/rlq_attack_report/hourly/<string:name>", type="http", auth="user", methods=["GET"])
    def report_hourly_file(self, name, download=None, **_kw):
        # 18.0.1.2.0: the hourly reports of the subfolder "hourly", same rules and same sandbox.
        return self._serve(name, hourly=True, download=bool(download))

    def _serve(self, name, hourly, download=False):
        if not request.env.user.has_group("base.group_system"):
            return request.not_found()
        path = report_path(report_folder(request.env), name, hourly)
        if not path:
            return request.not_found()
        try:
            with open(path, "rb") as f:
                body = f.read()
        except OSError:
            return request.not_found()
        headers = [
            ("Content-Type", "text/html; charset=utf-8"),
            ("Content-Security-Policy", CSP),
            ("X-Content-Type-Options", "nosniff"),
            ("Referrer-Policy", "no-referrer"),
            ("Cache-Control", "no-store"),
        ]
        if download:
            # 18.0.1.5.0: the button of the viewer saves the file; the name is one of the names of the folder (report_path).
            headers.append(("Content-Disposition", f'attachment; filename="{name}"'))
        return request.make_response(body, headers=headers)
