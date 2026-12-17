# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import date_diff, flt, today

AGEING_BUCKETS = [(30, "0-30 days"), (60, "31-60 days"), (90, "61-90 days"), (None, "90+ days")]


def execute(filters=None):
	filters = frappe._dict(filters or {})
	conditions = {"status": "Overdue"}
	if filters.building:
		conditions["building"] = filters.building

	# get_list applies permissions: managers only see their own buildings.
	rows = frappe.get_list(
		"Rent Payment",
		filters=conditions,
		fields=["name", "rental_agreement", "tenant", "tenant_name", "room", "building", "due_date",
			"amount_due", "amount_paid", "outstanding_amount"],
		order_by="due_date asc",
		limit_page_length=0,
	)

	# Phone numbers so the manager can call the tenant straight from the report.
	tenants = list({r.tenant for r in rows})
	phones = dict(frappe.get_all("Tenant", {"name": ["in", tenants]}, ["name", "phone"], as_list=True)) if tenants else {}

	for r in rows:
		r.phone = phones.get(r.tenant)
		r.days_overdue = date_diff(today(), r.due_date)
		r.ageing = next(label for limit, label in AGEING_BUCKETS if limit is None or r.days_overdue <= limit)

	return get_columns(), rows, None, get_chart(rows), get_summary(rows)


def get_columns():
	return [
		{"fieldname": "name", "label": _("Payment"), "fieldtype": "Link", "options": "Rent Payment", "width": 140},
		{"fieldname": "tenant_name", "label": _("Tenant"), "fieldtype": "Data", "width": 180},
		{"fieldname": "phone", "label": _("Phone"), "fieldtype": "Data", "width": 130},
		{"fieldname": "room", "label": _("Room"), "fieldtype": "Link", "options": "Room", "width": 100},
		{"fieldname": "building", "label": _("Building"), "fieldtype": "Link", "options": "Building", "width": 80},
		{"fieldname": "due_date", "label": _("Due Date"), "fieldtype": "Date", "width": 100},
		{"fieldname": "days_overdue", "label": _("Days Overdue"), "fieldtype": "Int", "width": 105},
		{"fieldname": "ageing", "label": _("Ageing"), "fieldtype": "Data", "width": 100},
		{"fieldname": "amount_due", "label": _("Amount Due"), "fieldtype": "Currency", "width": 120},
		{"fieldname": "amount_paid", "label": _("Paid"), "fieldtype": "Currency", "width": 110},
		{"fieldname": "outstanding_amount", "label": _("Outstanding"), "fieldtype": "Currency", "width": 120},
		{"fieldname": "rental_agreement", "label": _("Agreement"), "fieldtype": "Link", "options": "Rental Agreement", "width": 140},
	]


def get_chart(rows):
	totals = {label: 0 for _limit, label in AGEING_BUCKETS}
	for r in rows:
		totals[r.ageing] += flt(r.outstanding_amount)
	return {
		"data": {"labels": list(totals), "datasets": [{"name": _("Outstanding"), "values": list(totals.values())}]},
		"type": "bar",
		"colors": ["#dc2626"],
	}


def get_summary(rows):
	return [
		{"label": _("Total Overdue"), "value": sum(flt(r.outstanding_amount) for r in rows), "datatype": "Currency", "indicator": "Red"},
		{"label": _("Overdue Instalments"), "value": len(rows), "datatype": "Int", "indicator": "Orange"},
		{"label": _("Tenants"), "value": len({r.tenant for r in rows}), "datatype": "Int", "indicator": "Blue"},
		{"label": _("Over 90 Days"), "value": sum(flt(r.outstanding_amount) for r in rows if r.days_overdue > 90),
			"datatype": "Currency", "indicator": "Red"},
	]
