"""Everything the /my-hr page shows, read with the logged-in employee's own record."""
import frappe
from frappe.utils import getdate

from ledgerx_employee.engine.balance import balance_rows
from ledgerx_employee.gate import LABELS, access_map

RTL_LANGUAGES = ("ar", "he", "fa", "ur")


def _leave_balance(employee):
	try:
		from hrms.hr.doctype.leave_application.leave_application import get_leave_details

		return balance_rows(get_leave_details(employee, getdate())), False
	except Exception:
		frappe.log_error(title="ledgerx_employee leave balance failed")
		return [], True


def page_data(user):
	lang = (frappe.local.lang or "en")[:2]
	data = {"direction": "rtl" if lang in RTL_LANGUAGES else "ltr", "employee": None}
	employee = frappe.db.get_value("Employee", {"user_id": user, "status": "Active"}, ["name", "employee_name"], as_dict=True)
	if not employee:
		return data
	balance, balance_failed = _leave_balance(employee.name)
	access = access_map(employee.name)
	penalties = frappe.get_all(
		"Employee Penalty", filters={"employee": employee.name, "docstatus": 1},
		fields=["name", "penalty_date", "penalty_type", "reason", "deducts", "amount", "payroll_date", "acknowledged"],
		order_by="penalty_date desc, creation desc", limit_page_length=50,
	)
	data.update({
		"employee": employee, "balance": balance, "balance_failed": balance_failed, "penalties": penalties,
		"actions": [{"key": k, "label": LABELS[k], "allowed": access[k]} for k in LABELS],
	})
	return data
