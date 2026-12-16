import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate

from ledgerx_employee.engine.penalty import PROBLEM_TEXT, problems, salary_payload

# Set by the app only (the Additional Salary it makes, the employee's acknowledgement), never typed or sent from a form or the API.
SYSTEM_FIELDS = ("additional_salary", "acknowledged", "acknowledged_on")


class EmployeePenalty(Document):
	def validate(self):
		self._protect_system_fields()
		if not self.employee or not self.penalty_type:
			return  # Frappe reports the missing value itself
		t = frappe.db.get_value("Employee Penalty Type", self.penalty_type, ["deducts", "salary_component", "enabled"], as_dict=True)
		if not t:
			frappe.throw(_("Penalty Type {0} does not exist.").format(self.penalty_type))
		if self.is_new() and not t.enabled:
			frappe.throw(_("Penalty Type {0} is disabled.").format(self.penalty_type))
		emp = frappe.db.get_value("Employee", self.employee, ["company", "date_of_joining", "relieving_date", "status"], as_dict=True)
		if not emp:
			frappe.throw(_("Employee {0} does not exist.").format(self.employee))
		self.company = emp.company
		self.deducts = 1 if t.deducts else 0
		if not self.deducts:
			self.amount = 0
			self.payroll_date = None
			self.deduction_days = 0
		component = frappe.db.get_value("Salary Component", t.salary_component, ["type", "variable_based_on_taxable_salary"], as_dict=True) if t.salary_component else None
		payroll_date = self.payroll_date and getdate(self.payroll_date)
		has_structure = True
		if self.deducts and payroll_date:
			has_structure = bool(frappe.db.exists("Salary Structure Assignment", {"employee": self.employee, "docstatus": 1, "from_date": ["<=", payroll_date]}))
		found = problems(
			deducts=bool(t.deducts), amount=self.amount, payroll_date=payroll_date,
			penalty_date=self.penalty_date and getdate(self.penalty_date), component_type=component and component.type,
			has_component=bool(t.salary_component), joining_date=emp.date_of_joining and getdate(emp.date_of_joining),
			employee_active=emp.status == "Active", has_structure=has_structure, relieving_date=emp.relieving_date and getdate(emp.relieving_date),
			component_tax_based=bool(component and component.variable_based_on_taxable_salary),
		)
		if found:
			frappe.throw("<br>".join(_(PROBLEM_TEXT[c]) for c in found))

	def _protect_system_fields(self):
		old = None if self.is_new() else self.get_doc_before_save()
		for f in SYSTEM_FIELDS:
			self.set(f, old.get(f) if old else None)

	def on_submit(self):
		if not self.deducts or not float(self.amount or 0):
			return
		t = frappe.db.get_value("Employee Penalty Type", self.penalty_type, "salary_component")
		currency = frappe.get_cached_value("Company", self.company, "default_currency")
		doc = frappe.get_doc(salary_payload(self.employee, t, self.amount, self.company, currency, self.payroll_date, self.name))
		doc.insert(ignore_permissions=True)
		doc.submit()
		self.db_set("additional_salary", doc.name)

	def on_cancel(self):
		if not self.additional_salary or frappe.db.get_value("Additional Salary", self.additional_salary, "docstatus") != 1:
			return
		try:
			doc = frappe.get_doc("Additional Salary", self.additional_salary)
			doc.flags.ignore_permissions = True
			doc.flags.from_penalty = True
			doc.cancel()
		except frappe.ValidationError:
			frappe.log_error(title="ledgerx_employee: cancelling the penalty deduction failed")
			frappe.throw(_("The salary deduction of this penalty could not be cancelled. If a salary slip already used it, cancel the salary slip first."))
