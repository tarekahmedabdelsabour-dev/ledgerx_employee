# LedgerX Employee Portal (`ledgerx_employee`)

Employee self-service on top of HRMS. HRMS already ships the employee mobile app at `/hrms` (check-in,
leave, advance and attendance requests, dashboards). This app adds what it lacks:

- **Employee Penalty**: HR records a warning or a deduction; a deduction becomes an HRMS *Additional Salary*; the employee sees only his own penalties and can acknowledge them.
- **HR control**: portal settings (defaults) and *Employee Access Override* (per employee) decide who may request leave, an advance, check in, or request attendance.
- **`/my-hr`**: an Arabic mobile page with the leave balance, what HR allows, and the employee's penalties, linking into `/hrms`.

No amount, tariff or rule is built in; HR types every value. Nothing is blocked until HR blocks it.

Requires ERPNext and HRMS (v16).

## Install
```
cd ~/frappe-bench-v16/apps && git clone https://github.com/tarekahmedabdelsabour-dev/ledgerx_employee
./env/bin/pip install -e apps/ledgerx_employee
bench --site mysite.localhost install-app ledgerx_employee
bench --site mysite.localhost migrate
```

Tests (no Frappe needed): `python3 -m pytest`. DocTypes are generated: edit `tools/spec.py`, `tools/ar.py`, then run `python3 tools/gen.py && python3 tools/gen_desk.py`.

Arabic guide: `docs/GUIDE_AR.md`.
