"""Penalty rules (pure). No amount, percentage or tariff lives here: HR types every value."""


def problems(deducts, amount, payroll_date, penalty_date, component_type, has_component, joining_date=None,
		employee_active=True, has_structure=True, relieving_date=None, component_tax_based=False):
	"""Returns problem codes; the DocType turns each into a translated message."""
	out = []
	amount = float(amount or 0)
	if amount < 0:
		out.append("amount_negative")
	if not deducts:
		if amount > 0:
			out.append("warning_has_amount")
		return out
	if amount == 0:
		out.append("deduction_needs_amount")
	if not payroll_date:
		out.append("deduction_needs_date")
	elif penalty_date and payroll_date < penalty_date:
		out.append("pay_date_before_penalty")
	if not has_component:
		out.append("no_component")
	elif component_type != "Deduction":
		out.append("component_not_deduction")
	elif component_tax_based:
		out.append("component_tax_based")
	if joining_date and penalty_date and penalty_date < joining_date:
		out.append("before_joining")
	# what HRMS itself will insist on when the Additional Salary is made, so HR hears it when saving, not when submitting
	if not employee_active:
		out.append("employee_not_active")
	if payroll_date and joining_date and payroll_date < joining_date:
		out.append("pay_date_before_joining")
	if payroll_date and relieving_date and payroll_date > relieving_date:
		out.append("pay_date_after_relieving")
	if not has_structure:
		out.append("no_salary_structure")
	return out


PROBLEM_TEXT = {
	"amount_negative": "The amount cannot be negative.",
	"warning_has_amount": "A warning has no amount. Choose a deduction type to deduct from the salary.",
	"deduction_needs_amount": "A deduction needs an amount.",
	"deduction_needs_date": "A deduction needs the payroll date it is taken in.",
	"pay_date_before_penalty": "The payroll date cannot be before the penalty date.",
	"no_component": "This penalty type has no salary component to deduct through.",
	"component_not_deduction": "The salary component of this penalty type is not a deduction.",
	"before_joining": "The penalty date is before the employee joined.",
	"component_tax_based": "A salary component that depends on taxable salary cannot be used for a penalty.",
	"employee_not_active": "A deduction can only be taken from an active employee.",
	"pay_date_before_joining": "The payroll date is before the employee joined.",
	"pay_date_after_relieving": "The payroll date is after the employee's relieving date.",
	"no_salary_structure": "The employee has no submitted salary structure assignment starting on or before the payroll date.",
}


def salary_payload(employee, component, amount, company, currency, payroll_date, penalty):
	"""The Additional Salary HRMS reads when it makes the salary slip."""
	return {
		"doctype": "Additional Salary", "employee": employee, "salary_component": component, "amount": amount,
		"company": company, "currency": currency, "payroll_date": payroll_date, "is_recurring": 0,
		"overwrite_salary_structure_amount": 0, "ref_doctype": "Employee Penalty", "ref_docname": penalty,
	}


def ack_problem(docstatus, employee, my_employee, acknowledged):
	"""None when the employee may acknowledge. A draft or cancelled penalty is invisible to him, so it reads as 'not_yours'."""
	if not my_employee or employee != my_employee or docstatus != 1:
		return "not_yours"
	if acknowledged:
		return "already"
	return None
