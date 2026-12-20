# rlq_attack_report

*Français plus bas.*

Shows in Odoo the HTML reports of `attack-daily-report.py --html-odoo`
([rlq-admin-tools](https://github.com/Rencontres-Linux-au-Quebec/rlq-admin-tools)): the path of the requests day by day (firewall,
nginx, application), the attacks, the abnormal values in color and the recommendations.

- **Settings > RLQ > Attack report** (administrators): date and time of generation, server, period, number of abnormal values, and a
  list to pick the report to show (the latest by default). The page is shown below.
- The reports are files of `/var/lib/attack-daily-report/` (`NetworkAttacks-server-AAAAMM.html`, one per month), written by `attack-daily-report.py`
  run as root in the container of Odoo. The folder belongs to root with the group of the account that runs Odoo (750, files 640):
  Odoo reads them and cannot change them. **No login, no API key, nothing stored in the database.**
- `attack-daily-report.py` keeps the last 60 reports of each server (`ODOO_HTML_KEEP`). Other folder: system parameter
  `rlq_attack_report.folder`.
- The page is served by `/rlq_attack_report/file/<name>` (administrators only, report names of that folder only) with
  `Content-Security-Policy: sandbox allow-scripts`: the script of the report (choice of columns) runs, but it cannot read the session of
  Odoo nor call it.
- **Password** (optional): `attack-daily-report.py --html-odoo-password` (0.26 or later), as root in the container of Odoo, encrypts the
  reports. The password is asked for the first report opened, then kept in memory until the tab is reloaded or closed; it is never sent to
  the server. HTTPS needed. The number of abnormal values is then in the report only.

## Setting up

1. Install the module (`odoo-update-module.sh` of rlq-admin-tools, or Apps).
2. In the container of Odoo, as root: `attack-daily-report.py --advise --html-odoo` (for example every day from cron).

---

# rlq_attack_report (français)

Affiche dans Odoo les rapports HTML d'`attack-daily-report.py --html-odoo` (rlq-admin-tools) : le parcours des requêtes jour par jour
(pare-feu, nginx, application), les attaques, les valeurs anormales en couleur et les recommandations.

- **RLQ > Sécurité > Rapport d'attaques** (administrateurs) : date et heure de génération, serveur, période, nombre de valeurs
  anormales, et une liste pour choisir le rapport à afficher (le plus récent par défaut). La page s'affiche en dessous.
- **RLQ > Sécurité > Rapport d'attaques (horaire)** (le menu RLQ ouvre directement le dernier rapport horaire) : même affichage pour les rapports horaires de `/var/lib/attack-daily-report/hourly/` (`NetworkAttacks-serveur-AAAAMMJJ.html`, un par jour, réécrit chaque heure), par le minuteur `attack-daily-report.py --hourly-enable` (root, rlq-admin-tools).
- Les rapports sont des fichiers de `/var/lib/attack-daily-report/` (`NetworkAttacks-serveur-AAAAMM.html`, un par mois), écrits par
  `attack-daily-report.py` lancé en root dans le conteneur d'Odoo. Le dossier appartient à root avec le groupe du compte qui fait tourner
  Odoo (750, fichiers 640) : Odoo les lit et ne peut pas les changer. **Ni identifiant, ni clé d'API, rien dans la base de données.**
- `attack-daily-report.py` garde les 60 derniers rapports de chaque serveur (`ODOO_HTML_KEEP`). Autre dossier : paramètre système
  `rlq_attack_report.folder`.
- La page est servie par `/rlq_attack_report/file/<nom>` (administrateurs seulement, noms de rapports de ce dossier seulement) avec
  `Content-Security-Policy: sandbox allow-scripts` : le script du rapport (choix des colonnes) fonctionne, mais il ne peut ni lire la
  session d'Odoo ni l'appeler.
- **Mot de passe** (facultatif) : `attack-daily-report.py --html-odoo-password` (0.26 ou plus récent), en root dans le conteneur d'Odoo,
  chiffre les rapports. Le mot de passe est demandé au premier rapport ouvert, puis gardé en mémoire jusqu'au rechargement ou à la fermeture
  de l'onglet ; il n'est jamais envoyé au serveur. HTTPS requis. Le nombre de valeurs anormales est alors seulement dans le rapport.

## Mise en service

1. Installer le module (`odoo-update-module.sh` de rlq-admin-tools, ou Applications).
2. Dans le conteneur d'Odoo, en root : `attack-daily-report.py --advise --html-odoo` (par exemple chaque jour par cron).
