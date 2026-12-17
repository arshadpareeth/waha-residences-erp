// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Rent Payment", {
	setup(frm) {
		// Payments can only be recorded against submitted, active agreements.
		frm.set_query("rental_agreement", () => ({
			filters: { docstatus: 1, status: "Active" },
		}));
	},
});
