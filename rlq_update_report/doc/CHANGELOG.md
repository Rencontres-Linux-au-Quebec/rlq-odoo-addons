# Changelog

## rlq_update_report

### 18.0.1.2.0 - Menu RLQ > Log summary, pages of collect-all-advise.sh

- Reason for the request: show in the menu RLQ > Sommaire des logs the HTML summary of the logs collected on the Proxmox host, with the same password as pve-security-audit.py --html-odoo-password.
- Changes: reports.py: KINDS (folder parameter, default folder and file names of each kind), kind_of(), list_reports(folder, kind). models/rlq_log_summary_viewer.py (new): the viewer of the updates, for the kind "logs". controllers/main.py: the folder follows the name of the file. views/rlq_log_summary_views.xml (form, action, menu right of Update), access rule, i18n/fr.po, README, tests.
- Bugs fixed: none.
- Safeguards and edge cases: administrators only; a file of one kind is never listed nor served from the folder of the other; both menus use /rlq_update_report/file/, so the password typed once opens the reports of both, in memory only.
- Checks performed: tests/test_reports.py outside Odoo: 6 tests OK; XML, CSV and fr.po parsed. Not run in Odoo here: test_update_report.py not run.
- Action required from the user: update the module (DEV, then PROD), then run collect-all-advise.sh 1.45 or later with --html-odoo-lxc N on the Proxmox host.

### 18.0.1.1.0 - Encrypted reports: password asked once

- Reason for the request: the reports list the vulnerabilities of the servers; a password must be asked the first time, as for the survey reports with sensitive data.
- Changes: static/src/js/frame_password.js (new, web.assets_backend): keeps the password in memory between two reports. controllers/main.py: page_policy(), scripts allowed for an encrypted page only. reports.py: key "protected" of the <meta>. Viewer: field protected; verdict, score and numbers of machines hidden for an encrypted report. i18n, README, tests.
- Bugs fixed: none.
- Safeguards and edge cases: the password is never stored nor sent to the server; only a sandboxed frame of /rlq_update_report/file/ gets it; a report written with a former password asks for it; without HTTPS, the page says that it cannot be decrypted; reports in clear (ODOO_HTML_PROTECT=no) still open, without script.
- Checks performed: tests/test_reports.py outside Odoo: 5 tests OK. Page, frame and frame_password.js tried together in Chromium, with the headers of the controller. Not run in Odoo here: test_update_report.py not run.
- Action required from the user: use pve-security-audit.py 1.64 or later; open Odoo over HTTPS.

### 18.0.1.0.0 - First version: menu RLQ > Update, reports of pve-security-audit.py

- Reason for the request: show in Odoo, in the menu RLQ > Mise à jour, the HTML result of pve-security-audit.py saved in /var/lib/pve-security-audit-report of the container of Odoo.
- Changes: new module. reports.py (list, information of the <meta>, safe path), models/rlq_update_report_viewer.py (transient viewer: report, verdict, machines, score, frame), controllers/main.py (/rlq_update_report/file/NAME), views (form, action, menu under rlq_attack_report.menu_rlq_root), i18n/fr.po, README.
- Bugs fixed: none.
- Safeguards and edge cases: administrators only (menu, model and page); only report names of the folder, no link to elsewhere, 20 MB at most; page in a sandbox without script; missing or unreadable folder explained; damaged <meta> ignored.
- Checks performed: tests/test_reports.py outside Odoo: 4 tests OK. ruff, XML and fr.po parsed. Not run in Odoo here: test_update_report.py not run.
- Action required from the user: install the module on DEV, then PROD (odoo-update-module.sh, or Apps), and run pve-security-audit.py 1.63 or later with --html-odoo --html-odoo-lxc N on the Proxmox host.
