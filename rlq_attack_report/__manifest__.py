# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
{
    "name": "Rapport d'attaques / Attack report",
    "summary": "Paramètres > RLQ > Rapport d'attaques : les rapports HTML d'attack-daily-report.py (rlq-admin-tools), choisis dans une liste. "
               "Settings > RLQ > Attack report: the HTML reports of attack-daily-report.py (rlq-admin-tools), picked from a list.",
    "description": """
Rapport d'attaques
==================
* attack-daily-report.py --html-odoo (dépôt rlq-admin-tools), lancé en root dans le conteneur d'Odoo, écrit ses rapports HTML dans /var/lib/attack-daily-report (root, groupe du compte d'Odoo : lecture seule pour Odoo). Ni identifiant ni clé d'API.
* Menu Paramètres > RLQ > Rapport d'attaques (administrateurs) : la date et l'heure de génération, le serveur, la période, le nombre de valeurs anormales, et une liste pour choisir le rapport à afficher (le plus récent par défaut).
* attack-daily-report.py garde les 60 derniers rapports de chaque serveur (ODOO_HTML_KEEP). Autre dossier : paramètre système rlq_attack_report.folder.
* Le rapport s'affiche dans un cadre isolé (Content-Security-Policy sandbox) : son JavaScript n'a aucun accès à la session Odoo.
* Rapports chiffrés (attack-daily-report.py --html-odoo-password, 0.26) : le mot de passe est demandé une fois, puis gardé en mémoire jusqu'au rechargement de l'onglet ; il n'est jamais envoyé au serveur.

Attack report
=============
* attack-daily-report.py --html-odoo (repository rlq-admin-tools), run as root in the container of Odoo, writes its HTML reports in /var/lib/attack-daily-report (root, group of the account of Odoo: read-only for Odoo). No login, no API key.
* Menu Settings > RLQ > Attack report (administrators): the date and time of generation, the server, the period, the number of abnormal values, and a list to pick the report to show (the latest by default).
* attack-daily-report.py keeps the last 60 reports of each server (ODOO_HTML_KEEP). Other folder: system parameter rlq_attack_report.folder.
* The report is shown in an isolated frame (Content-Security-Policy sandbox): its JavaScript has no access to the Odoo session.
* Encrypted reports (attack-daily-report.py --html-odoo-password, 0.26): the password is asked once, then kept in memory until the tab is reloaded; it is never sent to the server.
""",
    "author": "Services-Conseils Linux Inc. / Rencontres Linux au Quebec",
    "website": "https://rencontres-linux.quebec",
    "license": "AGPL-3",
    "category": "Administration",
    "version": "18.0.1.9.0",
    "depends": ["base", "web", "html_editor"],
    "data": [
        "security/ir.model.access.csv",
        "views/rlq_attack_report_views.xml",
    ],
    "assets": {
        "web.assets_backend": ["rlq_attack_report/static/src/js/frame_password.js"],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
