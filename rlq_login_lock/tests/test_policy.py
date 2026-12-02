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
        self.assertEqual(policy.profile(True, False)["threshold"], 6)
        self.assertEqual(policy.profile(True, True)["threshold"], 6)
        self.assertEqual(policy.profile(False, True)["threshold"], 12)
        self.assertEqual(policy.profile(False, False)["threshold"], 8)
        self.assertEqual(policy.profile(True, False)["lock"], datetime.timedelta(minutes=30))
        self.assertEqual(policy.profile(False, False)["lock"], datetime.timedelta(minutes=15))

    def test_unknown_portal_address_locks_at_eighth_failure(self):
        rule = policy.PORTAL_UNKNOWN_IP
        failures, first, locked = 0, None, None
        for i in range(7):
            failures, first, locked = policy.after_failure(failures, first, NOW + datetime.timedelta(seconds=i), rule)
            self.assertIsNone(locked)
        failures, first, locked = policy.after_failure(failures, first, NOW + datetime.timedelta(seconds=7), rule)
        self.assertEqual(locked, NOW + datetime.timedelta(seconds=7) + datetime.timedelta(minutes=15))
        self.assertEqual(failures, 0)

    def test_internal_account_locks_at_sixth_failure_for_thirty_minutes(self):
        rule = policy.INTERNAL
        failures, first, locked = 0, None, None
        for i in range(6):
            failures, first, locked = policy.after_failure(failures, first, NOW + datetime.timedelta(seconds=i), rule)
        self.assertEqual(locked, NOW + datetime.timedelta(seconds=5) + datetime.timedelta(minutes=30))

    def test_window_restarts_after_fifteen_minutes(self):
        rule = policy.PORTAL_UNKNOWN_IP
        failures, first, _ = policy.after_failure(0, NOW, NOW, rule)
        failures, first, _ = policy.after_failure(failures, first, NOW + datetime.timedelta(minutes=16), rule)
        self.assertEqual(failures, 1)
        self.assertEqual(first, NOW + datetime.timedelta(minutes=16))

    def test_lock_expires(self):
        self.assertTrue(policy.is_locked(NOW + datetime.timedelta(minutes=1), NOW))
        self.assertFalse(policy.is_locked(NOW - datetime.timedelta(seconds=1), NOW))
        self.assertFalse(policy.is_locked(False, NOW))
