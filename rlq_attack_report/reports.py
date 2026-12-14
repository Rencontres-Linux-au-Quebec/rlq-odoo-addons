# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""The report files written by attack-daily-report.py --html-odoo (rlq-admin-tools) in /var/lib/attack-daily-report: list, information
and safe path. Plain Python (no Odoo): tested outside Odoo too."""
import html
import json
import os
import re

FOLDER_PARAMETER = "rlq_attack_report.folder"
FOLDER_DEFAULT = "/var/lib/attack-daily-report"
NAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})_(\d{2})(\d{2})(\d{2})_([A-Za-z0-9][A-Za-z0-9.-]{0,62})\.html$")
META_RE = re.compile(r'<meta name="rlq-attack-report" content="([^"]*)"')
HEAD_BYTES = 4096          # the <meta> is in the first kilobytes of the page
MAX_BYTES = 20 * 1024 * 1024


def describe(folder, name):
    """{name, generated, host, size, period, abnormal, days, version} of a report file, or None when the name is not a report name."""
    m = NAME_RE.match(name or "")
    if not m:
        return None
    path = os.path.join(folder, name)
    info = {"name": name, "generated": f"{m.group(1)} {m.group(2)}:{m.group(3)}:{m.group(4)}", "host": m.group(5),
            "size": 0, "period": "", "abnormal": 0, "days": 0, "version": ""}
    try:
        info["size"] = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(HEAD_BYTES).decode("utf-8", errors="replace")
        meta = META_RE.search(head)
        if meta:
            data = json.loads(html.unescape(meta.group(1)))
            info.update({key: data[key] for key in ("period", "abnormal", "days", "version") if key in data})
    except (OSError, ValueError):
        pass
    return info


def list_reports(folder):
    """(reports, problem): the reports of the folder, latest first (date of generation, then server); problem is a text when the folder
    cannot be read (missing, or Odoo not in its group)."""
    try:
        names = os.listdir(folder)
    except FileNotFoundError:
        return [], "missing"
    except OSError:
        return [], "unreadable"
    reports = [r for r in (describe(folder, n) for n in names) if r]
    reports.sort(key=lambda r: (r["generated"], r["host"]), reverse=True)
    return reports, ""


def report_path(folder, name):
    """Absolute path of a report of the folder, or None: the name must be a report name, and the file a regular file of that very
    folder (no other folder, no link to elsewhere, at most MAX_BYTES)."""
    if not NAME_RE.match(name or ""):
        return None
    base = os.path.realpath(folder)
    path = os.path.realpath(os.path.join(base, name))
    if os.path.dirname(path) != base or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
        return None
    return path
