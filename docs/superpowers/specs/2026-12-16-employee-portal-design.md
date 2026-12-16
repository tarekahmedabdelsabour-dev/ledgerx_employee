# Employee Portal (ledgerx_employee) - design

## Intent
The employee should not have to visit HR except in narrow cases. HRMS already ships a mobile
app at `/hrms` (check-in, leave, advance, attendance and expense requests, leave/attendance/salary-slip
dashboards). This module does NOT rebuild it. It adds what HRMS lacks, as its own module linked to HR.

## Approaches considered
- A. HRMS as is: nothing to build, but no penalties and no HR control over what an employee may request.
- B. Own full employee app: repeats HRMS, and every HRMS update can break it.
- C (chosen by the user): HRMS stays the base; a small LedgerX module adds penalties, HR control switches and an Arabic home page.

## Goals
1. Penalties: HR records them, the employee sees only his own, a deduction becomes an HRMS Additional Salary.
2. HR control: global defaults plus a per-employee override for four actions: leave, advance, check-in, attendance request.
3. `/my-hr`: Arabic mobile page with leave balance, the actions HR allows (linking into `/hrms`) and the employee's penalties.

## Non-goals
Rebuilding any HRMS screen; approvals (HRMS workflows stay); payroll maths; push or SMS notifications;
biometric devices; any penalty tariff or divisor (HR types every amount).

## Decisions (builder's calls)
- No policy values in code: penalty types, amounts and the pay date are typed by HR.
- A penalty type is either warning-only or a deduction. A deduction needs a deduction-type salary component;
  days-of-pay are informational, the amount is typed.
- Submitting a deduction creates and submits an Additional Salary (non-recurring, one payroll date).
  Cancelling the penalty cancels it; HRMS refuses if payroll already used it, and the message is shown.
- Defaults allow everything, so installing changes nothing until HR blocks something.
- Blocking is enforced server-side (`before_insert`) only when the employee acts on his own record and has
  no HR User, HR Manager or System Manager role. A failure inside the check fails open and is logged.
- The employee reads only his own submitted penalties; only HR creates or changes them.
- The employee can acknowledge a penalty (sets who/when), nothing else.
- Leave balance comes from HRMS `get_leave_details`; if that call fails the page says so and keeps working.
