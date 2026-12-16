"""Turns HRMS get_leave_details() output into table rows for the employee page (pure)."""


def _n(value):
	try:
		return float(value or 0)
	except (TypeError, ValueError):
		return 0.0


def balance_rows(details):
	allocation = (details or {}).get("leave_allocation") or {}
	rows = []
	for leave_type in sorted(allocation):
		d = allocation[leave_type]
		if not isinstance(d, dict):
			continue
		rows.append({
			"leave_type": leave_type, "total": _n(d.get("total_leaves")), "taken": _n(d.get("leaves_taken")),
			"pending": _n(d.get("leaves_pending_approval")), "remaining": _n(d.get("remaining_leaves")),
		})
	return rows
