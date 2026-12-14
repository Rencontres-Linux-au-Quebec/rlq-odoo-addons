# rlq_attack_report

*Français plus bas.*

Shows in Odoo the HTML reports of `attack-daily-report.py --html-odoo`
([rlq-admin-tools](https://github.com/Rencontres-Linux-au-Quebec/rlq-admin-tools)): the path of the requests day by day (firewall,
nginx, application), the attacks, the abnormal values in color and the recommendations.

- **Settings > RLQ > Attack report** (administrators): date and time of generation, server, period, number of abnormal values, and a
  list to pick the report to show (the latest by default). The page is shown below.
- **Settings > RLQ > Kept reports**: the list of the reports kept, to delete some.
- The last **60** reports of each server are kept (system parameter `rlq_attack_report.keep`, 1 to 1000); an older one is deleted
  when a new one arrives.
- The page is served by `/rlq_attack_report/<id>/html` (administrators only) with `Content-Security-Policy: sandbox allow-scripts`:
  the script of the report (choice of columns) runs, but it cannot read the session of Odoo nor call it.

## Setting up the sending account

1. Install the module (`odoo-update-module.sh` of rlq-admin-tools, or Apps).
2. Create or reuse an internal account for the robot (for example `tux-bot`) and add it to the group **Attack report: publication**
   (Settings > Users > the account > Technical / Other). This group may only add reports and read its own ones.
3. Connected as that account: Preferences > Account Security > New API Key.
4. On each server, in `/etc/default/attack-daily-report.conf` (mode 600): `ODOO_URL`, `ODOO_DB`, `ODOO_LOGIN`, `ODOO_API_KEY`.
5. `attack-daily-report.py --html-odoo --advise` (for example every day from cron).

---

# rlq_attack_report (français)

Affiche dans Odoo les rapports HTML d'`attack-daily-report.py --html-odoo` (rlq-admin-tools) : le parcours des requêtes jour par jour
(pare-feu, nginx, application), les attaques, les valeurs anormales en couleur et les recommandations.

- **Paramètres > RLQ > Rapport d'attaques** (administrateurs) : date et heure de génération, serveur, période, nombre de valeurs
  anormales, et une liste pour choisir le rapport à afficher (le plus récent par défaut). La page s'affiche en dessous.
- **Paramètres > RLQ > Rapports conservés** : la liste des rapports conservés, pour en supprimer.
- Les **60** derniers rapports de chaque serveur sont conservés (paramètre système `rlq_attack_report.keep`, de 1 à 1000) ; le plus
  ancien est supprimé à l'arrivée d'un nouveau.
- La page est servie par `/rlq_attack_report/<id>/html` (administrateurs seulement) avec `Content-Security-Policy: sandbox allow-scripts` :
  le script du rapport (choix des colonnes) fonctionne, mais il ne peut ni lire la session d'Odoo ni l'appeler.

## Préparer le compte d'envoi

1. Installer le module (`odoo-update-module.sh` de rlq-admin-tools, ou Applications).
2. Créer ou reprendre un compte interne pour le robot (par exemple `tux-bot`) et l'ajouter au groupe **Rapport d'attaques : publication**
   (Paramètres > Utilisateurs > le compte > Technique / Autre). Ce groupe peut seulement ajouter des rapports et lire les siens.
3. Connecté avec ce compte : Préférences > Sécurité du compte > Nouvelle clé d'API.
4. Sur chaque serveur, dans `/etc/default/attack-daily-report.conf` (mode 600) : `ODOO_URL`, `ODOO_DB`, `ODOO_LOGIN`, `ODOO_API_KEY`.
5. `attack-daily-report.py --html-odoo --advise` (par exemple chaque jour par cron).
