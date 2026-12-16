import frappe

from ledgerx_employee.engine.access import STAFF_ROLES

MODULE = "Employee Portal"


def check_app_permission():
	if frappe.session.user == "Administrator":
		return True
	return bool(set(frappe.get_roles()) & set(STAFF_ROLES))


def ensure_modules():
	if not frappe.db.exists("Module Def", MODULE):
		frappe.get_doc({"doctype": "Module Def", "module_name": MODULE, "app_name": "ledgerx_employee"}).insert(ignore_permissions=True)


def _run(fn):
	"""One failing step must never abort install/migrate: log it and continue."""
	try:
		fn()
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title=f"ledgerx_employee install step failed: {getattr(fn, '__name__', fn)}")


# Nothing is seeded: no penalty types, amounts or rules. HR types them.
STEPS = [ensure_modules]


def after_install():
	for s in STEPS:
		_run(s)


def after_migrate():
	for s in STEPS:
		_run(s)
