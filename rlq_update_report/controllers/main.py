# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Serves the HTML page of a report file to the viewer frame, isolated from Odoo."""
from odoo import http
from odoo.http import request

from ..models.rlq_update_report_viewer import report_folder
from ..reports import report_path

# sandbox without allow-same-origin nor allow-scripts: the page has no script and cannot reach Odoo. allow-popups: its links (NVD,
# GitHub) open in a new tab, outside the sandbox. Nothing is loaded from elsewhere.
CSP = ("sandbox allow-popups allow-popups-to-escape-sandbox; default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; "
       "form-action 'none'; frame-ancestors 'self'")


class RlqUpdateReportController(http.Controller):

    @http.route("/rlq_update_report/file/<string:name>", type="http", auth="user", methods=["GET"])
    def report_file(self, name, download=None, **_kw):
        if not request.env.user.has_group("base.group_system"):
            return request.not_found()
        path = report_path(report_folder(request.env), name)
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
        if download:                                   # the name is one of the report names of the folder (report_path)
            headers.append(("Content-Disposition", f'attachment; filename="{name}"'))
        return request.make_response(body, headers=headers)
