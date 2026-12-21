# Changelog - rlq_request_id

## 18.0.1.0.0 - 2026-12-20 23:03

**Short title:** new module: one line in the Odoo log per request, with the nginx identifier (X-Request-ID), the account and the address.

**Reason for the request:** the log summary of collect-all-advise.sh (rlq-admin-tools) could not tie a line of nginx to the action in Odoo; the administrator chose a small Odoo module (2026-12-20). nginx sends the identifier since its configuration 1.41 (nginx-hardening.sh 2.177).

**Changes:**

- `models/ir_http.py`: `IrHttp._pre_dispatch()` writes the line; `request_line()` and `clean()` build it.
- `__manifest__.py` (depends on `base`), `README.md`, `ruff.toml`, `tests/test_request_line.py` (3 tests that run without Odoo).

**Bugs fixed:** none (new module).

**Safeguards and edge cases:**

- An identifier that is not 32 hexadecimal digits (header forged by a client that reached Odoo without nginx) is written `-`.
- Spaces, control characters and line feeds of the login and of the path are replaced: one request is always one line; the path is cut at 200 characters.
- A failure to write the line never stops the request (DEBUG message only).
- No password, no form content, no cookie is written.

**Checks performed:** `python3 rlq_request_id/tests/test_request_line.py -v` (3 tests without Odoo); ruff; py_compile. Not yet run in a real Odoo.

**Action required:** install the module in DEV, check a line `rlq_request_id: rid=...` in the Odoo log after a page of the site, then in PROD. nginx must have the configuration 1.41 (`nginx-hardening.sh --update`), otherwise rid=- .
