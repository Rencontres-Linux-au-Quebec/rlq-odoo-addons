# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""RLQ > Log summary: the same viewer for the pages of collect-all-advise.sh --html-odoo (attacks, missing data, advice)."""
from odoo import _, models


class RlqLogSummaryViewer(models.TransientModel):
    _name = "rlq.log.summary.viewer"
    _inherit = "rlq.update.report.viewer"
    _description = "Log summary viewer"
    _report_kind = "logs"
    _report_command = "collect-all-advise.sh --html-odoo --html-odoo-lxc N"
    _report_doc = "28-collect-all-advise.md"

    def _frame_title(self):
        return _("Log summary")
