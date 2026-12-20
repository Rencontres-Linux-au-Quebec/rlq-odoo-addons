# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
{
    "name": "Menu RLQ pour les sondages / RLQ menu for surveys",
    "summary": "Le menu RLQ visible par les administrateurs des sondages, avec RLQ > Sondages. "
               "The menu RLQ visible to the administrators of the surveys, with RLQ > Surveys.",
    "description": """
Menu RLQ pour les sondages
==========================
* Le menu du haut RLQ (module rlq_attack_report) est aussi visible par le groupe Sondages : Administrateur.
* RLQ > Sondages reprend les rapports RLQ de l'application Sondages (rlq_survey_report), avec les mêmes droits : chaque entrée garde son groupe.
* RLQ > Sécurité, Mise à jour et Sommaire des logs restent réservés aux administrateurs du système.
* S'installe de lui-même quand rlq_attack_report et rlq_survey_report sont installés.

RLQ menu for surveys
====================
* The top menu RLQ (module rlq_attack_report) is also visible to the group Surveys: Administrator.
* RLQ > Surveys repeats the RLQ reports of the Surveys application (rlq_survey_report), with the same rights: each entry keeps its group.
* RLQ > Security, Update and Log summary stay for the administrators of the system only.
* Installed on its own when rlq_attack_report and rlq_survey_report are installed.
""",
    "author": "Services-Conseils Linux Inc. / Rencontres Linux au Quebec",
    "website": "https://rencontres-linux.quebec",
    "license": "AGPL-3",
    "category": "Marketing/Surveys",
    "version": "18.0.1.0.0",
    "depends": ["rlq_attack_report", "rlq_survey_report"],
    "data": [
        "views/rlq_survey_menu_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": True,
}
