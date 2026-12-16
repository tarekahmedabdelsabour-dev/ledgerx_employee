"""Writes the workspace, sidebar, dock and icon files for the Employee Portal tile (route /desk/employee-portal).
Run from the repo root: python3 tools/gen_desk.py"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "ledgerx_employee")
STAMP = "2026-12-16 07:00:00.000000"
APP, MODULE, TITLE = "ledgerx_employee", "Employee Portal", "Employee Portal"

# (label, link_to, link_type, icon, report_ref_doctype)
ITEMS = [
	("Employee Penalty", "Employee Penalty", "DocType", "alert-triangle", None),
	("Employee Penalty Type", "Employee Penalty Type", "DocType", "tag", None),
	("Employee Access Override", "Employee Access Override", "DocType", "lock", None),
	("Employee Portal Settings", "Employee Portal Settings", "DocType", "settings", None),
]


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dash  # noqa: E402

CARDS = [
	("Draft Penalties", "Employee Penalty", [("docstatus", "=", 0)]),
	("Active Penalties", "Employee Penalty", [("docstatus", "=", 1)]),
	("Penalties Not Acknowledged", "Employee Penalty", [("docstatus", "=", 1), ("acknowledged", "=", 0)]),
	("Employee Access Overrides", "Employee Access Override", []),
]
CHARTS = [
	{"name": "Penalties by Type", "doctype": "Employee Penalty", "kind": "group", "by": "penalty_type", "type": "Donut"},
	{"name": "Penalties per Month", "doctype": "Employee Penalty", "kind": "Count", "date": "penalty_date", "timespan": "Last Year", "interval": "Monthly", "type": "Bar"},
]


def dump(path, data):
	os.makedirs(os.path.dirname(path), exist_ok=True)
	with open(path, "w", encoding="utf-8") as fh:
		json.dump(data, fh, indent=1, ensure_ascii=False)
		fh.write("\n")


def shortcuts():
	out = []
	for label, link, kind, _icon, ref in ITEMS:
		s = {"label": label, "link_to": link, "type": kind}
		if kind == "DocType":
			s["doc_view"] = "List"
		else:
			s["report_ref_doctype"] = ref
		out.append(s)
	return out


content = [{"id": "ep_header", "type": "header", "data": {"text": '<span class="h4"><b>Employee Portal</b></span>', "col": 12}}]
dash_blocks, nc_rows, ch_rows = dash.build(os.path.join(PKG, "employee_portal"), MODULE, STAMP, "ep", CARDS, CHARTS)
content.extend(dash_blocks)
for i, (label, *_rest) in enumerate(ITEMS):
	content.append({"id": f"ep_sc_{i}", "type": "shortcut", "data": {"shortcut_name": label, "col": 3}})

dump(os.path.join(PKG, "employee_portal", "workspace", "employee_portal", "employee_portal.json"), {
	"charts": ch_rows, "content": json.dumps(content), "creation": STAMP, "custom_blocks": [], "docstatus": 0, "doctype": "Workspace",
	"for_user": "", "hide_custom": 1, "icon": "users", "idx": 1, "is_hidden": 0, "label": TITLE, "title": TITLE, "type": "Workspace", "standard": 1, "links": [],
	"modified": STAMP, "modified_by": "Administrator", "module": MODULE, "name": TITLE, "number_cards": nc_rows,
	"owner": "Administrator", "parent_page": "", "public": 1, "quick_lists": [], "roles": [], "sequence_id": 36.0,
	"shortcuts": shortcuts(),
})

items = [{"child": 0, "collapsible": 1, "doctype": "Sidebar Item", "icon": "house", "idx": 1, "indent": 0, "keep_closed": 0,
          "label": "Home", "link_to": TITLE, "link_type": "Workspace", "parentfield": "items", "parenttype": "Sidebar",
          "show_arrow": 0, "type": "Link"}]
for n, (label, link, kind, icon, _ref) in enumerate(ITEMS, start=2):
	items.append({"child": 0, "collapsible": 1, "doctype": "Sidebar Item", "icon": icon, "idx": n, "indent": 0, "keep_closed": 0,
	              "label": label, "link_to": link, "link_type": kind, "parentfield": "items", "parenttype": "Sidebar",
	              "show_arrow": 0, "type": "Link"})
dump(os.path.join(PKG, "sidebar", "employee_portal", "employee_portal.json"), {
	"app": APP, "doctype": "Sidebar", "header_icon": "users", "items": items, "module": MODULE, "name": TITLE,
	"standard": 1, "title": TITLE,
})

dump(os.path.join(PKG, "dock", APP, APP + ".json"), {
	"app": APP, "creation": STAMP, "docstatus": 0, "doctype": "Dock", "idx": 0,
	"items": [{"added": 0, "hidden": 0, "icon": "users-soft", "link_to": TITLE, "link_type": "Sidebar", "title": TITLE}],
	"modified": STAMP, "modified_by": "Administrator", "name": APP, "owner": "Administrator", "standard": 1,
})

os.makedirs(os.path.join(PKG, "public", "icons"), exist_ok=True)
with open(os.path.join(PKG, "public", "icons", "module-icons.svg"), "w", encoding="utf-8") as fh:
	fh.write('''<?xml version="1.0" encoding="UTF-8"?>
<svg id="ledgerx-employee-symbols" aria-hidden="true" style="display: none;" class="icon" xmlns="http://www.w3.org/2000/svg">
	<style>.lx-l{fill:var(--duotone-light,#cbd5e1);stroke:none}.lx-d{fill:none;stroke:var(--duotone-dark,#475569);stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}</style>
	<symbol id="icon-users-soft" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="18" rx="5" class="lx-l"/><circle cx="9" cy="9" r="3" class="lx-d"/><path d="M3.5 19c.6-3 2.8-4.5 5.5-4.5s4.9 1.5 5.5 4.5M16 6.5a3 3 0 010 5.5M17.5 14.7c1.9.6 3 2 3.4 4.3" class="lx-d"/></symbol>
</svg>
''')
