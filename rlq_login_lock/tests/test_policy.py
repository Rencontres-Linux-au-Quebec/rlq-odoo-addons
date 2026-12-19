# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
import datetime
import unittest

from odoo.addons.rlq_login_lock import policy

NOW = datetime.datetime(2026, 12, 2, 14, 30, 0)


class TestPolicy(unittest.TestCase):
    def test_profiles(self):
        self.assertEqual(policy.profile(True, False)["threshold"], 5)      # interne, adresse inconnue
        self.assertEqual(policy.profile(True, True)["threshold"], 8)       # interne, adresse connue
        self.assertEqual(policy.profile(False, True)["threshold"], 8)      # portail, adresse connue
        self.assertEqual(policy.profile(False, False)["threshold"], 5)     # portail, adresse inconnue
        self.assertEqual(policy.profile(True, False)["lock"], datetime.timedelta(minutes=15))
        self.assertEqual(policy.profile(True, True)["lock"], datetime.timedelta(minutes=15))
        self.assertEqual(policy.profile(False, False)["lock"], datetime.timedelta(minutes=15))
        self.assertTrue(policy.profile(True, False)["alert"])
        self.assertFalse(policy.profile(True, True).get("alert", False))

    def test_unknown_portal_address_locks_at_fifth_failure(self):
        rule = policy.PORTAL_UNKNOWN_IP
        failures, first, locked = 0, None, None
        for i in range(4):
            failures, first, locked = policy.after_failure(failures, first, NOW + datetime.timedelta(seconds=i), rule)
            self.assertIsNone(locked)
        failures, first, locked = policy.after_failure(failures, first, NOW + datetime.timedelta(seconds=4), rule)
        self.assertEqual(locked, NOW + datetime.timedelta(seconds=4) + datetime.timedelta(minutes=15))
        self.assertEqual(failures, 0)

    def test_internal_account_locks_at_fifth_failure_for_fifteen_minutes(self):
        rule = policy.INTERNAL_UNKNOWN_IP
        failures, first, locked = 0, None, None
        for i in range(5):
            failures, first, locked = policy.after_failure(failures, first, NOW + datetime.timedelta(seconds=i), rule)
        self.assertEqual(locked, NOW + datetime.timedelta(seconds=4) + datetime.timedelta(minutes=15))

    def test_window_restarts_after_fifteen_minutes(self):
        rule = policy.PORTAL_UNKNOWN_IP
        failures, first, _ = policy.after_failure(0, NOW, NOW, rule)
        failures, first, _ = policy.after_failure(failures, first, NOW + datetime.timedelta(minutes=16), rule)
        self.assertEqual(failures, 1)
        self.assertEqual(first, NOW + datetime.timedelta(minutes=16))

    def test_empty_date_of_odoo_is_false(self):
        """18.0.1.6.0: an empty Datetime field of Odoo is False, not None: first failure of a new record, or after a success or an unlock."""
        for empty in (False, None):
            self.assertEqual(policy.after_failure(0, empty, NOW, policy.PORTAL_UNKNOWN_IP), (1, NOW, None))

    def test_unknown_address_same_rule_for_every_login(self):
        internal, other = policy.profile(True, False), policy.profile(False, False)
        self.assertEqual((internal["threshold"], internal["lock"]), (other["threshold"], other["lock"]))

    def test_scope_and_login_key(self):
        self.assertEqual(policy.scope(True, "192.0.2.1"), "192.0.2.1")
        self.assertEqual(policy.scope(False, "192.0.2.1"), policy.scope(False, "198.51.100.7"))
        self.assertEqual(policy.login_key(" Ana@Example.org "), "ana@example.org")
        self.assertEqual(policy.login_key(None), "")
        self.assertEqual(len(policy.login_key("a" * 5000)), policy.MAX_LOGIN)

    def test_lock_expires(self):
        self.assertTrue(policy.is_locked(NOW + datetime.timedelta(minutes=1), NOW))
        self.assertFalse(policy.is_locked(NOW - datetime.timedelta(seconds=1), NOW))
        self.assertFalse(policy.is_locked(False, NOW))


class TestKnownIpRetention(unittest.TestCase):
    def test_default_and_valid_values(self):
        self.assertEqual(policy.known_ip_retention(""), 183)
        self.assertEqual(policy.known_ip_retention(None), 183)
        self.assertEqual(policy.known_ip_retention("30"), 30)
        self.assertEqual(policy.known_ip_retention(" 120 "), 120)

    def test_invalid_values_fall_back_to_default(self):
        self.assertEqual(policy.known_ip_retention("abc"), 183)
        self.assertEqual(policy.known_ip_retention("0"), 183)
        self.assertEqual(policy.known_ip_retention("-5"), 183)
        self.assertEqual(policy.known_ip_retention("99999"), 183)
