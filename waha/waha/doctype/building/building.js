// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.ui.form.on("Building", {
	refresh(frm) {
		if (frm.is_new()) return;

		// Key figures of this building at the top of the form (this month for money).
		frappe.xcall("waha.waha.doctype.building.building.get_building_summary", { building: frm.doc.name })
			.then((s) => {
				if (!s || !s.building) return;
				const money = (v) => format_currency(v, frappe.defaults.get_default("currency"), 0);
				frm.dashboard.add_indicator(__("Occupancy {0}%", [s.occupancy]), s.occupancy < 70 ? "red" : "green");
				frm.dashboard.add_indicator(__("Occupied {0}", [s.occupied]), "blue");
				frm.dashboard.add_indicator(__("Vacant {0}", [s.available]), "orange");
				frm.dashboard.add_indicator(__("Under Maintenance {0}", [s.under_maintenance]), "red");
				frm.dashboard.add_indicator(__("Overdue {0}", [money(s.outstanding)]), "red");
				frm.dashboard.add_indicator(__("Collected This Month {0}", [money(s.collected)]), "green");
				frm.dashboard.add_indicator(__("Expenses This Month {0}", [money(s.expenses)]), "orange");
			});

		// Quick drill-downs for managers working through hundreds of rooms.
		const go = (doctype, filters) => frappe.set_route("List", doctype, { building: frm.doc.name, ...filters });
		frm.add_custom_button(__("Vacant Rooms"), () => go("Room", { status: "Available" }), __("View"));
		frm.add_custom_button(__("All Rooms"), () => go("Room", {}), __("View"));
		frm.add_custom_button(__("Overdue Payments"), () => go("Rent Payment", { status: "Overdue" }), __("View"));
		frm.add_custom_button(__("Open Maintenance"), () =>
			frappe.set_route("query-report", "Open Maintenance", { building: frm.doc.name }), __("View"));
		frm.add_custom_button(__("Building Performance"), () =>
			frappe.set_route("query-report", "Building Performance", { building: frm.doc.name }), __("View"));
	},
});
