# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import add_days, cint, date_diff, flt, today


def execute(filters=None):
	filters = frappe._dict(filters or {})
	within_days = cint(filters.within_days or 30)

	# Active agreements ending in the next N days...
	statuses = ["Active"]
	# ...and optionally ended ones whose tenant has not checked out or renewed yet.
	if filters.include_expired:
		statuses.append("Expired")

	conditions = {"docstatus": 1, "status": ["in", statuses], "end_date": ["<=", add_days(today(), within_days)]}
	if filters.building:
		conditions["building"] = filters.building

	# get_list applies permissions: managers only see their own buildings.
	rows = frappe.get_list(
		"Rental Agreement",
		filters=conditions,
		fields=["name", "tenant", "tenant_name", "room", "building", "status", "start_date", "end_date",
			"monthly_rent", "payment_frequency"],
		order_by="end_date asc",
		limit_page_length=0,
	)

	tenants = list({r.tenant for r in rows})
	phones = dict(frappe.get_all("Tenant", {"name": ["in", tenants]}, ["name", "phone"], as_list=True)) if tenants else {}
	for r in rows:
		r.phone = phones.get(r.tenant)
		r.days_left = date_diff(r.end_date, today())

	return get_columns(), rows, None, None, get_summary(rows, within_days)


def get_columns():
	return [
		{"fieldname": "name", "label": _("Agreement"), "fieldtype": "Link", "options": "Rental Agreement", "width": 140},
		{"fieldname": "tenant_name", "label": _("Tenant"), "fieldtype": "Data", "width": 180},
		{"fieldname": "phone", "label": _("Phone"), "fieldtype": "Data", "width": 130},
		{"fieldname": "room", "label": _("Room"), "fieldtype": "Link", "options": "Room", "width": 100},
		{"fieldname": "building", "label": _("Building"), "fieldtype": "Link", "options": "Building", "width": 80},
		{"fieldname": "status", "label": _("Status"), "fieldtype": "Data", "width": 80},
		{"fieldname": "end_date", "label": _("End Date"), "fieldtype": "Date", "width": 100},
		{"fieldname": "days_left", "label": _("Days Left"), "fieldtype": "Int", "width": 90},
		{"fieldname": "monthly_rent", "label": _("Monthly Rent"), "fieldtype": "Currency", "width": 120},
		{"fieldname": "payment_frequency", "label": _("Frequency"), "fieldtype": "Data", "width": 95},
	]


def get_summary(rows, within_days):
	active = [r for r in rows if r.status == "Active"]
	expired = [r for r in rows if r.status == "Expired"]
	return [
		{"label": _("Expiring in {0} Days").format(within_days), "value": len(active), "datatype": "Int", "indicator": "Orange"},
		{"label": _("Monthly Rent at Risk"), "value": sum(flt(r.monthly_rent) for r in active), "datatype": "Currency", "indicator": "Orange"},
		{"label": _("Expired, Not Checked Out"), "value": len(expired), "datatype": "Int", "indicator": "Red"},
	]
