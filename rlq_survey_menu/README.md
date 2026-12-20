# rlq_survey_menu

*Français plus bas.*

Shows the top menu **RLQ** to the administrators of the surveys (group *Surveys: Administrator*).

- **RLQ > Surveys** repeats the entries of *Surveys > Rapports RLQ* (module `rlq_survey_report`), with the same groups: a survey
  administrator sees in RLQ exactly what he already sees in the Surveys application, nothing more.
- **RLQ > Security**, **Update** and **Log summary** keep the group *Administration: Settings*: survey administrators do not see them.
- A click on **RLQ** opens the hourly attack report for an administrator of the system, and the first entry of RLQ > Surveys for a
  survey administrator (`rlq_attack_report` 18.0.1.9.0 or later).
- Depends on `rlq_attack_report` and `rlq_survey_report`; installed on its own when both are installed (`auto_install`).

---

# rlq_survey_menu (français)

Affiche le menu du haut **RLQ** aux administrateurs des sondages (groupe *Sondages : Administrateur*).

- **RLQ > Sondages** reprend les entrées de *Sondages > Rapports RLQ* (module `rlq_survey_report`), avec les mêmes groupes : un
  administrateur des sondages voit dans RLQ exactement ce qu'il voit déjà dans l'application Sondages, rien de plus.
- **RLQ > Sécurité**, **Mise à jour** et **Sommaire des logs** gardent le groupe *Administration : Paramètres* : les administrateurs des
  sondages ne les voient pas.
- Un clic sur **RLQ** ouvre le rapport horaire des attaques pour un administrateur du système, et la première entrée de RLQ > Sondages pour
  un administrateur des sondages (`rlq_attack_report` 18.0.1.9.0 ou plus récent).
- Dépend de `rlq_attack_report` et `rlq_survey_report` ; s'installe de lui-même quand les deux sont installés (`auto_install`).
