# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
import logging

from odoo import SUPERUSER_ID, _, api, models
from odoo.exceptions import AccessDenied
from odoo.http import request

_logger = logging.getLogger(__name__)


class ResUsers(models.Model):
    _inherit = "res.users"

    @classmethod
    def _login(cls, db, credential, user_agent_env):
        """Wraps the Odoo login: refuses a locked account, counts wrong passwords, clears the count on success.

        Each bookkeeping step runs in its own transaction, so a failure is recorded even though the login is refused.
        """
        login = ((credential or {}).get("login") or "").strip().lower()
        ip = request.httprequest.remote_addr if request else None
        if not login or not ip or credential.get("type") != "password":
            return super()._login(db, credential, user_agent_env=user_agent_env)

        with cls.pool.cursor() as cr:
            lock_env = api.Environment(cr, SUPERUSER_ID, {})["rlq.login.lock"]
            blocked = lock_env._rlq_blocked(login, ip)
        if blocked:
            _logger.warning("rlq_login_lock: login refused for locked account %s from %s", login, ip)
            raise AccessDenied(_("Too many login failures, please wait a bit before trying again."))

        try:
            auth_info = super()._login(db, credential, user_agent_env=user_agent_env)
        except AccessDenied:
            with cls.pool.cursor() as cr:
                api.Environment(cr, SUPERUSER_ID, {})["rlq.login.lock"]._rlq_failure(login, ip)
            raise

        with cls.pool.cursor() as cr:
            api.Environment(cr, SUPERUSER_ID, {})["rlq.login.lock"]._rlq_success(login, ip)
        return auth_info
