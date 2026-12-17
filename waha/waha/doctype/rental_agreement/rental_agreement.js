// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Rental Agreement", {
	setup(frm) {
		// Only offer rooms that can be rented right now.
		frm.set_query("room", () => ({
			filters: { status: ["in", ["Available", "Reserved"]] },
		}));
	},

	refresh(frm) {
		if (frm.doc.docstatus !== 1 || frm.doc.status === "Terminated") return;

		frm.add_custom_button(__("Renew"), () => {
			// New draft agreement for the same tenant and room, starting the day after this one ends.
			const start = frappe.datetime.add_days(frm.doc.end_date, 1);
			frappe.new_doc("Rental Agreement", {
				tenant: frm.doc.tenant,
				room: frm.doc.room,
				renewed_from: frm.doc.name,
				start_date: start,
				end_date: frappe.datetime.add_days(frappe.datetime.add_months(start, 12), -1),
				monthly_rent: frm.doc.monthly_rent,
				payment_frequency: frm.doc.payment_frequency,
				security_deposit: frm.doc.security_deposit,
			});
		});

		frm.add_custom_button(__("Checkout"), () => {
			frappe.confirm(
				__("Check out the tenant, remove future unpaid instalments and make the room Available?"),
				() => frm.call("checkout").then(() => frm.reload_doc())
			);
		});
	},
});
