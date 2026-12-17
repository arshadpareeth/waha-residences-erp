// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Expense", {
	setup(frm) {
		// Only show rooms and maintenance requests of the selected building.
		frm.set_query("room", () => ({ filters: { building: frm.doc.building } }));
		frm.set_query("maintenance_request", () => ({ filters: { building: frm.doc.building } }));
	},

	building(frm) {
		// Values from the previous building are no longer valid.
		frm.set_value("room", null);
		frm.set_value("maintenance_request", null);
	},
});
