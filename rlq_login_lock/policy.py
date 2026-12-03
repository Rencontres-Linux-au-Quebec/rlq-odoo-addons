# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Pure decision rules of rlq_login_lock: no Odoo import, so they can be unit tested without a database."""
import datetime

WINDOW = datetime.timedelta(minutes=15)

# "alert": the administrator is alerted when the lock is set (log at ERROR level and flag on the lock record).
INTERNAL_UNKNOWN_IP = {"name": "internal-unknown-ip", "threshold": 5, "lock": datetime.timedelta(minutes=30), "alert": True}
INTERNAL_KNOWN_IP = {"name": "internal-known-ip", "threshold": 8, "lock": datetime.timedelta(minutes=15)}
PORTAL_KNOWN_IP = {"name": "portal-known-ip", "threshold": 8, "lock": datetime.timedelta(minutes=15)}
PORTAL_UNKNOWN_IP = {"name": "portal-unknown-ip", "threshold": 6, "lock": datetime.timedelta(minutes=15)}


def profile(is_internal, known_ip):
    """Rule applied to an account: internal or portal/public, with an address already known for the account or not."""
    if is_internal:
        return INTERNAL_KNOWN_IP if known_ip else INTERNAL_UNKNOWN_IP
    return PORTAL_KNOWN_IP if known_ip else PORTAL_UNKNOWN_IP


def is_locked(locked_until, now):
    """True while the lock set on the account has not expired."""
    return bool(locked_until and locked_until > now)


def after_failure(failures, first_failure, now, rule):
    """Counts one wrong password. Returns (failures, first_failure, locked_until).

    The counter restarts when the first failure of the window is older than WINDOW.
    At the threshold the counter is reset and locked_until is returned; otherwise locked_until is None.
    """
    if first_failure is None or now - first_failure > WINDOW:
        failures, first_failure = 0, now
    failures += 1
    if failures >= rule["threshold"]:
        return 0, now, now + rule["lock"]
    return failures, first_failure, None
