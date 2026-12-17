// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Rental Agreement", {
	setup(frm) {
		// Only offer rooms that can be rented right now.
		// A renewal keeps its (Occupied) room, so no filter there.
		frm.set_query("room", () =>
			frm.doc.renewed_from ? {} : { filters: { status: ["in", ["Available", "Reserved"]] } }
		);
	},

	refresh(frm) {
		if (frm.doc.docstatus !== 1 || frm.doc.status === "Terminated") return;

		frm.add_custom_button(__("Renew"), () => {
			// Server builds the new draft (see make_renewal in rental_agreement.py).
			frappe.model.open_mapped_doc({
				method: "waha.waha.doctype.rental_agreement.rental_agreement.make_renewal",
				frm: frm,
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
