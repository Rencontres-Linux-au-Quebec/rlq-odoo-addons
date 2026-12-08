# -*- coding: utf-8 -*-
# Copyright (C) 2026 Rencontres Linux au Québec contributors
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl)
"""
post-migrate.py (18.0.1.147.0) - check the box « Attribution automatique permise » (rlq_attribution_auto) of the groups already
linked to a ticket or to a survey answer, when the group gives no right by itself (no inherited group, access right, record rule,
menu or view). Any other linked group is left unchecked and named in the log: an administrator decides.
Never blocks the update: a failure is logged.
"""
import logging

from odoo import SUPERUSER_ID, api

_logger = logging.getLogger(__name__)


def migrate(cr, version):
    if not version:
        return
    try:
        with cr.savepoint():
            env = api.Environment(cr, SUPERUSER_ID, {"active_test": False})
            groups = (env["event.event.ticket"].search([("rlq_group_id", "!=", False)]).rlq_group_id
                      | env["survey.question.answer"].search([("rlq_group_id", "!=", False)]).rlq_group_id)
            plain = groups.filtered(lambda g: not (g.implied_ids or g.model_access or g.rule_groups or g.menu_access or g.view_access))
            plain.write({"rlq_attribution_auto": True})
            _logger.info("rlq_survey_report 18.0.1.147.0: automatic attribution allowed for %d groups", len(plain))
            for group in groups - plain:
                _logger.warning("rlq_survey_report 18.0.1.147.0: group %s (%s) is linked to a ticket or a survey answer and gives rights: "
                                "it is no longer given automatically. Check its members and this link.", group.id, group.full_name)
    except Exception:  # noqa: BLE001 - the update must not fail for this
        _logger.warning("rlq_survey_report 18.0.1.147.0: groups not checked", exc_info=True)
