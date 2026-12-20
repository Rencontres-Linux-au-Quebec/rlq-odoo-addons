# Changelog

## rlq_survey_menu

### 18.0.1.0.0 - First version: menu RLQ visible to the administrators of the surveys

- Reason for the request: the menu RLQ must be visible to the administrators of the surveys in Odoo.
- Changes: new module. views/rlq_survey_menu_views.xml: group survey.group_survey_manager added to rlq_attack_report.menu_rlq_root; sub-menu RLQ > Surveys with the 17 entries of Surveys > Rapports RLQ (same actions, same groups, same order). i18n/fr.po (French names of rlq_survey_report), README, tests/test_survey_menu.py.
- Bugs fixed: none.
- Safeguards and edge cases: no right is added: each entry keeps the group of the original entry, so a survey administrator without the group Events: User does not see the event entries; RLQ > Security, Update and Log summary stay for base.group_system; a mere survey user (not administrator) does not see RLQ.
- Checks performed: XML parsed, fr.po checked, ruff. Not run in Odoo here: test_survey_menu.py not run.
- Action required from the user: update rlq_attack_report (18.0.1.9.0), then install rlq_survey_menu (Apps, or odoo-update-module.sh); DEV first.
