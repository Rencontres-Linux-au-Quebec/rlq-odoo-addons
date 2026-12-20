# -*- coding: utf-8 -*-
# Copyright (C) 2026 Services-Conseils Linux Inc. (info@rencontres-linux.quebec)
# Copyright (C) 2026 Rencontres Linux au Quebec contributors
# Licence: GNU Affero General Public License v3 or later (https://www.gnu.org/licenses/agpl-3.0.html)
"""The menu RLQ for the administrators of the surveys (Odoo test runner)."""
from odoo.tests.common import TransactionCase, new_test_user


class TestSurveyMenu(TransactionCase):
    def visible(self, user):
        return self.env["ir.ui.menu"].with_user(user).search([("id", "child_of", self.env.ref("rlq_attack_report.menu_rlq_root").id)])

    def test_survey_manager_sees_rlq_surveys_only(self):
        user = new_test_user(self.env, login="rlq-survey-manager", groups="base.group_user,survey.group_survey_manager")
        menus = self.visible(user)
        self.assertIn(self.env.ref("rlq_attack_report.menu_rlq_root"), menus)
        self.assertIn(self.env.ref("rlq_survey_menu.menu_rlq_surveys_synchro_sommaire"), menus)
        for hidden in ("rlq_attack_report.menu_rlq_settings_root", "rlq_attack_report.menu_rlq_attack_report_viewer",
                       "rlq_update_report.menu_rlq_update_report_viewer", "rlq_update_report.menu_rlq_log_summary_viewer"):
            record = self.env.ref(hidden, raise_if_not_found=False)
            if record:
                self.assertNotIn(record, menus, hidden)
        action = self.env.ref("rlq_attack_report.action_rlq_home").with_user(user).run()
        self.assertEqual(action["res_model"], "rlq.survey.report.wizard")       # first entry: Sélection manuelle des sondages

    def test_survey_user_does_not_see_rlq(self):
        user = new_test_user(self.env, login="rlq-survey-user", groups="base.group_user,survey.group_survey_user")
        self.assertFalse(self.visible(user))

    def test_same_actions_and_groups_as_the_surveys_application(self):
        mirror = self.env.ref("rlq_survey_menu.menu_rlq_surveys").child_id
        original = self.env.ref("rlq_survey_report.menu_rlq_survey_report_in_survey_app").child_id
        by_action = {(m.action, m.groups_id) for m in original}
        for menu in mirror:
            self.assertIn((menu.action, menu.groups_id), by_action, menu.name)
