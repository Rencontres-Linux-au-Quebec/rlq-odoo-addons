# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Attack reports sent by attack-daily-report.py --html-odoo (rlq-admin-tools), and the viewer of Settings > RLQ > Attack report."""
from markupsafe import Markup

from odoo import api, fields, models
from odoo.exceptions import ValidationError

KEEP_PARAMETER = "rlq_attack_report.keep"
KEEP_DEFAULT = 60          # reports kept per server
KEEP_MAX = 1000
HTML_MAX = 20 * 1024 * 1024   # a larger report is refused (a report of 90 days with details is about 1 MB)


def keep_count(env):
    """Number of reports kept per server: system parameter rlq_attack_report.keep, 1 to 1000; an absent or invalid value gives 60."""
    try:
        value = int(env["ir.config_parameter"].sudo().get_param(KEEP_PARAMETER, KEEP_DEFAULT))
    except (TypeError, ValueError):
        return KEEP_DEFAULT
    return min(max(value, 1), KEEP_MAX)


class RlqAttackReport(models.Model):
    _name = "rlq.attack.report"
    _description = "Attack report (attack-daily-report.py)"
    _order = "generated_at desc, id desc"
    _rec_name = "display_label"

    generated_at = fields.Datetime(string="Generated on", required=True, index=True, default=fields.Datetime.now,
                                   help="Date and time at which attack-daily-report.py generated the HTML page.")
    host = fields.Char(string="Server", required=True, index=True, help="Name of the server that produced the report.")
    days = fields.Integer(string="Days", help="Number of days covered by the report.")
    period = fields.Char(string="Period", help="First and last day of the report.")
    program_version = fields.Char(string="Program version")
    abnormal = fields.Integer(string="Abnormal values", help="Number of values shown in color (red or yellow) in the report.")
    html = fields.Text(string="HTML page", required=True, prefetch=False)
    display_label = fields.Char(compute="_compute_display_label", store=True)

    @api.depends("generated_at", "host", "period")
    def _compute_display_label(self):
        for report in self:
            when = fields.Datetime.context_timestamp(report, report.generated_at).strftime("%Y-%m-%d %H:%M") if report.generated_at else "?"
            report.display_label = f"{when} - {report.host or '?'}" + (f" ({report.period})" if report.period else "")

    @api.constrains("html")
    def _check_html_size(self):
        for report in self:
            if len(report.html or "") > HTML_MAX:
                raise ValidationError(f"HTML page too large ({len(report.html)} characters, at most {HTML_MAX}).")

    @api.model_create_multi
    def create(self, vals_list):
        reports = super().create(vals_list)
        reports.sudo()._rlq_purge()
        return reports

    def _rlq_purge(self):
        """Keeps the keep_count() latest reports of each server of these records; the older ones are deleted."""
        keep = keep_count(self.env)
        for host in set(self.mapped("host")):
            self.search([("host", "=", host)], order="generated_at desc, id desc", offset=keep).unlink()


class RlqAttackReportViewer(models.TransientModel):
    _name = "rlq.attack.report.viewer"
    _description = "Attack report viewer"

    def _default_report(self):
        return self.env["rlq.attack.report"].search([], order="generated_at desc, id desc", limit=1)

    report_id = fields.Many2one("rlq.attack.report", string="Report", default=_default_report, ondelete="cascade")
    generated_at = fields.Datetime(related="report_id.generated_at")
    host = fields.Char(related="report_id.host")
    period = fields.Char(related="report_id.period")
    program_version = fields.Char(related="report_id.program_version")
    abnormal = fields.Integer(related="report_id.abnormal")
    count = fields.Integer(string="Reports kept", compute="_compute_frame")
    frame = fields.Html(compute="_compute_frame", sanitize=False)

    @api.depends("report_id")
    def _compute_frame(self):
        count = self.env["rlq.attack.report"].search_count([])
        for viewer in self:
            viewer.count = count
            if viewer.report_id:
                # The page is served by the controller with a Content-Security-Policy sandbox: its script cannot reach Odoo.
                url = f"/rlq_attack_report/{viewer.report_id.id}/html"
                viewer.frame = Markup('<iframe src="%s" title="Attack report" sandbox="allow-scripts" '
                                      'style="width:100%%;height:80vh;border:1px solid #ccc;border-radius:4px;background:#fff"></iframe>') % url
            else:
                viewer.frame = Markup("<p>No report yet: run <code>attack-daily-report.py --html-odoo</code> on a server "
                                      "(rlq-admin-tools).</p><p>Aucun rapport pour l'instant : lancer <code>attack-daily-report.py --html-odoo</code> "
                                      "sur un serveur (rlq-admin-tools).</p>")
