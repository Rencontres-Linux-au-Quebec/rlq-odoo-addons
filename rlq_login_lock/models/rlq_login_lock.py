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
TOUCH_AFTER = datetime.timedelta(days=1)


class RlqLoginLock(models.Model):
    _name = "rlq.login.lock"
    _description = "Login lock per account"
    _rec_name = "login"
    _order = "locked_until desc, login"

    login = fields.Char(required=True, index=True, readonly=True)
    address = fields.Char(required=True, readonly=True, default=policy.UNKNOWN_ADDRESS,
                          help="Known address of the account that this counter is for, or \"unknown\": all the other addresses together.")
    failures = fields.Integer(readonly=True, default=0)
    first_failure = fields.Datetime(readonly=True)
    locked_until = fields.Datetime(readonly=True)
    alerted = fields.Boolean(readonly=True, default=False, help="An internal account was locked: the administrator must look at it.")

    _sql_constraints = [("login_unique", "unique(login, address)", "One lock record per login and address.")]

    def _rlq_trusted(self, ip):
        raw = self.env["ir.config_parameter"].sudo().get_param("rlq_login_lock.trusted_ips", "")
        return ip in {part.strip() for part in raw.split(",") if part.strip()}

    def _rlq_known(self, login, ip):
        return bool(self.env["rlq.login.known.ip"].sudo().search_count(
            [("login", "=", login), ("ip", "=", ip), ("last_success", ">=", fields.Datetime.now() - self.env["rlq.login.known.ip"]._rlq_retention())],
            limit=1))

    def _rlq_lock_of(self, login, ip):
        """Counter of this attempt: (record or empty, scope, address known)."""
        known = self._rlq_known(login, ip)
        address = policy.scope(known, ip)
        return self.search([("login", "=", login), ("address", "=", address)], limit=1), address, known

    def _rlq_profile(self, login, known):
        users = self.env["res.users"].sudo()
        user = users.search(users._get_login_domain(login), limit=1)
        is_internal = bool(user) and user.has_group("base.group_user")
        return policy.profile(is_internal, known)

    def _rlq_blocked(self, login, ip):
        """True when the account is locked for this address and the address is not trusted (called before the password check)."""
        if self._rlq_trusted(ip):
            return False
        lock = self._rlq_lock_of(login, ip)[0]
        return policy.is_locked(lock.locked_until, fields.Datetime.now())

    def _rlq_failure(self, login, ip):
        """Counts one wrong password for this account (called in its own transaction, so it survives the refusal)."""
        if self._rlq_trusted(ip):
            return
        now = fields.Datetime.now()
        lock, address, known = self._rlq_lock_of(login, ip)
        rule = self._rlq_profile(login, known)
        lock = lock or self.create({"login": login, "address": address})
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
        """Clears the counter of this attempt and remembers the address (called after a successful login). Writes at most once a day
        for an address already known: the API calls it at each request."""
        if self._rlq_trusted(ip):
            return
        lock = self._rlq_lock_of(login, ip)[0]
        if lock and (lock.failures or lock.locked_until):
            lock.write({"failures": 0, "first_failure": False, "locked_until": False})
        known = self.env["rlq.login.known.ip"].sudo()
        record = known.search([("login", "=", login), ("ip", "=", ip)], limit=1)
        now = fields.Datetime.now()
        if record and record.last_success > now - TOUCH_AFTER:
            return
        if record:
            record.write({"last_success": now})
        else:
            known.create({"login": login, "ip": ip, "last_success": now})
        known._rlq_purge(now)

    def _rlq_purge(self, now):
        """Deletes the counters of unknown or wrong logins that have been idle for a day and are no longer locked (the alerts stay)."""
        self.search([("first_failure", "<", now - PURGE_UNLOCKED_AFTER), ("alerted", "=", False),
                     "|", ("locked_until", "=", False), ("locked_until", "<", now)]).unlink()

    def action_unlock(self):
        """Administrator action: clears the lock and the counter of the selected accounts."""
        for lock in self:
            _logger.info("rlq_login_lock: account %s unlocked by %s", lock.login, self.env.user.login)
        self.write({"failures": 0, "first_failure": False, "locked_until": False, "alerted": False})
        return {"type": "ir.actions.client", "tag": "display_notification",
                "params": {"title": _("Unlocked"), "message": _("The selected accounts can log in again."),
                           "type": "success"}}
