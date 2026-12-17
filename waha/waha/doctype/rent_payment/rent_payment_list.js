// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.listview_settings["Rent Payment"] = {
	get_indicator(doc) {
		const colors = { Paid: "green", "Partly Paid": "orange", Unpaid: "yellow", Overdue: "red" };
		return [__(doc.status), colors[doc.status], "status,=," + doc.status];
	},
};
