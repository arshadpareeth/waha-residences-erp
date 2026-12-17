# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _

from waha.dashboard import building_chart


@frappe.whitelist()
def get(chart_name=None, chart=None, no_cache=None, filters=None, from_date=None, to_date=None,
		timespan=None, time_interval=None, heatmap_year=None):
	"""Rent collected vs expenses this month, per building."""
	return building_chart([(_("Collected"), "collected"), (_("Expenses"), "expenses")])
