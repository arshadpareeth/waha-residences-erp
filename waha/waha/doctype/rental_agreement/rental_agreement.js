// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Rental Agreement", {
	setup(frm) {
		// Only offer rooms that can be rented right now.
		frm.set_query("room", () => ({ filters: { status: "Available" } }));
	},
});
