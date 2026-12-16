from datetime import date

import pytest

from ledgerx_employee.engine.access import ACTIONS, STAFF_ROLES, acts_on_own_record, resolve
from ledgerx_employee.engine.balance import balance_rows
from ledgerx_employee.engine.penalty import ack_problem, problems, salary_payload

ALL_ALLOWED = {a: 1 for a in ACTIONS}


# ---------------------------------------------------------------- access
def test_actions_are_the_four_hr_controls():
	assert ACTIONS == ("leave", "advance", "checkin", "attendance_request")


def test_without_an_override_the_global_default_decides():
	assert resolve("leave", {"leave": 1}, None) is True
	assert resolve("leave", {"leave": 0}, None) is False
	assert resolve("leave", {"leave": 0}, {"leave": "Default"}) is False


def test_an_override_beats_the_global_default_both_ways():
	assert resolve("advance", {"advance": 0}, {"advance": "Allow"}) is True
	assert resolve("advance", {"advance": 1}, {"advance": "Block"}) is False


def test_a_missing_default_means_allowed_so_installing_changes_nothing():
	assert resolve("checkin", {}, None) is True
	assert resolve("checkin", {"checkin": None}, {"checkin": ""}) is True
	assert resolve("checkin", {"checkin": ""}, None) is True
	assert resolve("checkin", {"checkin": "0"}, None) is False and resolve("checkin", {"checkin": "1"}, None) is True


def test_an_unknown_action_or_choice_is_an_error_not_a_silent_allow():
	with pytest.raises(ValueError):
		resolve("salary", ALL_ALLOWED, None)
	with pytest.raises(ValueError):
		resolve("leave", ALL_ALLOWED, {"leave": "Maybe"})


def test_only_an_employee_acting_on_his_own_record_is_gated():
	assert acts_on_own_record("a@x.com", "a@x.com", {"Employee"}) is True
	assert acts_on_own_record("a@x.com", "b@x.com", {"Employee"}) is False
	assert acts_on_own_record("a@x.com", None, {"Employee"}) is False


@pytest.mark.parametrize("role", STAFF_ROLES)
def test_hr_staff_are_never_gated_even_on_their_own_record(role):
	assert acts_on_own_record("a@x.com", "a@x.com", {"Employee", role}) is False


def test_administrator_and_guest_are_never_gated():
	assert acts_on_own_record("Administrator", "Administrator", set()) is False
	assert acts_on_own_record("Guest", "Guest", set()) is False


def test_staff_roles_are_exactly_the_three_hr_admin_roles():
	assert set(STAFF_ROLES) == {"HR User", "HR Manager", "System Manager"}


# ---------------------------------------------------------------- penalties
D = date


def _p(**kw):
	base = dict(deducts=True, amount=100, payroll_date=D(2026, 12, 31), penalty_date=D(2026, 12, 10), component_type="Deduction", has_component=True, joining_date=D(2020, 1, 1))
	base.update(kw)
	return problems(**base)


def test_a_valid_deduction_has_no_problems():
	assert _p() == []


def test_a_warning_has_no_amount_and_needs_nothing_else():
	assert problems(deducts=False, amount=0, payroll_date=None, penalty_date=D(2026, 12, 10), component_type=None, has_component=False, joining_date=None) == []
	assert "warning_has_amount" in problems(deducts=False, amount=50, payroll_date=None, penalty_date=D(2026, 12, 10), component_type=None, has_component=False, joining_date=None)


def test_a_deduction_needs_a_positive_amount_a_date_and_a_deduction_component():
	assert "deduction_needs_amount" in _p(amount=0)
	assert "amount_negative" in _p(amount=-5)
	assert "deduction_needs_date" in _p(payroll_date=None)
	assert "no_component" in _p(has_component=False, component_type=None)
	assert "component_not_deduction" in _p(component_type="Earning")


def test_the_pay_date_cannot_precede_the_penalty_date():
	assert "pay_date_before_penalty" in _p(payroll_date=D(2026, 12, 1))
	assert _p(payroll_date=D(2026, 12, 10)) == []


def test_a_penalty_cannot_predate_the_joining_date():
	assert "before_joining" in _p(penalty_date=D(2019, 12, 31))
	assert _p(joining_date=None) == []


def test_a_deduction_needs_what_hrms_additional_salary_needs():
	assert "employee_not_active" in _p(employee_active=False)
	assert "no_salary_structure" in _p(has_structure=False)
	assert "pay_date_before_joining" in _p(payroll_date=D(2019, 12, 31), penalty_date=D(2019, 12, 31), joining_date=D(2020, 1, 1))
	assert "pay_date_after_relieving" in _p(relieving_date=D(2026, 12, 15))
	assert _p(relieving_date=D(2026, 12, 31)) == []


def test_a_warning_never_needs_a_salary_structure_or_an_active_employee():
	assert problems(deducts=False, amount=0, payroll_date=None, penalty_date=D(2026, 12, 10), component_type=None, has_component=False,
		joining_date=None, employee_active=False, has_structure=False) == []


def test_a_component_based_on_taxable_salary_cannot_carry_a_penalty():
	assert "component_tax_based" in _p(component_tax_based=True)
	assert _p(component_tax_based=False) == []


def test_salary_payload_is_a_one_off_deduction_linked_back_to_the_penalty():
	p = salary_payload(employee="HR-EMP-1", component="Penalty", amount=125.5, company="X", currency="EGP", payroll_date=D(2026, 12, 31), penalty="EP-2026-00001")
	assert p == {
		"doctype": "Additional Salary", "employee": "HR-EMP-1", "salary_component": "Penalty", "amount": 125.5, "company": "X",
		"currency": "EGP", "payroll_date": D(2026, 12, 31), "is_recurring": 0, "overwrite_salary_structure_amount": 0,
		"ref_doctype": "Employee Penalty", "ref_docname": "EP-2026-00001",
	}


def test_acknowledge_rules():
	assert ack_problem(docstatus=1, employee="E1", my_employee="E1", acknowledged=0) is None
	assert ack_problem(docstatus=1, employee="E1", my_employee="E2", acknowledged=0) == "not_yours"
	assert ack_problem(docstatus=1, employee="E1", my_employee=None, acknowledged=0) == "not_yours"
	assert ack_problem(docstatus=0, employee="E1", my_employee="E1", acknowledged=0) == "not_yours"
	assert ack_problem(docstatus=2, employee="E1", my_employee="E1", acknowledged=0) == "not_yours"
	assert ack_problem(docstatus=1, employee="E1", my_employee="E1", acknowledged=1) == "already"


# ---------------------------------------------------------------- balance
def test_balance_rows_are_sorted_and_tolerate_missing_numbers():
	details = {"leave_allocation": {
		"Sick": {"total_leaves": 7, "leaves_taken": 2, "leaves_pending_approval": 1, "remaining_leaves": 4},
		"Annual": {"total_leaves": 21.0, "remaining_leaves": 18.5},
		"Broken": None,
	}}
	rows = balance_rows(details)
	assert [r["leave_type"] for r in rows] == ["Annual", "Sick"]
	assert rows[0] == {"leave_type": "Annual", "total": 21.0, "taken": 0.0, "pending": 0.0, "remaining": 18.5}
	assert rows[1]["pending"] == 1.0 and rows[1]["remaining"] == 4.0


def test_balance_rows_of_nothing_is_an_empty_list():
	assert balance_rows(None) == [] and balance_rows({}) == [] and balance_rows({"leave_allocation": None}) == []
