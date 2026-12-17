// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.query_reports["Expiring Agreements"] = {
	filters: [
		{
			fieldname: "within_days",
			label: __("Ending Within (Days)"),
			fieldtype: "Select",
			options: "30\n60\n90",
			default: "30",
		},
		{
			fieldname: "building",
			label: __("Building"),
			fieldtype: "Link",
			options: "Building",
		},
		{
			fieldname: "include_expired",
			label: __("Include Expired, Not Checked Out"),
			fieldtype: "Check",
			default: 1,
		},
	],

	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "days_left" && data) {
			const color = data.days_left < 0 ? "red" : data.days_left <= 14 ? "orange" : null;
			if (color) value = `<span style="color: var(--${color}-600); font-weight: 600">${value}</span>`;
		}
		return value;
	},
};
