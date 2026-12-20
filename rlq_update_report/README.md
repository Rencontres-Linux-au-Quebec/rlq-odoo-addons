# rlq_update_report

*Français plus bas.*

Shows in Odoo the HTML reports of `pve-security-audit.py --html-odoo`
([rlq-admin-tools](https://github.com/Rencontres-Linux-au-Quebec/rlq-admin-tools)): the pending updates, the known vulnerabilities and
the security score of the Proxmox host, of its LXC containers and of its virtual machines.

- **RLQ > Update** (administrators): verdict, date of the audit, machines to update, score, and a list to pick the report to show
  (the latest by default). The page is shown below.
- The reports are files of `/var/lib/pve-security-audit-report/` (`pve-security-audit-HOST-YYYYMMDD-HHMMSS.html`) of the container of
  Odoo, written from the Proxmox host. The folder belongs to root with the group of the account that runs Odoo (750, files 640): Odoo
  reads them and cannot change them. **No login, no API key, nothing stored in the database.**
- Other folder: system parameter `rlq_update_report.folder`.
- The page is served by `/rlq_update_report/file/<name>` (administrators only, report names of that folder only) with a
  `Content-Security-Policy: sandbox`: it cannot reach the session of Odoo.
- **Password**: the report is encrypted on the Proxmox host and decrypted by the browser (HTTPS needed). The password is asked when the
  first report is opened, then kept in memory until the tab is reloaded or closed. Odoo has neither the report in clear nor the password;
  the verdict, the score and the numbers of machines are therefore in the report only.

- **RLQ > Log summary** (administrators): the pages of `collect-all-advise.sh --html-odoo` (were there attacks, did one succeed, what is
  missing to tell), from `/var/lib/collect-all-advise-report/` (`collect-all-advise-HOST-YYYYMMDD-HHMMSS.html`; system parameter
  `rlq_update_report.logs_folder`). Same viewer, same isolation, **same password**: typed once, it opens the reports of both menus.

## Setting up

1. Install the module (`odoo-update-module.sh` of rlq-admin-tools, or Apps). It needs `rlq_attack_report`, which holds the RLQ menu.
2. On the Proxmox host, as root: `pve-security-audit.py --html-odoo --html-odoo-lxc N` (N: number of the LXC container of Odoo), or
   `HTML_ODOO=yes` and `HTML_ODOO_LXC=N` in `/etc/default/pve-security-audit.conf` for every audit. Version 1.64 or later. The program asks to choose the password the first time (`--html-odoo-password` changes it).
3. Log summary, on the Proxmox host, as root: `collect-all-advise.sh --html-odoo-lxc N` (version 1.45 or later).

---

# rlq_update_report (français)

Affiche dans Odoo les rapports HTML de `pve-security-audit.py --html-odoo` (rlq-admin-tools) : les mises à jour en attente, les failles
connues et le pointage de sécurité de l'hôte Proxmox, de ses conteneurs LXC et de ses machines virtuelles.

- **RLQ > Mise à jour** (administrateurs) : verdict, date de l'audit, machines à mettre à jour, pointage, et une liste pour choisir le
  rapport à afficher (le plus récent par défaut). La page s'affiche en dessous.
- Les rapports sont des fichiers de `/var/lib/pve-security-audit-report/` (`pve-security-audit-HOTE-AAAAMMJJ-HHMMSS.html`) du conteneur
  d'Odoo, écrits depuis l'hôte Proxmox. Le dossier appartient à root avec le groupe du compte qui fait tourner Odoo (750, fichiers 640) :
  Odoo les lit et ne peut pas les changer. **Ni identifiant, ni clé d'API, rien dans la base de données.**
- Autre dossier : paramètre système `rlq_update_report.folder`.
- La page est servie par `/rlq_update_report/file/<nom>` (administrateurs seulement, noms de rapports de ce dossier seulement) avec un
  `Content-Security-Policy: sandbox` : elle ne peut pas atteindre la session d'Odoo.
- **Mot de passe** : le rapport est chiffré sur l'hôte Proxmox et déchiffré par le navigateur (HTTPS requis). Le mot de passe est demandé
  à l'ouverture du premier rapport, puis gardé en mémoire jusqu'au rechargement ou à la fermeture de l'onglet. Odoo n'a ni le rapport en
  clair ni le mot de passe ; le verdict, le pointage et les nombres de machines sont donc seulement dans le rapport.

- **RLQ > Sommaire des logs** (administrateurs) : les pages de `collect-all-advise.sh --html-odoo` (y a-t-il eu des attaques, l'une a-t-elle
  réussi, que manque-t-il pour le dire), dans `/var/lib/collect-all-advise-report/` (`collect-all-advise-HOTE-AAAAMMJJ-HHMMSS.html` ; paramètre
  système `rlq_update_report.logs_folder`). Même visionneuse, même isolation, **même mot de passe** : tapé une fois, il ouvre les rapports des
  deux menus.

## Mise en service

1. Installer le module (`odoo-update-module.sh` de rlq-admin-tools, ou Applications). Il demande `rlq_attack_report`, qui porte le menu RLQ.
2. Sur l'hôte Proxmox, en root : `pve-security-audit.py --html-odoo --html-odoo-lxc N` (N : numéro du conteneur LXC d'Odoo), ou
   `HTML_ODOO=yes` et `HTML_ODOO_LXC=N` dans `/etc/default/pve-security-audit.conf` pour chaque audit. Version 1.64 ou plus récente. Le programme demande de choisir le mot de passe la première fois
   (`--html-odoo-password` le change).
3. Sommaire des logs, sur l'hôte Proxmox, en root : `collect-all-advise.sh --html-odoo-lxc N` (version 1.45 ou plus récente).
