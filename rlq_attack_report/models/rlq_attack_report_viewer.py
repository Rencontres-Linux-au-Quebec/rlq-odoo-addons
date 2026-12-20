# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Settings > RLQ > Attack report: pick a report file of the folder, the page is shown below (latest by default)."""
from markupsafe import Markup

from odoo import _, api, fields, models
from odoo.exceptions import UserError

from ..reports import FOLDER_DEFAULT, FOLDER_PARAMETER, HOURLY_NAME_RE, folder_of, list_reports


def report_folder(env):
    return env["ir.config_parameter"].sudo().get_param(FOLDER_PARAMETER, FOLDER_DEFAULT) or FOLDER_DEFAULT


# 18.0.1.5.0: documentation of the reports, opened from the viewer (outside the frame: GitHub refuses to be shown in a frame).
DOC_URL = "https://github.com/Rencontres-Linux-au-Quebec/rlq-admin-tools/blob/main/doc/fr/33-attack-daily-report.md"


def is_hourly_name(name):
    """18.0.1.6.0: the kind of a report comes from its name (hourly: NetworkAttacks-HOST-AAAAMMJJ.html), not from the context of the call."""
    return bool(HOURLY_NAME_RE.match(name or ""))


def last_report_key(env):
    """18.0.1.7.0: the parameter that keeps the last report displayed by the user (one per user)."""
    return f"rlq_attack_report.last_report.{env.uid}"


def is_hourly(env):
    """18.0.1.2.0: the menu "Attack report (hourly)" opens the viewer with the context rlq_report_kind = hourly."""
    return env.context.get("rlq_report_kind") == "hourly"


class RlqAttackReportViewer(models.TransientModel):
    _name = "rlq.attack.report.viewer"
    _description = "Attack report viewer"

    def _report_selection(self):
        # 18.0.1.6.0: both kinds are offered, whatever the context: the selection is computed without the context of the action
        # (hourly menu), so a context-only list could not hold the file chosen by default. The context only orders the list.
        folder = report_folder(self.env)
        kinds = (True, False) if is_hourly(self.env) else (False, True)
        options = []
        for hourly in kinds:
            reports, _problem = list_reports(folder, hourly)
            label = "Horaire" if hourly else "Quotidien"
            options += [(r["name"], f"{label} : {r['generated']} - {r['host']}" + (f" ({r['period']})" if r["period"] else ""))
                        for r in reports]
        return options

    def _default_report(self):
        """18.0.1.7.0: the last page displayed by this user; the first time, the latest daily report."""
        folder = report_folder(self.env)
        names = {r["name"] for kind in (False, True) for r in list_reports(folder, kind)[0]}
        last = self.env["ir.config_parameter"].sudo().get_param(last_report_key(self.env))
        if last in names:
            return last
        dailies, _problem = list_reports(folder, False)
        return dailies[0]["name"] if dailies else False

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        for record in records:
            record._remember_last_report()
        return records

    def write(self, vals):
        result = super().write(vals)
        if "report_name" in vals:
            for record in self:
                record._remember_last_report()
        return result

    def _remember_last_report(self):
        if self.report_name:
            self.env["ir.config_parameter"].sudo().set_param(last_report_key(self.env), self.report_name)

    report_name = fields.Selection(selection="_report_selection", string="Report", default=_default_report)
    generated = fields.Char(string="Generated on", compute="_compute_report")
    host = fields.Char(string="Server", compute="_compute_report")
    period = fields.Char(string="Period", compute="_compute_report")
    abnormal = fields.Integer(string="Abnormal values", compute="_compute_report")
    protected = fields.Boolean(string="Password protected", compute="_compute_report")      # 18.0.1.8.0
    program_version = fields.Char(string="Program version", compute="_compute_report")
    count = fields.Integer(string="Reports kept", compute="_compute_report")
    folder = fields.Char(string="Folder", compute="_compute_report")
    frame = fields.Html(compute="_compute_report", sanitize=False)

    def _report_url(self, download=False):
        url = f"/rlq_attack_report/{'hourly' if is_hourly_name(self.report_name) else 'file'}/{self.report_name}"
        return url + ("?download=1" if download else "")

    def action_download_report(self):
        """18.0.1.5.0: saves the report file (HTML) on the computer of the user. Outside the sandboxed frame: the frame cannot download."""
        self.ensure_one()
        if not self.report_name:
            raise UserError(_("Choose a report first."))
        return {"type": "ir.actions.act_url", "url": self._report_url(download=True), "target": "self"}

    def action_open_documentation(self):
        """18.0.1.5.0: the documentation on GitHub, in a new tab (outside the frame)."""
        return {"type": "ir.actions.act_url", "url": DOC_URL, "target": "new"}

    @api.depends("report_name")
    def _compute_report(self):
        folder = report_folder(self.env)
        hourly = is_hourly(self.env)
        reports, problem = list_reports(folder, hourly)
        by_name = {}
        for kind in (False, True):                       # 18.0.1.6.0: the chosen file is found whatever its kind
            for r in list_reports(folder, kind)[0]:
                by_name[r["name"]] = r
        for viewer in self:
            info = by_name.get(viewer.report_name) or {}
            viewer.generated = info.get("generated", "")
            viewer.host = info.get("host", "")
            viewer.period = info.get("period", "")
            viewer.abnormal = info.get("abnormal", 0)
            viewer.protected = info.get("protected", False)
            viewer.program_version = info.get("version", "")
            viewer.count = len(reports)
            viewer.folder = folder_of(folder, hourly)
            if info:
                # Served by the controller with a Content-Security-Policy sandbox: the script of the page cannot reach Odoo.
                url = viewer._report_url()
                viewer.frame = Markup('<iframe src="%s" title="Attack report" sandbox="allow-scripts" '
                                      'style="width:100%%;height:80vh;border:1px solid #ccc;border-radius:4px;background:#fff"></iframe>') % url
            elif problem == "unreadable":
                viewer.frame = Markup("<p>Odoo cannot read <code>%s</code>: the account that runs Odoo must be in the group of the folder "
                                      "(attack-daily-report.py sets it, or ODOO_HTML_GROUP).</p><p>Odoo ne peut pas lire <code>%s</code> : "
                                      "le compte qui fait tourner Odoo doit être dans le groupe du dossier (attack-daily-report.py le règle, "
                                      "ou ODOO_HTML_GROUP).</p>") % (folder, folder)
            elif hourly:
                viewer.frame = Markup("<p>No hourly report yet in <code>%s</code>: run <code>attack-daily-report.py --hourly-enable</code> "
                                      "as root in this container (rlq-admin-tools).</p><p>Aucun rapport horaire pour l'instant dans "
                                      "<code>%s</code> : lancer <code>attack-daily-report.py --hourly-enable</code> en root dans ce "
                                      "conteneur (rlq-admin-tools).</p>") % (viewer.folder, viewer.folder)
            else:
                viewer.frame = Markup("<p>No report yet in <code>%s</code>: run <code>attack-daily-report.py --html-odoo</code> as root "
                                      "in this container (rlq-admin-tools).</p><p>Aucun rapport pour l'instant dans <code>%s</code> : lancer "
                                      "<code>attack-daily-report.py --html-odoo</code> en root dans ce conteneur (rlq-admin-tools).</p>") % (folder, folder)
