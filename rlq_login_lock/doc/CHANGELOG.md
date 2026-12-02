# Changelog

## rlq_login_lock

### 18.0.1.0.0 - Per-account login lock (6 / 8 / 12 failures), stored in the database

- Reason for the request: a shared address (university, company) must not be blocked for the wrong password of one account.
  The fail2ban odoo-auth jail banned a whole network on 2026-12-01; Odoo's own cooldown counts per address, in memory.
- Changes: res.users._login (refuses a locked account, counts failures, clears the count on success); rlq.login.lock
  (counter and lock per login, action_unlock for administrators); rlq.login.known.ip (address of each successful login,
  kept 365 days); policy.py (pure rules, unit tested); trusted addresses in ir.config_parameter rlq_login_lock.trusted_ips.
- Rules: internal account 6 failures in 15 minutes, 30 minute lock; portal or public account 8 failures (unknown address)
  or 12 failures (address already known for this account), 15 minute lock.
- Bugs fixed: none (new module).
- Safeguards and edge cases: the counter is in the database (shared by all workers); each step runs in its own transaction
  so a refused login is still counted; unknown logins are counted too (no enumeration by timing); counters idle for a day
  and not locked are purged; a trusted address is never counted nor blocked.
- Checks performed: rules unit tested in tests/test_policy.py (run with the Odoo test runner). Not run on a live database
  in this session.
- Action required: install the module; set trusted addresses in rlq_login_lock.trusted_ips; review the default
  base.login_cooldown_after (Odoo's own per-address cooldown, 5 failures then 60 seconds) with the administrator.
