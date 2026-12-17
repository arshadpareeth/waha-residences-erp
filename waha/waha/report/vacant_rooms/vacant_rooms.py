# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt


def execute(filters=None):
	filters = frappe._dict(filters or {})
	statuses = ["Available", "Reserved"] if filters.include_reserved else ["Available"]
	conditions = {"status": ["in", statuses]}
	for field in ("building", "room_type"):
		if filters.get(field):
			conditions[field] = filters.get(field)

	# get_list applies permissions: managers only see their own buildings.
	rows = frappe.get_list(
		"Room",
		filters=conditions,
		fields=["name", "building", "floor", "room_type", "monthly_rent", "status"],
		order_by="building asc, floor asc, room_number asc",
		limit_page_length=0,
	)
	return get_columns(), rows, None, get_chart(rows), get_summary(rows)


def get_columns():
	return [
		{"fieldname": "name", "label": _("Room"), "fieldtype": "Link", "options": "Room", "width": 110},
		{"fieldname": "building", "label": _("Building"), "fieldtype": "Link", "options": "Building", "width": 90},
		{"fieldname": "floor", "label": _("Floor"), "fieldtype": "Int", "width": 70},
		{"fieldname": "room_type", "label": _("Type"), "fieldtype": "Data", "width": 90},
		{"fieldname": "monthly_rent", "label": _("Monthly Rent"), "fieldtype": "Currency", "width": 120},
		{"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 100},
	]


def get_chart(rows):
	by_type = {}
	for r in rows:
		by_type[r.room_type] = by_type.get(r.room_type, 0) + 1
	return {
		"data": {"labels": list(by_type), "datasets": [{"name": _("Vacant Rooms"), "values": list(by_type.values())}]},
		"type": "bar",
	}


def get_summary(rows):
	return [
		{"label": _("Vacant Rooms"), "value": len(rows), "datatype": "Int", "indicator": "Orange"},
		{"label": _("Rent Not Earned / Month"), "value": sum(flt(r.monthly_rent) for r in rows), "datatype": "Currency", "indicator": "Red"},
	]
