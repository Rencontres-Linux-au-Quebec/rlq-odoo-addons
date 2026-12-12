# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
{
    "name": "Verrou de connexion par compte / Per-account login lock",
    "summary": "Bloque temporairement un compte apres trop d'echecs de mot de passe, sans bloquer l'adresse. "
               "Temporarily locks an account after too many wrong passwords, without blocking the address.",
    "description": """
Verrou de connexion par compte
==============================

* Compte interne, adresse inconnue pour ce compte : 5 echecs en 15 minutes, blocage 15 minutes, alerte a l'administrateur.
* Compte interne, adresse connue pour ce compte : 8 echecs, blocage 15 minutes.
* Portail ou public, adresse connue pour ce compte (connexion reussie dans les 183 derniers jours, soit six mois, parametre systeme rlq_login_lock.known_ip_retention_days) : 8 echecs, blocage 15 minutes.
* Portail ou public, adresse inconnue pour ce compte : 5 echecs, blocage 15 minutes.
* Adresses de confiance (parametre rlq_login_lock.trusted_ips) : jamais comptees, jamais bloquees par ce module.

Le compteur est stocke en base de donnees : il est partage entre tous les processus Odoo.
Les echecs venus d'adresses inconnues ne bloquent que les adresses inconnues : jamais le titulaire a son adresse habituelle.
L'API (/xmlrpc, /jsonrpc) suit les memes regles.
Le blocage par compte est independant de l'adresse : un reseau partage (universite, entreprise) n'est pas bloque.

Per-account login lock
======================

* Internal account, address unknown for this account: 5 failures in 15 minutes, 15 minute lock, administrator alerted.
* Internal account, address already known for this account: 8 failures, 15 minute lock.
* Portal or public account, address already known for this account (successful login in the last 183 days, six months, system parameter rlq_login_lock.known_ip_retention_days): 8 failures, 15 minute lock.
* Portal or public account, unknown address for this account: 5 failures, 15 minute lock.
* Trusted addresses (parameter rlq_login_lock.trusted_ips): never counted, never locked by this module.

The counter is stored in the database, so it is shared by all Odoo workers.
Failures from unknown addresses only lock the unknown addresses: never the owner at the usual address.
The API (/xmlrpc, /jsonrpc) follows the same rules.
The lock is per account, not per address: a shared network (university, company) is not blocked.

Administrators see and unlock the locks in Settings > Administration > Verrous de connexion.
""",
    "author": "Services-Conseils Linux Inc. / Rencontres Linux au Quebec",
    "website": "https://rencontres-linux.quebec",
    "license": "AGPL-3",
    "category": "Administration",
    "version": "18.0.1.5.0",
    "depends": ["base"],
    "data": [
        "security/ir.model.access.csv",
        "views/rlq_login_lock_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
