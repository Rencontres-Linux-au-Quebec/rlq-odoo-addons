# rlq_request_id

Relie une ligne du journal de nginx à l'action exacte dans Odoo. / Ties a line of the nginx log to the exact action in Odoo.

## Français

- nginx (configuration 1.41 de rlq-admin-tools, `nginx-hardening.sh --update`) écrit `rid=IDENTIFIANT` à la fin de chaque ligne et envoie `X-Request-ID` à Odoo.
- Ce module écrit au début de chaque requête traitée par Odoo : `rlq_request_id: rid=IDENTIFIANT uid=7 login=nom ip=203.0.113.9 POST /web/login`.
- Les lignes suivantes du même PID appartiennent à cette requête, jusqu'à la ligne `rid=` suivante (workers > 0 : un worker traite une requête à la fois).
- Les fichiers statiques ne passent pas par cette étape : ils ne sont pas écrits. Un identifiant qui n'a pas la forme de celui de nginx est écrit `-`.
- Installation : comme tout module (`odoo-update-module.sh`). Aucune donnée, aucune vue, aucun réglage.

## English

- nginx (configuration 1.41 of rlq-admin-tools, `nginx-hardening.sh --update`) writes `rid=IDENTIFIER` at the end of each line and sends `X-Request-ID` to Odoo.
- At the start of each request handled by Odoo, this module writes: `rlq_request_id: rid=IDENTIFIER uid=7 login=name ip=203.0.113.9 POST /web/login`.
- The next lines of the same PID belong to that request, up to the next `rid=` line (workers > 0: a worker handles one request at a time).
- Static files do not go through this step: they are not written. An identifier that does not look like the nginx one is written `-`.
- Installation: like any module (`odoo-update-module.sh`). No data, no view, no setting.
