# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc.  (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Québec contributors
#
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or (at your option) any later version. (http://www.gnu.org/licenses/agpl)
"""One line in the Odoo log per request: the identifier given by nginx (X-Request-ID), the account and the address of the client."""
import logging
import re

from odoo import models
from odoo.http import request

_logger = logging.getLogger("odoo.addons.rlq_request_id")

# nginx $request_id: 32 hexadecimal digits. Anything else (a header sent by a client that reached Odoo without nginx) is written "-".
RID_RE = re.compile(r"^[0-9a-f]{32}$")
UNSAFE_RE = re.compile(r"[^\x21-\x7e]")         # no space, no control character, no line feed: one request = one line
PATH_MAX = 200


def clean(value, limit=PATH_MAX):
    """A value written in the log: printable, without spaces, cut at limit."""
    text = UNSAFE_RE.sub("?", str(value or "-"))
    return text if len(text) <= limit else text[:limit - 3] + "..."


def request_line(rid, uid, login, ip, method, path):
    """The text of the line, built without Odoo (tested alone)."""
    rid = rid if rid and RID_RE.match(rid) else "-"
    return "rid=%s uid=%s login=%s ip=%s %s %s" % (rid, uid or "-", clean(login, 100), clean(ip, 45), clean(method, 10), clean(path))


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    @classmethod
    def _pre_dispatch(cls, rule, args):
        super()._pre_dispatch(rule, args)
        try:
            http = request.httprequest
            session = request.session
            _logger.info(request_line(http.headers.get("X-Request-ID", ""), session.uid, session.login, http.remote_addr, http.method, http.path))
        except Exception:                                 # never stop a request because of its log line
            _logger.debug("rlq_request_id: line not written", exc_info=True)
