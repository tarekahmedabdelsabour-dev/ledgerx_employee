frappe.ui.form.on("Employee Penalty Type", {
	setup(frm) {
		frm.set_query("salary_component", () => ({ filters: { type: "Deduction" } }));
	},
});
