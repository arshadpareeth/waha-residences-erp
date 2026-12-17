// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Rent Payment", {
	setup(frm) {
		// Payments can only be recorded against submitted, active agreements.
		frm.set_query("rental_agreement", () => ({
			filters: { docstatus: 1, status: "Active" },
		}));
	},

	refresh(frm) {
		if (frm.is_new() || frm.doc.status === "Paid") return;

		// One click for the most common case: the tenant pays the full instalment today.
		frm.add_custom_button(__("Mark as Fully Paid"), () => {
			frm.set_value({ amount_paid: frm.doc.amount_due, payment_date: frappe.datetime.get_today() })
				.then(() => frm.save());
		}).addClass("btn-primary");
	},
});
