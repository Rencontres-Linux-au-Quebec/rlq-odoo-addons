# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Pure decision rules of rlq_login_lock: no Odoo import, so they can be unit tested without a database."""
import datetime

WINDOW = datetime.timedelta(minutes=15)

# 18.0.1.3.0: how long an address stays "known" for an account after its last successful login (system parameter
# rlq_login_lock.known_ip_retention_days). Personal data (an IP linked to an account): kept only as long as useful.
KNOWN_IP_RETENTION_DAYS = 183     # six months, like the default of --log-retention-months of nginx-hardening.sh
KNOWN_IP_RETENTION_MAX_DAYS = 3650


def known_ip_retention(raw):
    """Retention of the known addresses, in days, from the raw value of the system parameter: 183 when absent or invalid."""
    try:
        days = int(str(raw).strip())
    except (TypeError, ValueError):
        return KNOWN_IP_RETENTION_DAYS
    if days < 1 or days > KNOWN_IP_RETENTION_MAX_DAYS:
        return KNOWN_IP_RETENTION_DAYS
    return days

MAX_LOGIN = 254                   # longest login kept in the counters (longest e-mail address)
UNKNOWN_ADDRESS = "unknown"       # scope shared by all the addresses never seen for an account

# 18.0.1.5.0: from an unknown address, the rule is THE SAME for every login (internal, portal, or no such account): a different
# threshold or duration would tell which logins are internal accounts. Only the alert, invisible from outside, differs.
# "alert": the administrator is alerted when the lock is set (log at ERROR level and flag on the lock record).
INTERNAL_UNKNOWN_IP = {"name": "internal-unknown-ip", "threshold": 5, "lock": datetime.timedelta(minutes=15), "alert": True}
INTERNAL_KNOWN_IP = {"name": "internal-known-ip", "threshold": 8, "lock": datetime.timedelta(minutes=15)}
PORTAL_KNOWN_IP = {"name": "portal-known-ip", "threshold": 8, "lock": datetime.timedelta(minutes=15)}
PORTAL_UNKNOWN_IP = {"name": "portal-unknown-ip", "threshold": 5, "lock": datetime.timedelta(minutes=15)}


def login_key(login):
    """Login as the counters keep it: no outer spaces, lower case, at most MAX_LOGIN characters."""
    return str(login or "").strip().lower()[:MAX_LOGIN]


def scope(known_ip, ip):
    """Counter used for an attempt: one per known address, one shared by all the unknown addresses. Failures sent from elsewhere
    therefore never lock the owner of the account at their usual address."""
    return ip if known_ip else UNKNOWN_ADDRESS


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

    The counter restarts when the first failure of the window is older than WINDOW, or not known (None, or False: an empty Odoo field).
    At the threshold the counter is reset and locked_until is returned; otherwise locked_until is None.
    """
    if not first_failure or now - first_failure > WINDOW:
        failures, first_failure = 0, now
    failures += 1
    if failures >= rule["threshold"]:
        return 0, now, now + rule["lock"]
    return failures, first_failure, None
