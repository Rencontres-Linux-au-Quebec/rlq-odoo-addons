# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""The report files written on the Proxmox host by pve-security-audit.py --html-odoo (kind "update", /var/lib/pve-security-audit-report) and
by collect-all-advise.sh --html-odoo (kind "logs", /var/lib/collect-all-advise-report), both of rlq-admin-tools: list, information and safe path. Plain Python (no Odoo): tested outside Odoo too."""
import html
import json
import os
import re

# kind -> (system parameter of the folder, default folder, start of the file names)
KINDS = {
    "update": ("rlq_update_report.folder", "/var/lib/pve-security-audit-report", "pve-security-audit"),
    "logs": ("rlq_update_report.logs_folder", "/var/lib/collect-all-advise-report", "collect-all-advise"),
}
NAME_RE = re.compile(r"^(?:pve-security-audit|collect-all-advise)-([A-Za-z0-9][A-Za-z0-9-]{0,62})-(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})\.html$")
META_RE = re.compile(r'<meta name="rlq-update-report" content="([^"]*)"')
META_TYPES = {"host": str, "machines": int, "protected": bool, "score": int, "to_update": int, "unreachable": int, "verdict": str, "version": str}
HEAD_BYTES = 4096          # the <meta> is in the first kilobytes of the page
MAX_BYTES = 20 * 1024 * 1024


def kind_of(name):
    """Kind of a report file, from the start of its name; None when it is no report name."""
    if not NAME_RE.match(name or ""):
        return None
    return next(kind for kind, (_, _, prefix) in KINDS.items() if name.startswith(prefix + "-"))


def describe(folder, name):
    """Information of a report file (date, server, verdict, machines, score, version), or None when the name is not a report name."""
    m = NAME_RE.match(name or "")
    if not m:
        return None
    info = {"name": name, "generated": "%s-%s-%s %s:%s" % m.groups()[1:6], "stamp": "".join(m.groups()[1:]), "host": m.group(1),
            "verdict": "", "machines": 0, "protected": False, "to_update": 0, "unreachable": 0, "score": None, "version": ""}
    try:
        with open(os.path.join(folder, name), "rb") as f:
            meta = META_RE.search(f.read(HEAD_BYTES).decode("utf-8", errors="replace"))
        data = json.loads(html.unescape(meta.group(1))) if meta else {}
    except (OSError, ValueError):
        data = {}
    if isinstance(data, dict):
        info.update({key: data[key] for key, kind in META_TYPES.items() if isinstance(data.get(key), kind)})
    if info["verdict"] not in ("ok", "update"):
        info["verdict"] = ""
    return info


def list_reports(folder, kind="update"):
    """(reports, problem): the reports of this kind in the folder, latest first; problem is "missing" or "unreadable" when it cannot be read."""
    try:
        names = os.listdir(folder)
    except FileNotFoundError:
        return [], "missing"
    except OSError:
        return [], "unreadable"
    reports = [r for r in (describe(folder, n) for n in names if kind_of(n) == kind) if r]
    reports.sort(key=lambda r: (r["stamp"], r["host"]), reverse=True)
    return reports, ""


def report_path(folder, name):
    """Absolute path of a report of the folder, or None: a report name, and a regular file of that very folder (no other folder, no link
    to elsewhere, at most MAX_BYTES)."""
    if not NAME_RE.match(name or ""):
        return None
    base = os.path.realpath(folder)
    path = os.path.realpath(os.path.join(base, name))
    if os.path.dirname(path) != base or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
        return None
    return path
