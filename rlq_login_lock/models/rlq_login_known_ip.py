# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
import datetime

from odoo import fields, models

KNOWN_IP_RETENTION = datetime.timedelta(days=365)


class RlqLoginKnownIp(models.Model):
    """Addresses from which an account has logged in successfully (kept 12 months)."""
    _name = "rlq.login.known.ip"
    _description = "Address known for a login"
    _order = "last_success desc"

    login = fields.Char(required=True, index=True, readonly=True)
    ip = fields.Char(required=True, readonly=True)
    last_success = fields.Datetime(required=True, readonly=True)

    _sql_constraints = [("login_ip_unique", "unique(login, ip)", "One record per login and address.")]

    def _rlq_purge(self, now):
        self.sudo().search([("last_success", "<", now - KNOWN_IP_RETENTION)]).unlink()
