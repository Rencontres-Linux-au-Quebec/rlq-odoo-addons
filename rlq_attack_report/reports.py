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
# 18.0.1.7.0: NetworkAttacks-HOST-AAAAMM.html (daily page, one file per month) and, in the subfolder hourly,
# NetworkAttacks-HOST-AAAAMMJJ.html (one file per day, rewritten every hour). Written by attack-daily-report.py 0.24 or later.
NAME_RE = re.compile(r"^NetworkAttacks-([A-Za-z0-9][A-Za-z0-9.-]{0,62})-(\d{4})(\d{2})\.html$")
# 18.0.1.2.0: the hourly reports (attack-daily-report.py --hourly-enable) are written by the timer in the subfolder "hourly".
HOURLY_SUBDIR = "hourly"
HOURLY_NAME_RE = re.compile(r"^NetworkAttacks-([A-Za-z0-9][A-Za-z0-9.-]{0,62})-(\d{4})(\d{2})(\d{2})\.html$")
META_RE = re.compile(r'<meta name="rlq-attack-report" content="([^"]*)"')
HEAD_BYTES = 4096          # the <meta> is in the first kilobytes of the page
MAX_BYTES = 20 * 1024 * 1024


def describe(folder, name, hourly=False):
    """{name, generated, host, size, period, abnormal, days, version} of a report file, or None when the name is not a report name.
    Hourly reports (hourly=True): the date and hour come from the name, the server from the page itself."""
    if hourly:
        m = HOURLY_NAME_RE.match(name or "")
        if not m:
            return None
        info = {"name": name, "generated": f"{m.group(2)}-{m.group(3)}-{m.group(4)} 00:00", "host": m.group(1),
                "size": 0, "period": "", "abnormal": 0, "days": 0, "version": "", "protected": False}
    else:
        m = NAME_RE.match(name or "")
        if not m:
            return None
        info = {"name": name, "generated": f"{m.group(2)}-{m.group(3)}", "host": m.group(1),
                "size": 0, "period": "", "abnormal": 0, "days": 0, "version": "", "protected": False}
    path = os.path.join(folder, name)
    try:
        info["size"] = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(HEAD_BYTES).decode("utf-8", errors="replace")
        meta = META_RE.search(head)
        if meta:
            data = json.loads(html.unescape(meta.group(1)))
            info.update({key: data[key] for key in ("period", "abnormal", "days", "version", "host") if key in data})
            info["protected"] = data.get("protected") is True      # 18.0.1.8.0: encrypted page (attack-daily-report.py 0.26)
            if data.get("generated"):                       # 0.24: the minute of generation, from the page (more precise than the name)
                info["generated"] = str(data["generated"])[:16].replace("T", " ")
    except (OSError, ValueError):
        pass
    return info


def folder_of(folder, hourly=False):
    """The folder that holds the reports of one kind: the folder itself (daily), or its subfolder "hourly"."""
    return os.path.join(folder, HOURLY_SUBDIR) if hourly else folder


def list_reports(folder, hourly=False):
    """(reports, problem): the reports of the folder, latest first (date of generation, then server); problem is a text when the folder
    cannot be read (missing, or Odoo not in its group)."""
    base = folder_of(folder, hourly)
    try:
        names = os.listdir(base)
    except FileNotFoundError:
        return [], "missing"
    except OSError:
        return [], "unreadable"
    reports = [r for r in (describe(base, n, hourly) for n in names) if r]
    reports.sort(key=lambda r: (r["generated"], r["host"]), reverse=True)
    return reports, ""


def report_path(folder, name, hourly=False):
    """Absolute path of a report of the folder, or None: the name must be a report name of the kind asked, and the file a regular file of
    that very folder (no other folder, no link to elsewhere, at most MAX_BYTES)."""
    if not (HOURLY_NAME_RE if hourly else NAME_RE).match(name or ""):
        return None
    base = os.path.realpath(folder_of(folder, hourly))
    path = os.path.realpath(os.path.join(base, name))
    if os.path.dirname(path) != base or not os.path.isfile(path) or os.path.getsize(path) > MAX_BYTES:
        return None
    return path
