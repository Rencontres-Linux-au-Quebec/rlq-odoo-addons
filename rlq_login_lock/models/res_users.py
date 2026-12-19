# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
import logging

import psycopg2

from odoo import SUPERUSER_ID, _, api, models
from odoo.exceptions import AccessDenied
from odoo.http import request

from .. import policy

_logger = logging.getLogger(__name__)


class ResUsers(models.Model):
    _inherit = "res.users"

    @classmethod
    def _login(cls, db, credential, user_agent_env):
        """Wraps the Odoo login: refuses a locked account, counts wrong passwords, clears the count on success.

        Each bookkeeping step runs in its own transaction, so a failure is recorded even though the login is refused.
        """
        login = policy.login_key((credential or {}).get("login"))
        ip = request.httprequest.remote_addr if request else None
        if not login or not ip or credential.get("type") != "password":
            return super()._login(db, credential, user_agent_env=user_agent_env)

        return cls._rlq_guarded(login, ip, lambda: super(ResUsers, cls)._login(db, credential, user_agent_env=user_agent_env))

    @classmethod
    def check(cls, db, uid, passwd):
        """18.0.1.5.0: same lock for the API (/xmlrpc/2/object, /jsonrpc), which checks the password here at each call, not in _login."""
        ip = request.httprequest.remote_addr if request else None
        login = None
        if ip and passwd:
            with cls.pool.cursor() as cr:
                login = policy.login_key(api.Environment(cr, SUPERUSER_ID, {})["res.users"].browse(uid).exists().login)
        if not login:
            return super().check(db, uid, passwd)
        return cls._rlq_guarded(login, ip, lambda: super(ResUsers, cls).check(db, uid, passwd))

    @classmethod
    def _rlq_guarded(cls, login, ip, authenticate):
        """Runs authenticate() unless the account is locked for this address, and counts the result."""
        with cls.pool.cursor() as cr:
            lock_env = api.Environment(cr, SUPERUSER_ID, {})["rlq.login.lock"]
            blocked = lock_env._rlq_blocked(login, ip)
        if blocked:
            _logger.warning("rlq_login_lock: login refused for locked account %s from %s", login, ip)
            raise AccessDenied(_("Too many login failures, please wait a bit before trying again."))

        try:
            result = authenticate()
        except AccessDenied:
            cls._rlq_record("_rlq_failure", login, ip)
            raise

        cls._rlq_record("_rlq_success", login, ip)
        return result

    @classmethod
    def _rlq_record(cls, method, login, ip):
        """Writes the result in its own transaction. Simultaneous attempts on one account write the same line: tried again, so that each
        one is counted; a result that cannot be written never changes the answer given to the person."""
        for _attempt in range(5):
            try:
                with cls.pool.cursor() as cr:
                    getattr(api.Environment(cr, SUPERUSER_ID, {})["rlq.login.lock"], method)(login, ip)
                return
            except psycopg2.Error as error:
                last = error
            except Exception:             # 18.0.1.6.0: an error of this module must never replace "wrong password" by an error 500
                _logger.exception("rlq_login_lock: %s failed for %s from %s", method, login, ip)
                return
        _logger.error("rlq_login_lock: %s not written for %s from %s: %s", method, login, ip, last)
