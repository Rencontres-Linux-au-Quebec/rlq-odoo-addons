# Changelog

## rlq_login_lock

### 18.0.1.6.0 - Error 500 at the first wrong password

- Reason for the request: error seen by the administrator on the production site on 2026-12-18 at 18:58: a visitor who wanted to register for an event got an error 500 at /web/login ("unsupported operand type(s) for -: 'datetime.datetime' and 'bool'").
- Changes: policy.py: after_failure() accepts an empty date given as False. models/res_users.py: _rlq_record() writes an unexpected error of the counter in the log and lets the login go on. Tests: tests/test_policy.py and tests/test_lock.py.
- Bugs fixed:
  - symptom: error 500 instead of "Wrong login/password" at each wrong password of an account without a running count. Diagnosis: an empty Datetime field of Odoo is False, and the code only tested None; the tests of policy.py only used None, and tests/test_lock.py, which shows the error, had not been run. Fix: both values are accepted.
  - consequence of the same error: the transaction of the counter was cancelled, so no failure was recorded for these accounts and the lock never applied to them. It works now.
- Safeguards and edge cases: a correct password was not affected by this error; a refused login stays refused when the counter fails.
- Checks performed: tests/test_policy.py run outside Odoo (10 tests): the new test fails with the old code and passes with the new one. No Odoo instance here: tests/test_lock.py was not run.
- Action required: update the code, then restart Odoo (no new field: -u is not required). The lock really starts to count from now on: 5 wrong passwords in 15 minutes from an unknown address, 8 from a known one, lock the account for 15 minutes.

### 18.0.1.5.0 - Lock by scope (usual address or the others), same rule for every login, API included

- Reason for the request: security review of 2026-12-08, approved by the administrator.
- Changes: models/res_users.py: new override of check() (password of the API calls), shared code in _rlq_guarded(); _rlq_record() tries again when simultaneous attempts write the same line. models/rlq_login_lock.py: new field address (a known address of the account, or "unknown" for all the others together), unique per login and address; _rlq_known(), _rlq_lock_of(); last_success written at most once a day; purge of the expired locks. policy.py: scope(), login_key(), MAX_LOGIN; unknown address: 5 failures and 15 minutes for every login (before: internal 5 and 30 minutes, others 6 and 15 minutes). views: column address. Manifest: description FR and EN. New tests/test_lock.py.
- Bugs fixed: the owner of an account was locked at the usual address by failures sent from elsewhere; the API calls were not counted; the threshold differed between internal and other logins; expired locks were never purged.
- Safeguards and edge cases: the administrator alert stays for the internal accounts only, and a lock with an alert is kept until it is unlocked by an administrator; an API client whose address is known is not affected by failures from elsewhere; a call outside a web request is not counted; a login longer than 254 characters is cut in the counters.
- Checks performed: tests/test_policy.py run outside Odoo (9 tests); Python files compiled; XML parsed; Odoo 18.0 source read (res.users check, _login, ormcache). No Odoo instance here: tests/test_lock.py was not run.
- Action required: -u rlq_login_lock if the module is installed, then restart Odoo. Test on DEV first: web login, then one program that uses the API. Each API call now makes a few more short queries.

### 18.0.1.4.0 - Known addresses kept six months by default (183 days)

- Reason for the request: the administrator chose six months, the default retention of the nginx logs (LOG_RETENTION_MONTHS=6 in /etc/default/nginx-hardening.conf), instead of 90 days for the known addresses of an account.
- Changes: policy.py: KNOWN_IP_RETENTION_DAYS = 183, the fallback of known_ip_retention() for an absent or invalid value. Manifest: description FR and EN (183 days), version 18.0.1.4.0. Tests: TestKnownIpRetention updated (default 183).
- Bugs fixed: none.
- Safeguards and edge cases: unchanged (system parameter rlq_login_lock.known_ip_retention_days, 1 to 3650 days; an invalid value falls back to the default).
- Checks performed: tests/test_policy.py (TestPolicy 5 tests, TestKnownIpRetention 2 tests), run outside Odoo.
- Action required: none, unless you want another value.

### 18.0.1.3.0 - Known addresses kept 90 days, configurable in the system parameters

- Reason for the request: an IP linked to an account is personal information (Quebec Law 25). A known address is only useful to recognise the usual address of an account, so its retention must be short and set by the administrator. It was fixed at 365 days.
- Changes: policy.py: known_ip_retention(raw) (default 90 days, invalid or out-of-range values fall back to 90, maximum 3650); models/rlq_login_known_ip.py: _rlq_retention() reads the system parameter rlq_login_lock.known_ip_retention_days (Settings > Technical > System Parameters); the purge uses it. Manifest: description FR and EN, version 18.0.1.3.0. Tests: TestKnownIpRetention (2 tests, run outside Odoo).
- Bugs fixed: none.
- Safeguards and edge cases: no parameter means 90 days; a non-numeric or out-of-range value is ignored (90 days). Shorter retention means an address is "unknown" again sooner, so the portal rule (6 failures) applies more often: the lock is still per account. Existing known addresses older than the new value are purged at the next successful login or failure.
- Checks performed: tests/test_policy.py (TestPolicy 5 tests, TestKnownIpRetention 2 tests), run outside Odoo.
- Action required: none, unless you want another value: set rlq_login_lock.known_ip_retention_days in the system parameters.

### 18.0.1.2.0 - Internal accounts also by address: unknown address 5 failures with administrator alert, known address 8

- Reason for the request: the rules for internal accounts did not look at the address; the table agreed on 2026-12-02 distinguishes a known address (8 failures, 15 minutes) from an unknown one (5 failures, 30 minutes, administrator alerted).
- Changes: policy.py: INTERNAL replaced by INTERNAL_UNKNOWN_IP (5, 30 min, "alert") and INTERNAL_KNOWN_IP (8, 15 min); profile() takes the address into account for internal accounts too. models/rlq_login_lock.py: new field alerted, set when an alert rule locks an account (log at ERROR level), cleared by action_unlock. views: alerted column in the list. manifest: description FR and EN, version 18.0.1.2.0.
- Bugs fixed: the internal accounts were not checked by address (symptom: a locked internal account from a new address was not reported as such); see the request above.
- Safeguards and edge cases: trusted addresses unchanged (never counted); the alert is a log entry and a flag on the lock record, NOT an e-mail (the module does not depend on mail).
- Checks performed: tests/test_policy.py (updated for the four rules and the alert flag), run outside Odoo.
- Action required: decide whether the alert must also be sent by e-mail (this needs the mail module as a dependency); not installed on any instance yet.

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
