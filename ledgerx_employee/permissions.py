import frappe

from ledgerx_employee.engine.access import STAFF_ROLES


def _staff(user):
	return user == "Administrator" or bool(set(frappe.get_roles(user)) & set(STAFF_ROLES))


def _employee_of(user):
	return frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, "name")


def penalty_query(user=None):
	"""HR sees every penalty. An employee sees only his own, and only once it is submitted (never a draft or a cancelled one)."""
	user = user or frappe.session.user
	if _staff(user):
		return ""
	employee = _employee_of(user)
	if not employee:
		return "1=0"
	return f"(`tabEmployee Penalty`.employee = {frappe.db.escape(employee)} and `tabEmployee Penalty`.docstatus = 1)"


def penalty_has_permission(doc, user=None, ptype=None):
	user = user or frappe.session.user
	if _staff(user):
		return True
	if ptype not in (None, "read"):
		return False
	employee = _employee_of(user)
	return bool(employee) and doc.employee == employee and doc.docstatus == 1
