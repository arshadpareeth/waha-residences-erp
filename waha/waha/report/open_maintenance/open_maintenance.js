// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.query_reports["Open Maintenance"] = {
	filters: [
		{
			fieldname: "building",
			label: __("Building"),
			fieldtype: "Link",
			options: "Building",
		},
		{
			fieldname: "priority",
			label: __("Priority"),
			fieldtype: "Select",
			options: "\nUrgent\nHigh\nMedium\nLow",
		},
	],

	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "priority" && data) {
			const color = { Urgent: "red", High: "orange" }[data.priority];
			if (color) value = `<span style="color: var(--${color}-600); font-weight: 600">${value}</span>`;
		}
		return value;
	},
};
