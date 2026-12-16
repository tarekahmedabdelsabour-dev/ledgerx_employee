"""Field specs for every Employee Portal DocType. See gen.py."""


def F(fieldname, ftype, label, **o):
	return ("F", fieldname, ftype, label, o)


def S(label="", **o):
	return ("S", label, o)


def C(**o):
	return ("C", o)


DOCTYPES = []
EXTRA_STRINGS = []

CHOICE = "Default\nAllow\nBlock"

DOCTYPES.append(dict(
	name="Employee Penalty Type", autoname="field:type_name", title_field="type_name", icon="fa fa-gavel",
	search_fields="type_name", perms="master",
	fields=[
		F("type_name", "Data", "Penalty Type", reqd=1, unique=1, in_list_view=1),
		F("deducts", "Check", "Deducts From Salary", in_list_view=1, description="Off = a warning only, with no money taken."),
		F("salary_component", "Link", "Salary Component", options="Salary Component", depends_on="deducts", mandatory_depends_on="deducts",
		  description="A deduction-type salary component. The penalty is taken from the salary through it."),
		F("enabled", "Check", "Enabled", default="1", in_list_view=1),
		F("description", "Small Text", "Description"),
	],
))

DOCTYPES.append(dict(
	name="Employee Penalty", autoname="format:EP-{YYYY}-{#####}", title_field="employee_name", icon="fa fa-exclamation-triangle",
	search_fields="employee,employee_name,penalty_type", perms="penalty", submittable=True,
	fields=[
		F("employee", "Link", "Employee", options="Employee", reqd=1, in_list_view=1, in_standard_filter=1),
		F("employee_name", "Data", "Employee Name", fetch_from="employee.employee_name", read_only=1, in_list_view=1),
		F("company", "Link", "Company", options="Company", fetch_from="employee.company", read_only=1),
		C(),
		F("penalty_type", "Link", "Penalty Type", options="Employee Penalty Type", reqd=1, in_list_view=1, in_standard_filter=1),
		F("deducts", "Check", "Deducts From Salary", fetch_from="penalty_type.deducts", read_only=1),
		F("penalty_date", "Date", "Penalty Date", reqd=1, default="Today", in_list_view=1),
		S("Details", name="details_section"),
		F("reason", "Small Text", "Reason", reqd=1),
		S("Deduction", name="deduction_section", depends_on="deducts"),
		F("amount", "Currency", "Amount", depends_on="deducts", in_list_view=1, description="Type the amount to deduct. Nothing is calculated for you."),
		F("deduction_days", "Float", "Days (for information)", depends_on="deducts", description="For your own record only. It does not change the amount."),
		C(),
		F("payroll_date", "Date", "Payroll Date", depends_on="deducts", description="The payroll date the deduction is taken in."),
		F("additional_salary", "Link", "Additional Salary", options="Additional Salary", read_only=1, no_copy=1),
		S("Employee Acknowledgement", name="ack_section"),
		F("acknowledged", "Check", "Employee Acknowledged", read_only=1, no_copy=1),
		F("acknowledged_on", "Datetime", "Acknowledged On", read_only=1, no_copy=1),
		F("amended_from", "Link", "Amended From", options="Employee Penalty", read_only=1, hidden=1, no_copy=1, print_hide=1),
	],
))

DOCTYPES.append(dict(
	name="Employee Access Override", autoname="field:employee", title_field="employee_name", icon="fa fa-lock",
	search_fields="employee,employee_name", perms="override",
	fields=[
		F("employee", "Link", "Employee", options="Employee", reqd=1, unique=1, in_list_view=1),
		F("employee_name", "Data", "Employee Name", fetch_from="employee.employee_name", read_only=1, in_list_view=1),
		S("What This Employee May Do", name="choices_section", description="Default follows the portal settings. Allow or Block overrides them for this employee only."),
		F("leave", "Select", "Request Leave", options=CHOICE, default="Default", in_list_view=1),
		F("advance", "Select", "Request an Advance", options=CHOICE, default="Default", in_list_view=1),
		C(),
		F("checkin", "Select", "Check In and Out", options=CHOICE, default="Default", in_list_view=1),
		F("attendance_request", "Select", "Request Attendance", options=CHOICE, default="Default", in_list_view=1),
		S("", name="notes_section"),
		F("notes", "Small Text", "Notes"),
	],
))

DOCTYPES.append(dict(
	name="Employee Portal Settings", single=True, perms="settings", icon="fa fa-cog",
	fields=[
		S("What Employees May Do By Default", name="defaults_section",
		  description="Applies to every employee who has no override. HR staff are never limited."),
		F("allow_leave", "Check", "Request Leave", default="1"),
		F("allow_advance", "Check", "Request an Advance", default="1"),
		C(),
		F("allow_checkin", "Check", "Check In and Out", default="1"),
		F("allow_attendance_request", "Check", "Request Attendance", default="1"),
		S("Message", name="message_section"),
		F("blocked_note", "Data", "Extra Line For a Blocked Action", description="Shown after the standard message, for example the HR phone number."),
	],
))

EXTRA_STRINGS += [
	"My HR", "Employee Portal",
]
