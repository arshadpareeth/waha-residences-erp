// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Occupancy by Building"] = {
	method: "waha.waha.dashboard_chart_source.occupancy_by_building.occupancy_by_building.get",
	filters: [],
};
