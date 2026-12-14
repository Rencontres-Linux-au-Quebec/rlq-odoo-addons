# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
{
    "name": "Rapport d'attaques / Attack report",
    "summary": "Paramètres > RLQ > Rapport d'attaques : les rapports HTML d'attack-daily-report.py (rlq-admin-tools), conservés et choisis dans une liste. "
               "Settings > RLQ > Attack report: the HTML reports of attack-daily-report.py (rlq-admin-tools), kept and picked from a list.",
    "description": """
Rapport d'attaques
==================
* attack-daily-report.py --html-odoo (dépôt rlq-admin-tools) envoie son rapport HTML par l'API externe d'Odoo, avec la clé d'API d'un compte du groupe « Rapport d'attaques : publication ».
* Menu Paramètres > RLQ > Rapport d'attaques (administrateurs) : la date et l'heure de génération, le serveur, la période, et une liste pour choisir le rapport à afficher (le plus récent par défaut).
* Les derniers rapports de chaque serveur sont conservés (60 par défaut, paramètre système rlq_attack_report.keep) ; Paramètres > RLQ > Rapports conservés permet d'en supprimer.
* Le rapport s'affiche dans un cadre isolé (Content-Security-Policy sandbox) : son JavaScript n'a aucun accès à la session Odoo.

Attack report
=============
* attack-daily-report.py --html-odoo (repository rlq-admin-tools) sends its HTML report through the external API of Odoo, with the API key of an account of the group "Attack report: publication".
* Menu Settings > RLQ > Attack report (administrators): the date and time of generation, the server, the period, and a list to pick the report to show (the latest by default).
* The last reports of each server are kept (60 by default, system parameter rlq_attack_report.keep); Settings > RLQ > Kept reports lets you delete some.
* The report is shown in an isolated frame (Content-Security-Policy sandbox): its JavaScript has no access to the Odoo session.
""",
    "author": "Services-Conseils Linux Inc. / Rencontres Linux au Quebec",
    "website": "https://rencontres-linux.quebec",
    "license": "AGPL-3",
    "category": "Administration",
    "version": "18.0.1.0.0",
    "depends": ["base", "web", "html_editor"],
    "data": [
        "security/rlq_attack_report_security.xml",
        "security/ir.model.access.csv",
        "views/rlq_attack_report_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
