# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""RLQ > Update: pick a report file of the folder, the page is shown below (latest by default)."""
from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from ..reports import FOLDER_DEFAULT, FOLDER_PARAMETER, list_reports

DOC_URL = "https://github.com/Rencontres-Linux-au-Quebec/rlq-admin-tools/blob/main/doc/%s/24-pve-security-audit.md"
COMMAND = "pve-security-audit.py --html-odoo --html-odoo-lxc N"


def report_folder(env):
    return env["ir.config_parameter"].sudo().get_param(FOLDER_PARAMETER, FOLDER_DEFAULT) or FOLDER_DEFAULT


class RlqUpdateReportViewer(models.TransientModel):
    _name = "rlq.update.report.viewer"
    _description = "Update report viewer"

    def _report_selection(self):
        return [(r["name"], f"{r['generated']} - {r['host']}") for r in list_reports(report_folder(self.env))[0]]

    def _default_report(self):
        reports = list_reports(report_folder(self.env))[0]
        return reports[0]["name"] if reports else False

    report_name = fields.Selection(selection="_report_selection", string="Report", default=_default_report)
    generated = fields.Char(string="Generated on", compute="_compute_report")
    host = fields.Char(string="Proxmox host", compute="_compute_report")
    protected = fields.Boolean(string="Password protected", compute="_compute_report")
    verdict = fields.Selection([("ok", "Systems up to date"), ("update", "Update recommended")], compute="_compute_report")
    machines = fields.Integer(string="Machines", compute="_compute_report")
    to_update = fields.Integer(string="Machines to update", compute="_compute_report")
    unreachable = fields.Integer(string="Unreachable machines", compute="_compute_report")
    score = fields.Char(string="Security score", compute="_compute_report")
    program_version = fields.Char(string="Program version", compute="_compute_report")
    count = fields.Integer(string="Reports kept", compute="_compute_report")
    folder = fields.Char(string="Folder", compute="_compute_report")
    frame = fields.Html(compute="_compute_report", sanitize=False)

    @api.depends("report_name")
    def _compute_report(self):
        folder = report_folder(self.env)
        reports, problem = list_reports(folder)
        by_name = {r["name"]: r for r in reports}
        for viewer in self:
            info = by_name.get(viewer.report_name) or {}
            viewer.generated = info.get("generated", "")
            viewer.host = info.get("host", "")
            viewer.protected = info.get("protected", False)
            viewer.verdict = info.get("verdict") or False
            viewer.machines = info.get("machines", 0)
            viewer.to_update = info.get("to_update", 0)
            viewer.unreachable = info.get("unreachable", 0)
            viewer.score = f"{info['score']} %" if info.get("score") is not None else ""
            viewer.program_version = info.get("version", "")
            viewer.count = len(reports)
            viewer.folder = folder
            if info:
                viewer.frame = Markup('<iframe src="%s" title="%s" sandbox="allow-popups allow-popups-to-escape-sandbox%s" '
                                      'style="width:100%%;height:80vh;border:1px solid #ccc;border-radius:4px"></iframe>') % (
                                          viewer._report_url(), _("Update report"), " allow-scripts" if viewer.protected else "")
            elif problem == "unreadable":
                viewer.frame = Markup("<p>%s</p>") % _(
                    "Odoo cannot read %(folder)s: run %(command)s again as root on the Proxmox host, it gives the folder to the group of Odoo "
                    "(or set ODOO_HTML_GROUP).", folder=folder, command=COMMAND)
            else:
                viewer.frame = Markup("<p>%s</p>") % _(
                    "No report yet in %(folder)s: run %(command)s as root on the Proxmox host (N: number of the LXC container of this Odoo).",
                    folder=folder, command=COMMAND)

    def _report_url(self):
        return f"/rlq_update_report/file/{self.report_name}"

    def action_download_report(self):
        self.ensure_one()
        if not self.report_name:
            raise UserError(_("Choose a report first."))
        return {"type": "ir.actions.act_url", "url": self._report_url() + "?download=1", "target": "self"}

    def action_open_documentation(self):
        """The documentation on GitHub, in a new tab, in the language of the user (French or English)."""
        return {"type": "ir.actions.act_url", "url": DOC_URL % ("fr" if (self.env.lang or "").startswith("fr") else "en"), "target": "new"}
