import frappe
from frappe import _
from frappe.utils import now_datetime

from ledgerx_employee.engine.penalty import ack_problem


def my_employee(user=None):
	return frappe.db.get_value("Employee", {"user_id": user or frappe.session.user, "status": "Active"}, "name")


@frappe.whitelist(methods=["POST"])
def acknowledge_penalty(name):
	"""The employee confirms he has seen a penalty. Changes nothing else."""
	if frappe.session.user == "Guest":
		frappe.throw(_("Please log in."), frappe.PermissionError)
	row = frappe.db.get_value("Employee Penalty", name, ["employee", "docstatus", "acknowledged"], as_dict=True, for_update=True)
	if not row:
		frappe.throw(_("This penalty is not yours."), frappe.PermissionError)
	problem = ack_problem(row.docstatus, row.employee, my_employee(), row.acknowledged)
	if problem == "not_yours":
		frappe.throw(_("This penalty is not yours."), frappe.PermissionError)
	if problem == "already":
		return {"ok": True, "already": True}
	frappe.db.set_value("Employee Penalty", name, {"acknowledged": 1, "acknowledged_on": now_datetime()}, update_modified=False)
	return {"ok": True}
