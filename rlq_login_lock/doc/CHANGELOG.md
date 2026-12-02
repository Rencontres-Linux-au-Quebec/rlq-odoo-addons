# Changelog

## rlq_login_lock

### 18.0.1.1.0 - Lower thresholds: internal 5, portal known address 8, portal unknown address 6

- Reason for the request: 12 failures in 15 minutes is too lenient; a person rarely fails more than 2 or 3 times in a row.
- Changes: policy.py thresholds (internal 5, known address 8, unknown address 6); tests and manifest description updated.
- Bugs fixed: none.
- Safeguards and edge cases: a lower threshold means an attacker can lock a member faster; the lock stays short (15 or 30 minutes) and an administrator can unlock.
- Checks performed: tests/test_policy.py rules (5 tests), run outside Odoo.
- Action required: none.

### 18.0.1.0.0 - Per-account login lock (6 / 8 / 12 failures), stored in the database

- Reason for the request: a shared address (university, company) must not be blocked for the wrong password of one account.
  The fail2ban odoo-auth jail banned a whole network on 2026-12-01; Odoo's own cooldown counts per address, in memory.
- Changes: res.users._login (refuses a locked account, counts failures, clears the count on success); rlq.login.lock
  (counter and lock per login, action_unlock for administrators); rlq.login.known.ip (address of each successful login,
  kept 365 days); policy.py (pure rules, unit tested); trusted addresses in ir.config_parameter rlq_login_lock.trusted_ips.
- Rules (first version, see 18.0.1.1.0 for the current ones): internal 6 failures, portal 8 (unknown address) or 12 (known address), 15 or 30 minute lock.
- Bugs fixed: none (new module).
- Safeguards and edge cases: the counter is in the database (shared by all workers); each step runs in its own transaction
  so a refused login is still counted; unknown logins are counted too (no enumeration by timing); counters idle for a day
  and not locked are purged; a trusted address is never counted nor blocked.
- Checks performed: rules unit tested in tests/test_policy.py (run with the Odoo test runner). Not run on a live database
  in this session.
- Action required: install the module; set trusted addresses in rlq_login_lock.trusted_ips; review the default
  base.login_cooldown_after (Odoo's own per-address cooldown, 5 failures then 60 seconds) with the administrator.
