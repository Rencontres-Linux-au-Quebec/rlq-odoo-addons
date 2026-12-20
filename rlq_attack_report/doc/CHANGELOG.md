# Changelog

## rlq_attack_report

### 18.0.1.9.0 - Top menu RLQ: the first allowed page for the users who are not administrators of the system

- Reason for the request: the menu RLQ must be visible to the administrators of the surveys (module rlq_survey_menu).
- Changes: views/rlq_attack_report_views.xml: server action action_rlq_home, now the action of menu_rlq_root: an administrator of the system still gets the latest hourly attack report; any other user gets the first sub-menu of RLQ that he may open. tests/test_attack_report.py.
- Bugs fixed: none.
- Safeguards and edge cases: the sub-menu Sécurité and its pages stay for the administrators of the system only (menus, models and pages unchanged); a user without any sub-menu gets no action instead of an error.
- Checks performed: XML parsed, ruff. Not run in Odoo here: test_attack_report.py not run.
- Action required from the user: update the module (-u rlq_attack_report).

### 18.0.1.8.0 - Encrypted reports: password asked once

- Reason for the request: the attack reports (daily and hourly) must ask for a password, like the reports of RLQ > Update.
- Changes: static/src/js/frame_password.js (new, web.assets_backend): keeps the password in memory between two reports. reports.py: key "protected" of the <meta>. Viewer: field protected; abnormal values hidden for an encrypted report. i18n, README, tests.
- Bugs fixed: none.
- Safeguards and edge cases: the password is never stored nor sent to the server; only a sandboxed frame of /rlq_attack_report/ gets it; the password of RLQ > Update is kept apart; reports in clear still open as before.
- Checks performed: tests/test_reports.py outside Odoo: 7 tests OK. Page, frame and frame_password.js tried together in Chromium, with the headers of the controller. Not run in Odoo here: test_attack_report.py not run.
- Action required from the user: update the module (-u rlq_attack_report), then run attack-daily-report.py --html-odoo-password (0.26 or later) as root in the container of Odoo.

### 18.0.1.7.0 - Names NetworkAttacks: one file per day (hourly) and per month (daily); last page displayed by default

- Reason for the request: attack-daily-report.py 0.24 writes fewer files: NetworkAttacks-HOST-AAAAMM.html (daily, one per month, root folder) and NetworkAttacks-HOST-AAAAMMJJ.html (hourly, one per day, subfolder hourly). The viewer must read these names. The first page shown must be the last one displayed by the user, else the latest daily report.
- Changes: reports.py: NAME_RE and HOURLY_NAME_RE for the new names (the old names are no longer listed); describe(): the date and the server from the page (minute of generation, "AAAA-MM-JJ HH:MM"), else from the name. models/rlq_attack_report_viewer.py: _default_report() takes the last report displayed by the user (ir.config_parameter rlq_attack_report.last_report.UID, saved at create and write), else the latest daily report; last_report_key(). tests/test_reports.py rewritten (6 tests, outside Odoo); tests/test_attack_report.py: new names, test_last_displayed_report_is_the_default. README: names. Manifest 18.0.1.7.0.
- Bugs fixed: none.
- Safeguards and edge cases: a name that is not of the new form is refused (report_path, list). The saved parameter is per user (a user sees his own last page). A deleted last page falls back to the latest daily report.
- Checks performed: tests/test_reports.py outside Odoo: 6 tests OK. Python files compiled. Not run in Odoo here: test_attack_report.py not run.
- Action required from the user: update the module (-u rlq_attack_report) on DEV, then PROD. Run attack-daily-report.py 0.24 or later (--hourly-enable and --daily-enable as root) so the new names are written.

### 18.0.1.6.0 - Hourly menu: the hourly reports are selectable and shown by default

- Reason for the request: opening the hourly report (top menu RLQ) showed "No hourly report yet", the counter showed the 62 hourly files, and the list of files offered the daily reports.
- Changes: models/rlq_attack_report_viewer.py: the list offers the hourly and the daily files (label "Horaire" or "Quotidien"), the context only orders it; is_hourly_name(): the kind of the chosen file comes from its name (HOURLY_NAME_RE). The frame, the download and the file lookup follow the kind of the file. tests/test_attack_report.py: test_hourly_default_and_kind_from_the_name. Manifest 18.0.1.6.0.
- Bugs fixed: symptom: the hourly page says there is no hourly report, while the hourly folder has files; the list shows the daily files. Diagnosis: the list of files was computed without the context of the hourly action, so the default file (a daily one) was not in the list of the hourly kind; the frame then looked for it among the hourly files and found nothing. Fix: the list holds both kinds and the file determines its kind.
- Safeguards and edge cases: the names are still checked by report_path (the daily or the hourly pattern, the folder of the kind). An unknown name shows the message of the kind of the context.
- Checks performed: Python files compiled. Not run in Odoo here: test_attack_report.py not run.
- Action required from the user: update the module (-u rlq_attack_report) on DEV, then PROD.

### 18.0.1.5.0 - Save the HTML report and the documentation: buttons outside the frame

- Reason for the request: in the viewer, the report is shown in a sandboxed frame. The link to the documentation on GitHub failed there ("github.com refuses the connection"), and the download of the page did not work from the frame.
- Changes: models/rlq_attack_report_viewer.py: action_download_report (the report file, as an attachment) and action_open_documentation (the documentation, in a new tab), DOC_URL; _report_url() for the frame and the download. views/rlq_attack_report_views.xml: two buttons in the header of the form, outside the frame. controllers/main.py: ?download=1 adds Content-Disposition: attachment, the name is the name of the folder (already checked). i18n/fr.po: three new strings. tests/test_attack_report.py: test_buttons_outside_the_frame. Manifest 18.0.1.5.0.
- Bugs fixed: symptom: the documentation link shows "github.com refuses the connection" in the viewer. Diagnosis: the link of the page was in the frame, and GitHub refuses to be shown in a frame. Fix: the link is an action of the viewer, opened in a new tab. Symptom: the download did nothing. Diagnosis: the sandbox of the frame does not allow downloads. Fix: the download is a button of the viewer.
- Safeguards and edge cases: the download and the frame use the same file name check (report_path). Without a report, the button explains that one must be chosen. The hourly viewer downloads the hourly file.
- Checks performed: Python files compiled; XML parsed. Not run in Odoo here: test_attack_report.py not run.
- Action required from the user: update the module (-u rlq_attack_report) on DEV, then PROD. Regenerate the reports with attack-daily-report.py 0.23 or later to see the period with its number of days.

### 18.0.1.4.0 - Top menu RLQ opens the hourly report

- Reason for the request: the top menu RLQ had no action. Clicking it did nothing, and the hourly report was one level lower under Sécurité.
- Changes: views/rlq_attack_report_views.xml: a record on menu_rlq_root sets its action to action_rlq_attack_report_viewer_hourly. It is at the end of the file, because the action is declared after the menu. The sub-menus are unchanged. README: a line on the new behaviour.
- Bugs fixed: none.
- Safeguards and edge cases: with an empty or unreadable hourly folder, the page shows the same message as the hourly menu (no report, or the group to set). The Sécurité sub-menus still work.
- Checks performed: XML parsed. Not loaded in Odoo here.
- Action required from the user: update the module (-u rlq_attack_report). The hourly folder must be readable by Odoo (nginx-hardening.sh --update, see attack-daily-report).

### 18.0.1.3.0 - Top menu RLQ: Sécurité holds the attack reports

- Reason for the request: the attack reports were under Paramètres > RLQ. They must be in a top menu RLQ, at the same level as Paramètres, with a sub-menu Sécurité.
- Changes: views/rlq_attack_report_views.xml: new top menu menu_rlq_root "RLQ" (sequence 90, group system). The former menu_rlq_settings_root (id kept, so no duplicate in Paramètres) is now the sub-menu "Sécurité" (sequence 10) under RLQ; it leaves Paramètres. Its two children (Attack report, Attack report (hourly)) are unchanged. README updated to the new paths.
- Bugs fixed: none.
- Safeguards and edge cases: the id of the former menu is kept, so Odoo moves the record and leaves no empty "RLQ" under Paramètres. The top menu sequence is 90: Odoo lists the top menus by sequence, so RLQ appears before Paramètres if its sequence is lower than the one of Paramètres (to check on PROD).
- Checks performed: XML parsed. Not loaded in Odoo here.
- Action required from the user: update the module (-u rlq_attack_report). Then check the order of the top menus on PROD; the sub-menus of RLQ in Sondage and Événements are a separate change (rlq_survey_report, after this PR is merged).

### 18.0.1.2.0 - Settings > RLQ > Attack report (hourly): the hourly reports in the same viewer

- Reason for the request: the hourly reports of attack-daily-report.py (one file per hour, a table of 24 hours) are used to validate the figures; they must be visible in Odoo too, in the same menu as the daily report.
- Changes: reports.py: HOURLY_SUBDIR ("hourly"), HOURLY_NAME_RE (rapport-AAAAMMJJ_HH.html), describe/list_reports/report_path take hourly=False (default: daily, unchanged); folder_of(). models/rlq_attack_report_viewer.py: is_hourly(env) reads the context rlq_report_kind; the list, the page, the folder and the messages follow it. controllers/main.py: route /rlq_attack_report/hourly/<name> with the same checks and sandbox (_serve). views/rlq_attack_report_views.xml: action and menu "Attack report (hourly)" under Settings > RLQ (sequence 20). i18n/fr.po: the new menu name. tests/test_reports.py: 3 tests for hourly reports (6 tests OK, outside Odoo). README updated.
- Bugs fixed: none.
- Safeguards and edge cases: the hourly names are matched only by HOURLY_NAME_RE, in the subfolder "hourly" only (a daily report is not listed, a link to elsewhere is refused, as before). The host of an hourly report is read from the page; without it the host is empty. When the subfolder does not exist the viewer says how to enable the timer.
- Checks performed: tests/test_reports.py outside Odoo: 6 tests OK; ruff clean; Python files parsed; XML parsed. No Odoo instance here: the views and the controller were not loaded in Odoo.
- Action required: update the module on DEV, then PROD (-u rlq_attack_report). The reading of the hourly folder by Odoo needs the group of the folder: attack-daily-report.py --hourly-enable must set it (companion change in rlq-admin-tools, PR to follow); until then the menu says the folder is not readable.

### 18.0.1.1.0 - Reports read from /var/lib/attack-daily-report: no login, no API key, nothing in the database

- Reason for the request: the administrator asked why attack-daily-report.py needed ODOO_LOGIN, ODOO_API_KEY and ODOO_DB when the other rlq modules show their pages without them, and approved a folder shared with Odoo, /var/lib/attack-daily-report/ (20261214.162643).
- Changes: model rlq.attack.report, group "Attack report: publication", its rule, the menu "Kept reports" and their views removed; new reports.py (list_reports, describe, report_path: plain Python, also tested outside Odoo); the viewer rlq.attack.report.viewer picks a file name (Selection of the files of the folder, latest first) and shows the date and time of generation and the server (from the name), the period, the number of abnormal values and the version (from <meta name="rlq-attack-report"> of the page), the number of reports and the folder; route /rlq_attack_report/file/<name> instead of /rlq_attack_report/<id>/html; system parameter rlq_attack_report.folder (default /var/lib/attack-daily-report) instead of rlq_attack_report.keep (the retention is done by attack-daily-report.py). Manifest (description FR and EN, data), i18n/fr.po, README.md, tests/test_attack_report.py rewritten, new tests/test_reports.py.
- Bugs fixed: none.
- Safeguards and edge cases: only the names YYYY-MM-DD_HHMMSS_server.html of the folder are listed and served, never another file, a path with "..", or a link that leads elsewhere; a file over 20 MB is not served; a folder missing or unreadable by Odoo is explained in the page; a page without <meta> is still listed; the frame stays sandboxed.
- Checks performed: tests/test_reports.py run outside Odoo (3 tests OK); Python files compiled; XML parsed; ruff clean. No Odoo instance here: tests/test_attack_report.py was not run.
- Action required: install the module (or -u rlq_attack_report if 18.0.1.0.0 is installed: the model rlq.attack.report, its records and the group "Attack report: publication" are removed; a robot account added to that group for 18.0.1.0.0 no longer needs it, nor its API key) on DEV, then on PROD; run attack-daily-report.py 0.10 or later with --html-odoo as root in the container of Odoo. Nothing to create in Odoo.

### 18.0.1.0.0 - Settings > RLQ > Attack report: the HTML reports of attack-daily-report.py kept in Odoo, picked from a list

- Reason for the request: the administrator wants attack-daily-report.py --html-odoo to create a web page directly in Odoo, in a new menu Settings -> RLQ -> Rapport d'attaques, with the date and time of generation, the last reports kept and a selector to show the wanted one (20261214.155016).
- Changes: new module. models/rlq_attack_report.py: model rlq.attack.report (generated_at, host, days, period, program_version, abnormal, html, display_label), purge of the reports beyond keep_count() per server at each creation (system parameter rlq_attack_report.keep, default 60, 1 to 1000); transient model rlq.attack.report.viewer (report_id, latest by default, frame: iframe of the page). controllers/main.py: route /rlq_attack_report/<id>/html (administrators only) with Content-Security-Policy sandbox allow-scripts. security: group "Attack report: publication" (create, and read, write, delete its own reports only through an ir.rule), access of base.group_system (read, delete). views: viewer form, list, search and form of the kept reports, menus RLQ (under Settings), Attack report, Kept reports. i18n/fr.po. README.md. tests/test_attack_report.py.
- Bugs fixed: none.
- Safeguards and edge cases: the page of a report runs in a sandboxed frame without allow-same-origin (its script cannot read the cookies of Odoo nor call it); a page over 20 MB is refused; the purge keeps the reports of each server apart; a non-administrator gets 404 on the page; an invalid value of rlq_attack_report.keep gives 60.
- Checks performed: Python files compiled; XML parsed; ruff (rules of the repository) clean. No Odoo instance here: tests/test_attack_report.py was not run, and the rendering of the frame by the html widget of Odoo 18 must be checked on DEV.
- Action required: install the module on DEV, then on PROD; add the sending account to the group "Attack report: publication", create its API key and fill ODOO_URL, ODOO_DB, ODOO_LOGIN and ODOO_API_KEY in /etc/default/attack-daily-report.conf (attack-daily-report.py 0.9 or later).
