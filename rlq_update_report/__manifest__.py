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
* Le rapport s'affiche dans un cadre isolé (Content-Security-Policy sandbox), sans script.

Server updates
==============
* pve-security-audit.py --html-odoo --html-odoo-lxc N (repository rlq-admin-tools), run as root on the Proxmox host, writes its HTML reports in /var/lib/pve-security-audit-report of the container N (root, group of the account of Odoo: read-only for Odoo). No login, no API key.
* Menu RLQ > Update (administrators): verdict, date of the audit, machines to update, score, and a list to pick the report to show (the latest by default).
* Other folder: system parameter rlq_update_report.folder.
* The report is shown in an isolated frame (Content-Security-Policy sandbox), without script.
""",
    "author": "Services-Conseils Linux Inc. / Rencontres Linux au Quebec",
    "website": "https://rencontres-linux.quebec",
    "license": "AGPL-3",
    "category": "Administration",
    "version": "18.0.1.0.0",
    "depends": ["rlq_attack_report"],
    "data": [
        "security/ir.model.access.csv",
        "views/rlq_update_report_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
