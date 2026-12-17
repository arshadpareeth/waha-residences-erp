// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.query_reports["Building Performance"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.month_start(),
			reqd: 1,
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.month_end(),
			reqd: 1,
		},
		{
			fieldname: "building",
			label: __("Building"),
			fieldtype: "Link",
			options: "Building",
		},
	],

	formatter(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (!data || !data.building) return value;

		// Highlight underperforming buildings.
		if (column.fieldname === "occupancy" && data.occupancy < 70) {
			value = `<span style="color: var(--red-600); font-weight: 600">${value}</span>`;
		}

		// Clicking a number opens the records behind it (drill-down).
		const b = encodeURIComponent(data.building);
		const drill_down = {
			occupied: `/app/room?building=${b}&status=Occupied`,
			available: `/app/room?building=${b}&status=Available`,
			under_maintenance: `/app/room?building=${b}&status=Under%20Maintenance`,
			expected_rent: `/app/rental-agreement?building=${b}&status=Active`,
			outstanding: `/app/rent-payment?building=${b}&status=Overdue`,
			overdue_count: `/app/rent-payment?building=${b}&status=Overdue`,
			expenses: `/app/expense?building=${b}`,
		};
		const link = drill_down[column.fieldname];
		return link ? `<a href="${link}">${value}</a>` : value;
	},
};
