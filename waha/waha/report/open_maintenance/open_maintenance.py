# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import date_diff, flt, today

PRIORITY_ORDER = {"Urgent": 0, "High": 1, "Medium": 2, "Low": 3}


def execute(filters=None):
	filters = frappe._dict(filters or {})
	conditions = {"status": ["in", ["Open", "In Progress"]]}
	for field in ("building", "priority"):
		if filters.get(field):
			conditions[field] = filters.get(field)

	# get_list applies permissions: managers only see their own buildings.
	rows = frappe.get_list(
		"Maintenance Request",
		filters=conditions,
		fields=["name", "building", "room", "description", "priority", "status", "assigned_to",
			"created_on", "estimated_cost", "room_unavailable"],
		limit_page_length=0,
	)
	for r in rows:
		r.age_days = date_diff(today(), r.created_on)

	# Most urgent first, then the oldest.
	rows.sort(key=lambda r: (PRIORITY_ORDER.get(r.priority, 9), -r.age_days))
	return get_columns(), rows, None, None, get_summary(rows)


def get_columns():
	return [
		{"fieldname": "name", "label": _("Request"), "fieldtype": "Link", "options": "Maintenance Request", "width": 130},
		{"fieldname": "priority", "label": _("Priority"), "fieldtype": "Data", "width": 85},
		{"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 95},
		{"fieldname": "building", "label": _("Building"), "fieldtype": "Link", "options": "Building", "width": 80},
		{"fieldname": "room", "label": _("Room"), "fieldtype": "Link", "options": "Room", "width": 100},
		{"fieldname": "description", "label": _("Description"), "fieldtype": "Data", "width": 220},
		{"fieldname": "assigned_to", "label": _("Assigned To"), "fieldtype": "Data", "width": 150},
		{"fieldname": "created_on", "label": _("Created On"), "fieldtype": "Date", "width": 100},
		{"fieldname": "age_days", "label": _("Age (Days)"), "fieldtype": "Int", "width": 90},
		{"fieldname": "room_unavailable", "label": _("Room Out of Use"), "fieldtype": "Check", "width": 110},
		{"fieldname": "estimated_cost", "label": _("Estimated Cost"), "fieldtype": "Currency", "width": 120},
	]


def get_summary(rows):
	return [
		{"label": _("Open Requests"), "value": len(rows), "datatype": "Int", "indicator": "Blue"},
		{"label": _("Urgent / High"), "value": len([r for r in rows if r.priority in ("Urgent", "High")]),
			"datatype": "Int", "indicator": "Red"},
		{"label": _("Rooms Out of Use"), "value": len([r for r in rows if r.room_unavailable]), "datatype": "Int", "indicator": "Orange"},
		{"label": _("Estimated Cost"), "value": sum(flt(r.estimated_cost) for r in rows), "datatype": "Currency", "indicator": "Orange"},
	]
