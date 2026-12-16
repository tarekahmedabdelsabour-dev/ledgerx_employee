from ledgerx_employee import __version__ as app_version  # noqa: F401

app_name = "ledgerx_employee"
app_title = "LedgerX Employee Portal"
app_publisher = "LedgerX"
app_description = "Employee self-service on top of HRMS: leave balance, penalties, and HR control over what each employee may request"
app_email = "hello@ledgerx.local"
app_license = "mit"

required_apps = ["erpnext", "hrms"]

add_to_apps_screen = [
	{
		"name": "ledgerx_employee",
		"logo": "/assets/ledgerx/images/apps/employee.svg",
		"title": "Employee Portal",
		"route": "/desk/employee-portal",
		"has_permission": "ledgerx_employee.install.check_app_permission",
	}
]

after_install = "ledgerx_employee.install.after_install"
after_migrate = "ledgerx_employee.install.after_migrate"

app_include_icons = ["/assets/ledgerx_employee/icons/module-icons.svg"]

permission_query_conditions = {"Employee Penalty": "ledgerx_employee.permissions.penalty_query"}
has_permission = {"Employee Penalty": "ledgerx_employee.permissions.penalty_has_permission"}

# HR decides what an employee may create for himself. Only an employee acting on his own record is checked.
doc_events = {
	"Leave Application": {"before_insert": "ledgerx_employee.gate.leave"},
	"Employee Advance": {"before_insert": "ledgerx_employee.gate.advance"},
	"Employee Checkin": {"before_insert": "ledgerx_employee.gate.checkin"},
	"Attendance Request": {"before_insert": "ledgerx_employee.gate.attendance_request"},
	"Additional Salary": {"before_cancel": "ledgerx_employee.guard.additional_salary_before_cancel"},
}
