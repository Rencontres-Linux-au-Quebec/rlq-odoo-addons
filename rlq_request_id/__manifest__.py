# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc.  (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Québec contributors
#
# This program is free software: you can redistribute it and/or modify it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or (at your option) any later version. (http://www.gnu.org/licenses/agpl)
{
    "name": "Identifiant de requête nginx dans le journal / nginx request id in the log",
    "summary": "Écrit dans le journal d'Odoo une ligne par requête avec l'identifiant de nginx (X-Request-ID), le compte et l'adresse. "
               "Writes in the Odoo log one line per request with the nginx identifier (X-Request-ID), the account and the address.",
    "description": """
Identifiant de requête nginx dans le journal
=============================================

nginx (configuration 1.41 de rlq-admin-tools) écrit rid=IDENTIFIANT à la fin de chaque ligne de son journal et envoie le même
identifiant à Odoo dans l'en-tête X-Request-ID. Ce module écrit, au début de chaque requête traitée par Odoo, une ligne :

    rlq_request_id: rid=IDENTIFIANT uid=7 login=nom@exemple.org ip=203.0.113.9 POST /web/login

Les lignes suivantes du même processus (même PID) appartiennent à cette requête jusqu'à la prochaine ligne rid=. Une ligne de
nginx mène ainsi à l'action exacte dans Odoo, et au compte qui l'a faite. Les fichiers statiques ne sont pas écrits.

nginx request id in the log
============================

nginx (configuration 1.41 of rlq-admin-tools) writes rid=IDENTIFIER at the end of each line of its log and sends the same
identifier to Odoo in the header X-Request-ID. At the start of each request handled by Odoo, this module writes one line:

    rlq_request_id: rid=IDENTIFIER uid=7 login=name@example.org ip=203.0.113.9 POST /web/login

The next lines of the same process (same PID) belong to that request until the next rid= line. A line of nginx thus leads to
the exact action in Odoo, and to the account that did it. Static files are not written.
""",
    "version": "18.0.1.0.0",
    "category": "Hidden/Tools",
    "author": "Services-Conseils Linux Inc., Rencontres Linux au Québec",
    "website": "https://github.com/Rencontres-Linux-au-Quebec/rlq-odoo-addons",
    "license": "AGPL-3",
    "depends": ["base"],
    "data": [],
    "installable": True,
    "auto_install": False,
    "application": False,
}
