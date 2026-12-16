"""An Additional Salary made by a penalty is cancelled only by cancelling the penalty,
so the penalty can never stay submitted while its deduction is gone."""
import frappe
from frappe import _


def additional_salary_before_cancel(doc, method=None):
	if doc.get("ref_doctype") != "Employee Penalty" or not doc.get("ref_docname") or doc.flags.get("from_penalty"):
		return
	if frappe.db.get_value("Employee Penalty", doc.ref_docname, "docstatus") == 1:
		frappe.throw(_("This deduction belongs to penalty {0}. Cancel the penalty instead.").format(doc.ref_docname))
