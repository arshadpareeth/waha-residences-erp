// Copyright (c) 2026, Muhammed Arshad P P and contributors
// For license information, please see license.txt

frappe.provide("frappe.dashboards.chart_sources");

frappe.dashboards.chart_sources["Income vs Expenses by Building"] = {
	method: "waha.waha.dashboard_chart_source.income_vs_expenses_by_building.income_vs_expenses_by_building.get",
	filters: [],
};
