# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
import datetime
import logging

from odoo import _, fields, models

from .. import policy

_logger = logging.getLogger(__name__)

PURGE_UNLOCKED_AFTER = datetime.timedelta(days=1)


class RlqLoginLock(models.Model):
    _name = "rlq.login.lock"
    _description = "Login lock per account"
    _rec_name = "login"
    _order = "locked_until desc, login"

    login = fields.Char(required=True, index=True, readonly=True)
    failures = fields.Integer(readonly=True, default=0)
    first_failure = fields.Datetime(readonly=True)
    locked_until = fields.Datetime(readonly=True)
    alerted = fields.Boolean(readonly=True, default=False, help="An internal account was locked: the administrator must look at it.")

    _sql_constraints = [("login_unique", "unique(login)", "One lock record per login.")]

    def _rlq_trusted(self, ip):
        raw = self.env["ir.config_parameter"].sudo().get_param("rlq_login_lock.trusted_ips", "")
        return ip in {part.strip() for part in raw.split(",") if part.strip()}

    def _rlq_profile(self, login, ip):
        users = self.env["res.users"].sudo()
        user = users.search(users._get_login_domain(login), limit=1)
        is_internal = bool(user) and user.has_group("base.group_user")
        known = bool(self.env["rlq.login.known.ip"].sudo().search_count([("login", "=", login), ("ip", "=", ip)]))
        return policy.profile(is_internal, known)

    def _rlq_blocked(self, login, ip):
        """True when the account is locked and the address is not trusted (called before the password check)."""
        if self._rlq_trusted(ip):
            return False
        lock = self.search([("login", "=", login)], limit=1)
        return policy.is_locked(lock.locked_until, fields.Datetime.now())

    def _rlq_failure(self, login, ip):
        """Counts one wrong password for this account (called in its own transaction, so it survives the refusal)."""
        if self._rlq_trusted(ip):
            return
        now = fields.Datetime.now()
        rule = self._rlq_profile(login, ip)
        lock = self.search([("login", "=", login)], limit=1) or self.create({"login": login})
        failures, first_failure, locked_until = policy.after_failure(lock.failures, lock.first_failure, now, rule)
        vals = {"failures": failures, "first_failure": first_failure, "locked_until": locked_until or False}
        if locked_until:
            _logger.warning("rlq_login_lock: account %s locked until %s (rule %s, last address %s)",
                            login, locked_until, rule["name"], ip)
            if rule.get("alert"):
                _logger.error("rlq_login_lock ALERT: internal account %s locked until %s from an unknown address %s",
                              login, locked_until, ip)
                vals["alerted"] = True
        lock.write(vals)
        self._rlq_purge(now)

    def _rlq_success(self, login, ip):
        """Clears the counter of the account and remembers the address (called after a successful login)."""
        if self._rlq_trusted(ip):
            return
        lock = self.search([("login", "=", login)], limit=1)
        if lock and (lock.failures or lock.locked_until):
            lock.write({"failures": 0, "first_failure": False, "locked_until": False})
        known = self.env["rlq.login.known.ip"].sudo()
        record = known.search([("login", "=", login), ("ip", "=", ip)], limit=1)
        if record:
            record.write({"last_success": fields.Datetime.now()})
        else:
            known.create({"login": login, "ip": ip, "last_success": fields.Datetime.now()})
        self.env["rlq.login.known.ip"]._rlq_purge(fields.Datetime.now())

    def _rlq_purge(self, now):
        """Deletes the counters of unknown or wrong logins that have been idle for a day and are not locked."""
        self.search([("locked_until", "=", False), ("first_failure", "<", now - PURGE_UNLOCKED_AFTER)]).unlink()

    def action_unlock(self):
        """Administrator action: clears the lock and the counter of the selected accounts."""
        for lock in self:
            _logger.info("rlq_login_lock: account %s unlocked by %s", lock.login, self.env.user.login)
        self.write({"failures": 0, "first_failure": False, "locked_until": False, "alerted": False})
        return {"type": "ir.actions.client", "tag": "display_notification",
                "params": {"title": _("Unlocked"), "message": _("The selected accounts can log in again."),
                           "type": "success"}}
