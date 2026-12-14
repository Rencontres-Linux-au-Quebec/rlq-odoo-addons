# Changelog

## rlq_attack_report

### 18.0.1.0.0 - Settings > RLQ > Attack report: the HTML reports of attack-daily-report.py kept in Odoo, picked from a list

- Reason for the request: the administrator wants attack-daily-report.py --html-odoo to create a web page directly in Odoo, in a new menu Settings -> RLQ -> Rapport d'attaques, with the date and time of generation, the last reports kept and a selector to show the wanted one (20261214.155016).
- Changes: new module. models/rlq_attack_report.py: model rlq.attack.report (generated_at, host, days, period, program_version, abnormal, html, display_label), purge of the reports beyond keep_count() per server at each creation (system parameter rlq_attack_report.keep, default 60, 1 to 1000); transient model rlq.attack.report.viewer (report_id, latest by default, frame: iframe of the page). controllers/main.py: route /rlq_attack_report/<id>/html (administrators only) with Content-Security-Policy sandbox allow-scripts. security: group "Attack report: publication" (create, and read, write, delete its own reports only through an ir.rule), access of base.group_system (read, delete). views: viewer form, list, search and form of the kept reports, menus RLQ (under Settings), Attack report, Kept reports. i18n/fr.po. README.md. tests/test_attack_report.py.
- Bugs fixed: none.
- Safeguards and edge cases: the page of a report runs in a sandboxed frame without allow-same-origin (its script cannot read the cookies of Odoo nor call it); a page over 20 MB is refused; the purge keeps the reports of each server apart; a non-administrator gets 404 on the page; an invalid value of rlq_attack_report.keep gives 60.
- Checks performed: Python files compiled; XML parsed; ruff (rules of the repository) clean. No Odoo instance here: tests/test_attack_report.py was not run, and the rendering of the frame by the html widget of Odoo 18 must be checked on DEV.
- Action required: install the module on DEV, then on PROD; add the sending account to the group "Attack report: publication", create its API key and fill ODOO_URL, ODOO_DB, ODOO_LOGIN and ODOO_API_KEY in /etc/default/attack-daily-report.conf (attack-daily-report.py 0.9 or later).
