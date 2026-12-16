import ast
import csv
import glob
import json
import os
import re

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _src(*p):
	with open(os.path.join(PKG, *p), encoding="utf-8") as fh:
		return fh.read()


def _arabic():
	with open(os.path.join(PKG, "translations", "ar.csv"), encoding="utf-8", newline="") as fh:
		return {r[0] for r in csv.reader(fh) if len(r) >= 2 and r[1].strip()}


def _fn(name, file="api.py"):
	return next(n for n in ast.parse(_src(file)).body if isinstance(n, ast.FunctionDef) and n.name == name)


def test_every_doctype_string_has_arabic():
	ar, missing = _arabic(), set()
	for path in glob.glob(os.path.join(PKG, "employee_portal", "doctype", "*", "*.json")):
		doc = json.load(open(path, encoding="utf-8"))
		strings = {doc["name"]}
		for f in doc["fields"]:
			for k in ("label", "description"):
				if f.get(k):
					strings.add(f[k])
			if f["fieldtype"] == "Select":
				strings.update(o for o in (f.get("options") or "").split("\n") if o)
		missing |= {s for s in strings if s not in ar}
	assert not missing, sorted(missing)


def test_every_message_in_code_and_the_page_has_arabic():
	ar, missing = _arabic(), set()
	for path in glob.glob(os.path.join(PKG, "**", "*.py"), recursive=True):
		if "/tests/" in path:
			continue
		for node in ast.walk(ast.parse(open(path, encoding="utf-8").read())):
			if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "_" and node.args \
					and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
				if node.args[0].value not in ar:
					missing.add(node.args[0].value)
	for path in glob.glob(os.path.join(PKG, "**", "*.html"), recursive=True):
		text = open(path, encoding="utf-8").read()
		missing |= {m for m in re.findall(r'_\(\s*"([^"]+)"', text) + re.findall(r"_\(\s*'([^']+)'", text) if m not in ar}
	for path in glob.glob(os.path.join(PKG, "**", "*.js"), recursive=True):
		missing |= {m for m in re.findall(r'__\("([^"]+)"', open(path, encoding="utf-8").read()) if m not in ar}
	assert not missing, sorted(missing)


def test_translated_through_a_variable_strings_also_have_arabic():
	from ledgerx_employee.engine.penalty import PROBLEM_TEXT

	ar = _arabic()
	assert all(t in ar for t in PROBLEM_TEXT.values())
	labels = ast.literal_eval(re.search(r"LABELS = (\{.*?\})", _src("gate.py"), re.S).group(1))
	assert all(t in ar for t in labels.values()) and set(labels) == {"leave", "advance", "checkin", "attendance_request"}


def test_arabic_keeps_the_placeholders_of_the_english():
	with open(os.path.join(PKG, "translations", "ar.csv"), encoding="utf-8", newline="") as fh:
		for en, ar in csv.reader(fh):
			assert re.findall(r"\{\d+\}", en) == re.findall(r"\{\d+\}", ar), en


def test_the_only_write_endpoint_is_a_post_and_checks_whose_penalty_it_is():
	node = _fn("acknowledge_penalty")
	body = ast.unparse(node)
	assert "POST" in ast.unparse(node.decorator_list[0])
	assert "for_update=True" in body and "ack_problem(" in body and "my_employee()" in body
	assert "allow_guest" not in ast.unparse(node.decorator_list[0])


def test_the_acknowledgement_changes_only_its_own_two_fields():
	body = ast.unparse(_fn("acknowledge_penalty"))
	assert "{'acknowledged': 1, 'acknowledged_on': now_datetime()}" in body and "update_modified=False" in body


def test_system_fields_cannot_be_written_from_a_form_or_the_api():
	src = _src("employee_portal", "doctype", "employee_penalty", "employee_penalty.py")
	assert 'SYSTEM_FIELDS = ("additional_salary", "acknowledged", "acknowledged_on")' in src
	assert "self.set(f, old.get(f) if old else None)" in src and "self._protect_system_fields()" in src


def test_a_deduction_makes_and_submits_one_additional_salary_and_cancel_undoes_it():
	src = _src("employee_portal", "doctype", "employee_penalty", "employee_penalty.py")
	assert "doc.submit()" in src and 'self.db_set("additional_salary", doc.name)' in src and "doc.cancel()" in src
	assert "if not self.deducts or not float(self.amount or 0)" in src


def test_no_amount_percentage_or_tariff_is_hard_coded():
	for path in glob.glob(os.path.join(PKG, "**", "*.py"), recursive=True):
		if "/tests/" in path:
			continue
		for node in ast.walk(ast.parse(open(path, encoding="utf-8").read())):
			if isinstance(node, ast.Name) and re.search(r"(PRICE|RATE|PENALTY|FINE|TARIFF|DIVISOR|PERCENT)(_?AMOUNT|_?DAYS)?$", node.id) and node.id not in ("PENALTY",):
				raise AssertionError((path, node.id))


def test_the_gate_is_installed_on_the_four_hrms_documents_before_insert_only():
	hooks = _src("hooks.py")
	for dt, fn in (("Leave Application", "leave"), ("Employee Advance", "advance"), ("Employee Checkin", "checkin"), ("Attendance Request", "attendance_request")):
		assert f'"{dt}": {{"before_insert": "ledgerx_employee.gate.{fn}"}}' in hooks, dt


def test_the_gate_fails_open_and_throws_outside_its_try():
	src = _src("gate.py")
	check = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "check")
	tries = [n for n in ast.walk(check) if isinstance(n, ast.Try)]
	assert len(tries) == 1 and "log_error" in ast.unparse(tries[0])
	assert not any(isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "throw" for n in ast.walk(tries[0]))
	assert "frappe.throw(blocked_message(action)" in src


def test_an_employee_sees_only_his_own_submitted_penalties():
	src = _src("permissions.py")
	assert "docstatus = 1" in src and "frappe.db.escape(employee)" in src and '"1=0"' in src
	assert 'ptype not in (None, "read")' in src and "def penalty_has_permission(doc, user=None, ptype=None)" in src
	assert '"status": "Active"' in src
	hooks = _src("hooks.py")
	assert "ledgerx_employee.permissions.penalty_query" in hooks and "ledgerx_employee.permissions.penalty_has_permission" in hooks


def test_only_hr_roles_can_write_penalties_and_the_employee_can_only_read():
	for path in glob.glob(os.path.join(PKG, "employee_portal", "doctype", "*", "*.json")):
		doc = json.load(open(path, encoding="utf-8"))
		for p in doc.get("permissions", []):
			if p["role"] == "Employee":
				assert doc["name"] == "Employee Penalty", doc["name"]
				assert set(k for k, v in p.items() if v == 1) == {"read"}, p
			if p.get("write") or p.get("create") or p.get("submit"):
				assert p.get("read"), (doc["name"], p)
	pen = json.load(open(os.path.join(PKG, "employee_portal", "doctype", "employee_penalty", "employee_penalty.json"), encoding="utf-8"))
	by_role = {p["role"]: p for p in pen["permissions"]}
	assert pen["is_submittable"] == 1 and by_role["HR Manager"].get("submit") == 1 and not by_role["HR User"].get("submit")


def test_every_workspace_has_the_fields_frappe_16_needs_to_show_its_home_page():
	for path in glob.glob(os.path.join(PKG, "**", "workspace", "*", "*.json"), recursive=True):
		d = json.load(open(path, encoding="utf-8"))
		assert d.get("title") == d.get("label") == d.get("name"), path
		assert d.get("type") == "Workspace" and d.get("standard") == 1, path


def test_every_dashboard_block_has_its_card_or_chart_file_and_arabic_name():
	ar = _arabic()
	for path in glob.glob(os.path.join(PKG, "**", "workspace", "*", "*.json"), recursive=True):
		ws = json.load(open(path, encoding="utf-8"))
		module_dir = os.path.dirname(os.path.dirname(os.path.dirname(path)))
		kinds = {"number_card": ("number_card", "number_card_name", "Number Card"), "chart": ("dashboard_chart", "chart_name", "Dashboard Chart")}
		for b in json.loads(ws["content"]):
			if b["type"] not in kinds:
				continue
			folder, key, doctype = kinds[b["type"]]
			name = b["data"][key]
			slug = "".join(c.lower() if c.isalnum() else "_" for c in name).strip("_")
			doc = json.load(open(os.path.join(module_dir, folder, slug, slug + ".json"), encoding="utf-8"))
			assert doc["doctype"] == doctype and doc["name"] == name and doc["is_standard"] == 1 and doc["is_public"] == 1, name
			assert name in ar, name
			if doctype == "Dashboard Chart" and doc["chart_type"] == "Group By":
				assert doc["number_of_groups"] > 0, name


def test_every_sidebar_label_has_arabic():
	ar = _arabic()
	for path in glob.glob(os.path.join(PKG, "**", "sidebar", "*", "*.json"), recursive=True):
		for item in json.load(open(path, encoding="utf-8")).get("items", []):
			assert item["label"] == "Home" or item["label"] in ar, item["label"]


def test_the_page_escapes_every_value_that_comes_from_data():
	html = _src("www", "my-hr.html")
	for needle in ("employee.employee_name", "r.leave_type", "p.penalty_type", "p.reason", "p.name"):
		assert re.search(r"\{\{\s*" + re.escape(needle) + r"\s*\|\s*e\s*\}\}", html), needle


def test_every_page_controller_is_named_the_way_frappe_looks_for_it():
	"""Frappe turns the hyphens of a page name into underscores when it looks for the .py next to the .html,
	so my-hr.html needs my_hr.py. A hyphenated .py is never loaded and the page renders with no data."""
	www = os.path.join(PKG, "www")
	assert os.path.exists(os.path.join(www, "__init__.py"))
	for html in glob.glob(os.path.join(www, "*.html")):
		base = os.path.splitext(os.path.basename(html))[0]
		assert os.path.exists(os.path.join(www, base.replace("-", "_") + ".py")), base
	assert not [p for p in glob.glob(os.path.join(www, "*.py")) if "-" in os.path.basename(p)]


def test_the_page_needs_a_login_and_is_never_cached():
	src = _src("www", "my_hr.py")
	assert "no_cache = 1" in src and 'frappe.session.user == "Guest"' in src


def test_the_leave_balance_fails_soft():
	body = ast.unparse(_fn("_leave_balance", "portal.py"))
	assert "try" in body and "log_error" in body and "return ([], True)" in body


def test_required_apps_include_hrms_and_the_icon_is_registered():
	hooks = _src("hooks.py")
	assert 'required_apps = ["erpnext", "hrms"]' in hooks and "employee.svg" in hooks


def test_a_penalty_deduction_is_cancelled_only_through_the_penalty():
	assert '"Additional Salary": {"before_cancel": "ledgerx_employee.guard.additional_salary_before_cancel"}' in _src("hooks.py")
	guard = _src("guard.py")
	assert 'doc.flags.get("from_penalty")' in guard and "docstatus\") == 1" in guard
	assert "doc.flags.from_penalty = True" in _src("employee_portal", "doctype", "employee_penalty", "employee_penalty.py")


def test_hrms_requirements_are_checked_when_the_penalty_is_saved():
	src = _src("employee_portal", "doctype", "employee_penalty", "employee_penalty.py")
	for needle in ("Salary Structure Assignment", "relieving_date", "employee_active=", "variable_based_on_taxable_salary"):
		assert needle in src, needle
	assert "if not self.employee or not self.penalty_type:" in src and "if not emp:" in src
	assert '"overwrite_salary_structure_amount": 0' in ast.unparse(ast.parse(_src("engine", "penalty.py"))).replace("'", '"')


def test_version():
	assert 'version__ = "0.1.0"' in _src("__init__.py")
