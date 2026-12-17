// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.listview_settings["Room"] = {
	get_indicator(doc) {
		const colors = { Available: "green", Occupied: "blue", Reserved: "orange", "Under Maintenance": "red" };
		return [__(doc.status), colors[doc.status], "status,=," + doc.status];
	},
};
