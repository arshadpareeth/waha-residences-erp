// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.listview_settings["Maintenance Request"] = {
	get_indicator(doc) {
		const colors = { Open: "red", "In Progress": "orange", Completed: "green" };
		return [__(doc.status), colors[doc.status], "status,=," + doc.status];
	},
};
