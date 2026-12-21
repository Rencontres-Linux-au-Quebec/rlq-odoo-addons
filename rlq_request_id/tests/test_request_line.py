# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc.  (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Québec contributors
#
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or (at your option) any later version. (http://www.gnu.org/licenses/agpl)
"""Tests of request_line() (no database, no Odoo needed: odoo is replaced by a fake module when absent).

Run alone, without Odoo:
    python3 rlq_request_id/tests/test_request_line.py -v
"""
import importlib.util
import os
import sys
import types
import unittest

try:
    from odoo.tests.common import BaseCase as _Base
except ImportError:
    _Base = unittest.TestCase

_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models", "ir_http.py")


def _load():
    fake = types.ModuleType("odoo")
    fake.models = types.SimpleNamespace(AbstractModel=object)
    fake.http = types.SimpleNamespace(request=None)
    saved = {k: sys.modules.get(k) for k in ("odoo", "odoo.http")}
    sys.modules["odoo"], sys.modules["odoo.http"] = fake, fake.http
    try:
        spec = importlib.util.spec_from_file_location("rlq_request_id_under_test", _PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        for k, v in saved.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v


IR_HTTP = _load()
RID = "0f1e2d3c4b5a69788796a5b4c3d2e1f0"


class TestRequestLine(_Base):
    def test_line(self):
        self.assertEqual(IR_HTTP.request_line(RID, 7, "ana@example.org", "203.0.113.9", "POST", "/web/login"),
                         "rid=%s uid=7 login=ana@example.org ip=203.0.113.9 POST /web/login" % RID)

    def test_anonymous_and_missing_identifier(self):
        self.assertEqual(IR_HTTP.request_line("", None, None, "203.0.113.9", "GET", "/"), "rid=- uid=- login=- ip=203.0.113.9 GET /")

    def test_forged_identifier_and_values_kept_on_one_line(self):
        line = IR_HTTP.request_line("x\nrid=" + RID, 1, "a b\nERROR fake", "203.0.113.9", "GET", "/p\r\nINFO x" + "a" * 300)
        self.assertNotIn("\n", line)
        self.assertNotIn("\r", line)
        self.assertTrue(line.startswith("rid=- uid=1 login=a?b?ERROR?fake "))
        self.assertLessEqual(len(line.split(" ")[-1]), IR_HTTP.PATH_MAX)


if __name__ == "__main__":
    unittest.main()
