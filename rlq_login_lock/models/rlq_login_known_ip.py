# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
import datetime

from odoo import fields, models

from .. import policy


class RlqLoginKnownIp(models.Model):
    """Addresses from which an account has logged in successfully (kept rlq_login_lock.known_ip_retention_days days, 183 by default)."""
    _name = "rlq.login.known.ip"
    _description = "Address known for a login"
    _order = "last_success desc"

    login = fields.Char(required=True, index=True, readonly=True)
    ip = fields.Char(required=True, readonly=True)
    last_success = fields.Datetime(required=True, readonly=True)

    _sql_constraints = [("login_ip_unique", "unique(login, ip)", "One record per login and address.")]

    def _rlq_retention(self):
        raw = self.env["ir.config_parameter"].sudo().get_param("rlq_login_lock.known_ip_retention_days", "")
        return datetime.timedelta(days=policy.known_ip_retention(raw))

    def _rlq_purge(self, now):
        self.sudo().search([("last_success", "<", now - self._rlq_retention())]).unlink()
