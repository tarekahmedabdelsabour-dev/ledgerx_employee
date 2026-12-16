import frappe
from frappe import _
from frappe.model.document import Document

from ledgerx_employee.engine.penalty import PROBLEM_TEXT


class EmployeePenaltyType(Document):
	def validate(self):
		if not self.deducts:
			self.salary_component = None
			return
		c = frappe.db.get_value("Salary Component", self.salary_component, ["type", "variable_based_on_taxable_salary"], as_dict=True)
		if not c or c.type != "Deduction":
			frappe.throw(_(PROBLEM_TEXT["component_not_deduction"]))
		if c.variable_based_on_taxable_salary:
			frappe.throw(_(PROBLEM_TEXT["component_tax_based"]))
