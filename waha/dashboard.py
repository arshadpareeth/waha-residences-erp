# Values for the "Custom" number cards and the dashboard charts.
#
# Everything goes through frappe.get_list (or the Building Performance report, which
# uses it too), so a manager's dashboard only counts their own buildings and the
# owner's dashboard counts all nine. No figure is hardcoded (business rule 5).

import frappe
from frappe.utils import flt

from waha.waha.report.building_performance.building_performance import execute as building_performance


def aggregate(doctype, function, field, filters=None):
	"""COUNT/SUM over the records the current user is allowed to see."""
	result = frappe.get_list(doctype, filters=filters, fields=[{function: field, "as": "value"}])
	return flt(result[0].value) if result else 0


@frappe.whitelist()
def occupancy_rate(filters=None):
	total = aggregate("Room", "COUNT", "*")
	occupied = aggregate("Room", "COUNT", "*", {"status": "Occupied"})
	return {
		"value": flt(occupied * 100 / total, 1) if total else 0,
		"fieldtype": "Percent",
		"route": ["query-report", "Building Performance"],
	}


@frappe.whitelist()
def profit_this_month(filters=None):
	"""Estimated operating profit: rent collected this month minus expenses this month."""
	collected = aggregate("Rent Payment", "SUM", "amount_paid", {"payment_date": ["Timespan", "this month"]})
	expenses = aggregate("Expense", "SUM", "amount", {"expense_date": ["Timespan", "this month"]})
	return {
		"value": collected - expenses,
		"fieldtype": "Currency",
		"route": ["query-report", "Building Performance"],
	}


def building_chart(datasets):
	"""Chart data per building, taken from the Building Performance report (one source of truth)."""
	_columns, data, *_rest = building_performance({})
	return {
		"labels": [row["building"] for row in data],
		"datasets": [{"name": label, "values": [row[field] for row in data]} for label, field in datasets],
	}
