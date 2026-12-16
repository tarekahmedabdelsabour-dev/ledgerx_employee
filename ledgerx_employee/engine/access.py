"""Which self-service actions an employee may take. Pure: no frappe import, so it is unit-tested directly.

Nothing here decides policy: HR sets the global defaults and the per-employee overrides.
A missing setting means "allowed", so installing the app changes nothing until HR blocks something."""

ACTIONS = ("leave", "advance", "checkin", "attendance_request")
CHOICES = ("Default", "Allow", "Block")
STAFF_ROLES = ("HR User", "HR Manager", "System Manager")


def resolve(action, defaults, override):
	"""defaults: {action: truthy} from the settings page; override: {action: "Default"|"Allow"|"Block"} or None."""
	if action not in ACTIONS:
		raise ValueError(f"unknown action: {action}")
	choice = ((override or {}).get(action) or "Default")
	if choice not in CHOICES:
		raise ValueError(f"unknown choice: {choice}")
	if choice == "Allow":
		return True
	if choice == "Block":
		return False
	value = (defaults or {}).get(action)
	return True if value in (None, "") else bool(int(value))


def acts_on_own_record(session_user, employee_user, roles):
	"""True only for an ordinary employee creating a record for himself."""
	if not session_user or session_user in ("Administrator", "Guest"):
		return False
	if not employee_user or employee_user != session_user:
		return False
	return not (set(roles or ()) & set(STAFF_ROLES))
