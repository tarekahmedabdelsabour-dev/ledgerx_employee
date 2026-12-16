"""HR's control over what an employee may create for himself.

Runs on before_insert of the four HRMS documents. It only looks at an ordinary employee acting on his own
record; HR staff, other users and background jobs are never limited. If the check itself fails
(a database error, say) it lets the action through and logs the error: HR's switch must never lock people out by accident."""
import frappe
from frappe import _

from ledgerx_employee.engine.access import ACTIONS, acts_on_own_record, resolve

SETTINGS = "Employee Portal Settings"
OVERRIDE = "Employee Access Override"

LABELS = {
	"leave": "Request Leave",
	"advance": "Request an Advance",
	"checkin": "Check In and Out",
	"attendance_request": "Request Attendance",
}



def allowed(employee, action):
	stored = frappe.db.get_singles_dict(SETTINGS) or {}
	found = {a: stored.get(f"allow_{a}") for a in ACTIONS}
	override = frappe.db.get_value(OVERRIDE, employee, list(ACTIONS), as_dict=True) if employee else None
	return resolve(action, found, override)


def access_map(employee):
	return {a: allowed(employee, a) for a in ACTIONS}


def blocked_message(action):
	text = _("HR has not allowed you to do this yourself ({0}). Please contact HR.").format(_(LABELS[action]))
	note = (frappe.db.get_single_value(SETTINGS, "blocked_note") or "").strip()
	return f"{text} {note}" if note else text


def check(doc, action):
	try:
		user = frappe.session.user
		if user in ("Administrator", "Guest") or not doc.get("employee"):
			return
		employee_user = frappe.db.get_value("Employee", doc.employee, "user_id")
		if not acts_on_own_record(user, employee_user, frappe.get_roles(user)):
			return
		ok = allowed(doc.employee, action)
	except Exception:
		frappe.log_error(title=f"ledgerx_employee access check failed (allowed): {action}")
		return
	if not ok:
		frappe.throw(blocked_message(action), exc=frappe.PermissionError, title=_("Not allowed"))


def leave(doc, method=None):
	check(doc, "leave")


def advance(doc, method=None):
	check(doc, "advance")


def checkin(doc, method=None):
	check(doc, "checkin")


def attendance_request(doc, method=None):
	check(doc, "attendance_request")
