# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import flt, get_first_day, get_last_day, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	from_date = filters.from_date or get_first_day(today())
	to_date = filters.to_date or get_last_day(today())

	# get_list applies permissions: a manager only gets the buildings assigned to them.
	buildings = frappe.get_list(
		"Building",
		filters={"name": filters.building} if filters.building else None,
		fields=["name", "building_name", "property_manager", "total_rooms"],
		order_by="name",
	)
	if not buildings:
		return get_columns(), []

	values = {"buildings": [b.name for b in buildings], "from_date": from_date, "to_date": to_date}

	# One grouped query per figure instead of one query per building.
	rooms = {}
	for building, status, count in frappe.db.sql(
		"""select building, status, count(*) from `tabRoom`
		where building in %(buildings)s group by building, status""",
		values,
	):
		rooms[(building, status)] = count

	expected = by_building(
		"""select building, sum(monthly_rent) from `tabRental Agreement`
		where docstatus = 1 and status = 'Active' and building in %(buildings)s group by building""",
		values,
	)
	collected = by_building(
		"""select building, sum(amount_paid) from `tabRent Payment`
		where payment_date between %(from_date)s and %(to_date)s and building in %(buildings)s
		group by building""",
		values,
	)
	overdue = {
		row[0]: row[1:]
		for row in frappe.db.sql(
			"""select building, sum(outstanding_amount), count(*) from `tabRent Payment`
			where status = 'Overdue' and building in %(buildings)s group by building""",
			values,
		)
	}
	expenses = by_building(
		"""select building, sum(amount) from `tabExpense`
		where expense_date between %(from_date)s and %(to_date)s and building in %(buildings)s
		group by building""",
		values,
	)

	data = []
	for b in buildings:
		occupied = rooms.get((b.name, "Occupied"), 0)
		outstanding, overdue_count = overdue.get(b.name, (0, 0))
		data.append(
			{
				"building": b.name,
				"building_name": b.building_name,
				"property_manager": b.property_manager,
				"total_rooms": b.total_rooms,
				"occupied": occupied,
				"available": rooms.get((b.name, "Available"), 0),
				"under_maintenance": rooms.get((b.name, "Under Maintenance"), 0),
				"occupancy": flt(occupied * 100 / b.total_rooms, 1) if b.total_rooms else 0,
				"expected_rent": expected.get(b.name, 0),
				"collected": collected.get(b.name, 0),
				"outstanding": flt(outstanding),
				"overdue_count": overdue_count,
				"expenses": expenses.get(b.name, 0),
				"net": collected.get(b.name, 0) - expenses.get(b.name, 0),
			}
		)

	return get_columns(), data, None, get_chart(data), get_summary(data)


def by_building(query, values):
	return {building: flt(amount) for building, amount in frappe.db.sql(query, values)}


def get_columns():
	return [
		{"fieldname": "building", "label": _("Building"), "fieldtype": "Link", "options": "Building", "width": 80},
		{"fieldname": "building_name", "label": _("Name"), "fieldtype": "Data", "width": 210},
		{"fieldname": "property_manager", "label": _("Manager"), "fieldtype": "Link", "options": "User", "width": 160},
		{"fieldname": "total_rooms", "label": _("Rooms"), "fieldtype": "Int", "width": 70},
		{"fieldname": "occupied", "label": _("Occupied"), "fieldtype": "Int", "width": 85},
		{"fieldname": "available", "label": _("Vacant"), "fieldtype": "Int", "width": 75},
		{"fieldname": "under_maintenance", "label": _("Maint."), "fieldtype": "Int", "width": 70},
		{"fieldname": "occupancy", "label": _("Occupancy %"), "fieldtype": "Percent", "width": 105},
		{"fieldname": "expected_rent", "label": _("Expected Rent / Month"), "fieldtype": "Currency", "width": 150},
		{"fieldname": "collected", "label": _("Collected (Period)"), "fieldtype": "Currency", "width": 140},
		{"fieldname": "outstanding", "label": _("Overdue Amount"), "fieldtype": "Currency", "width": 135},
		{"fieldname": "overdue_count", "label": _("Overdue #"), "fieldtype": "Int", "width": 85},
		{"fieldname": "expenses", "label": _("Expenses (Period)"), "fieldtype": "Currency", "width": 140},
		{"fieldname": "net", "label": _("Net (Period)"), "fieldtype": "Currency", "width": 130},
	]


def get_chart(data):
	return {
		"data": {
			"labels": [d["building"] for d in data],
			"datasets": [
				{"name": _("Collected"), "values": [d["collected"] for d in data]},
				{"name": _("Expenses"), "values": [d["expenses"] for d in data]},
				{"name": _("Overdue"), "values": [d["outstanding"] for d in data]},
			],
		},
		"type": "bar",
		"colors": ["#16a34a", "#f59e0b", "#dc2626"],
	}


def get_summary(data):
	rooms = sum(d["total_rooms"] for d in data)
	occupied = sum(d["occupied"] for d in data)
	collected = sum(d["collected"] for d in data)
	expenses = sum(d["expenses"] for d in data)
	return [
		{"label": _("Occupancy"), "value": f"{occupied * 100 / rooms:.1f}%" if rooms else "0%", "indicator": "Blue"},
		{"label": _("Expected Rent / Month"), "value": sum(d["expected_rent"] for d in data), "datatype": "Currency", "indicator": "Blue"},
		{"label": _("Collected"), "value": collected, "datatype": "Currency", "indicator": "Green"},
		{"label": _("Overdue"), "value": sum(d["outstanding"] for d in data), "datatype": "Currency", "indicator": "Red"},
		{"label": _("Expenses"), "value": expenses, "datatype": "Currency", "indicator": "Orange"},
		{"label": _("Net"), "value": collected - expenses, "datatype": "Currency",
			"indicator": "Green" if collected >= expenses else "Red"},
	]
