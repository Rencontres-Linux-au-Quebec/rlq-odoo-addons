# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""Counters in the database (Odoo test runner). Addresses: RFC 5737."""
from odoo.tests.common import TransactionCase

HOME, ELSEWHERE, OTHER = "192.0.2.1", "198.51.100.7", "203.0.113.9"


class TestLock(TransactionCase):
    def setUp(self):
        super().setUp()
        self.lock = self.env["rlq.login.lock"].sudo()
        self.login = "lock-test@example.org"
        self.lock._rlq_success(self.login, HOME)

    def test_failures_from_elsewhere_never_lock_the_usual_address(self):
        for address in (ELSEWHERE, OTHER, ELSEWHERE, OTHER, ELSEWHERE):
            self.lock._rlq_failure(self.login, address)
        self.assertTrue(self.lock._rlq_blocked(self.login, ELSEWHERE))
        self.assertTrue(self.lock._rlq_blocked(self.login, OTHER))
        self.assertFalse(self.lock._rlq_blocked(self.login, HOME))

    def test_usual_address_locked_at_eighth_failure_alone(self):
        for _i in range(7):
            self.lock._rlq_failure(self.login, HOME)
        self.assertFalse(self.lock._rlq_blocked(self.login, HOME))
        self.lock._rlq_failure(self.login, HOME)
        self.assertTrue(self.lock._rlq_blocked(self.login, HOME))
        self.assertFalse(self.lock._rlq_blocked(self.login, OTHER))
