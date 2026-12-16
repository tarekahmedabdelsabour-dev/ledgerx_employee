import frappe
from frappe import _

from ledgerx_employee.portal import page_data

no_cache = 1


def get_context(context):
	if frappe.session.user == "Guest":
		frappe.throw(_("Please log in to open your HR page."), frappe.PermissionError)
	context.update(page_data(frappe.session.user))
	context.title = _("My HR")
	context.no_breadcrumbs = 1
