# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
{
    "name": "Mises à jour des serveurs / Server updates",
    "summary": "RLQ > Mise à jour : les rapports HTML de pve-security-audit.py (rlq-admin-tools), choisis dans une liste. "
               "RLQ > Update: the HTML reports of pve-security-audit.py (rlq-admin-tools), picked from a list.",
    "description": """
Mises à jour des serveurs
=========================
* pve-security-audit.py --html-odoo --html-odoo-lxc N (dépôt rlq-admin-tools), lancé en root sur l'hôte Proxmox, écrit ses rapports HTML dans /var/lib/pve-security-audit-report du conteneur N (root, groupe du compte d'Odoo : lecture seule pour Odoo). Ni identifiant ni clé d'API.
* Menu RLQ > Mise à jour (administrateurs) : verdict, date de l'audit, machines à mettre à jour, pointage, et une liste pour choisir le rapport à afficher (le plus récent par défaut).
* Autre dossier : paramètre système rlq_update_report.folder.
* Le rapport est chiffré sur l'hôte Proxmox : son mot de passe est demandé une fois, puis gardé en mémoire jusqu'au rechargement de l'onglet. Odoo n'a ni le rapport en clair ni le mot de passe.
* Il s'affiche dans un cadre isolé (Content-Security-Policy sandbox).
* Menu RLQ > Sommaire des logs (administrateurs) : les pages de collect-all-advise.sh --html-odoo (attaques, données manquantes, conseils), dossier /var/lib/collect-all-advise-report (paramètre rlq_update_report.logs_folder), avec le même mot de passe, demandé une seule fois pour les deux menus.

Server updates
==============
* pve-security-audit.py --html-odoo --html-odoo-lxc N (repository rlq-admin-tools), run as root on the Proxmox host, writes its HTML reports in /var/lib/pve-security-audit-report of the container N (root, group of the account of Odoo: read-only for Odoo). No login, no API key.
* Menu RLQ > Update (administrators): verdict, date of the audit, machines to update, score, and a list to pick the report to show (the latest by default).
* Other folder: system parameter rlq_update_report.folder.
* The report is encrypted on the Proxmox host: its password is asked once, then kept in memory until the tab is reloaded. Odoo has neither the report in clear nor the password.
* It is shown in an isolated frame (Content-Security-Policy sandbox).
* Menu RLQ > Log summary (administrators): the pages of collect-all-advise.sh --html-odoo (attacks, missing data, advice), folder /var/lib/collect-all-advise-report (parameter rlq_update_report.logs_folder), with the same password, asked once for both menus.
""",
    "author": "Services-Conseils Linux Inc. / Rencontres Linux au Quebec",
    "website": "https://rencontres-linux.quebec",
    "license": "AGPL-3",
    "category": "Administration",
    "version": "18.0.1.2.0",
    "depends": ["rlq_attack_report"],
    "data": [
        "security/ir.model.access.csv",
        "views/rlq_update_report_views.xml",
        "views/rlq_log_summary_views.xml",
    ],
    "assets": {
        "web.assets_backend": ["rlq_update_report/static/src/js/frame_password.js"],
    },
    "installable": True,
    "application": False,
    "auto_install": False,
}
