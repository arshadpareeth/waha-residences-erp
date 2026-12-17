// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Room", {
	refresh(frm) {
		if (frm.is_new()) return;

		// Show who lives here now.
		frappe.db
			.get_value("Rental Agreement", { room: frm.doc.name, docstatus: 1, status: "Active" },
				["name", "tenant_name", "end_date"])
			.then(({ message: a }) => {
				if (a && a.name) {
					frm.dashboard.set_headline(
						__("Tenant: {0} until {1}", [
							`<a href="/app/rental-agreement/${a.name}">${a.tenant_name}</a>`,
							frappe.datetime.str_to_user(a.end_date),
						])
					);
				}
			});

		if (["Available", "Reserved"].includes(frm.doc.status)) {
			frm.add_custom_button(__("Create Agreement"), () => {
				frappe.new_doc("Rental Agreement", { room: frm.doc.name });
			}).addClass("btn-primary");
		}
	},
});
