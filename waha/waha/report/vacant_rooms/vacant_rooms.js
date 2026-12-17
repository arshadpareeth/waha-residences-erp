// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.query_reports["Vacant Rooms"] = {
	filters: [
		{
			fieldname: "building",
			label: __("Building"),
			fieldtype: "Link",
			options: "Building",
		},
		{
			fieldname: "room_type",
			label: __("Room Type"),
			fieldtype: "Select",
			options: "\nStudio\n1 BHK\n2 BHK\n3 BHK",
		},
		{
			fieldname: "include_reserved",
			label: __("Include Reserved"),
			fieldtype: "Check",
		},
	],
};
