// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

// For submittable DocTypes Frappe shows "Submitted" by default.
// Show the business status (Active / Expired / Terminated) instead.
frappe.listview_settings["Rental Agreement"] = {
	add_fields: ["status"],
	get_indicator(doc) {
		if (doc.docstatus === 0) return [__("Draft"), "red", "docstatus,=,0"];
		if (doc.docstatus === 2) return [__("Cancelled"), "gray", "docstatus,=,2"];

		const colors = { Active: "green", Expired: "orange", Terminated: "gray" };
		return [__(doc.status), colors[doc.status], "status,=," + doc.status];
	},
};
