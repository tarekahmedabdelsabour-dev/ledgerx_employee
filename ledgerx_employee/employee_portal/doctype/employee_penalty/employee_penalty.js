frappe.ui.form.on("Employee Penalty", {
	setup(frm) {
		frm.set_query("penalty_type", () => ({ filters: { enabled: 1 } }));
	},
	penalty_type(frm) {
		// the type decides whether money is taken; the amount stays for HR to type
		if (!frm.doc.penalty_type) return;
		frappe.db.get_value("Employee Penalty Type", frm.doc.penalty_type, "deducts").then((r) => {
			frm.set_value("deducts", r.message && r.message.deducts ? 1 : 0);
		});
	},
});
