// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Maintenance Request", {
	setup(frm) {
		// Only show rooms of the selected building.
		frm.set_query("room", () => ({ filters: { building: frm.doc.building } }));
	},

	building(frm) {
		// A room from the previous building is no longer valid.
		frm.set_value("room", null);
	},
});
