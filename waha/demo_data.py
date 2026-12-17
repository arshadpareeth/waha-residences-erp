"""Synthetic demo data for Waha Residences.

Run:  bench --site waha.localhost execute waha.demo_data.create

WARNING: deletes ALL existing Waha records first, so it can be re-run any time.
All names, phone numbers and ID numbers are randomly generated (synthetic).

Speed: ~6,000 rooms, ~4,500 tenants/agreements and ~45,000 payments are written with
frappe.db.bulk_insert (one SQL statement per 1,000 rows) instead of doc.insert(),
which would run validations and hooks row by row and take many minutes.
Because bulk_insert skips the controllers, this script sets the computed fields
(status, outstanding_amount, total_rooms) itself, following the same rules.
Buildings, users and maintenance requests are few, so they use the normal
doc.insert() and go through the real business logic.
"""

import random
import time

import frappe
from frappe.utils import add_days, add_months, getdate, now, today

from waha.waha.doctype.building.building import update_total_rooms
from waha.waha.doctype.rental_agreement.rental_agreement import MONTHS_PER_INSTALMENT

PASSWORD = "Waha@2026"
WAHA_DOCTYPES = ["Expense", "Maintenance Request", "Rent Payment", "Rental Agreement", "Tenant", "Room", "Building"]

# (code, name, area, manager no., occupancy, share of late payers, rent factor)
# WIC is the low-occupancy building and WDP the high-outstanding one (owner demo, scenario 1).
BUILDINGS = [
	("WBR", "Waha Al Barsha Residences", "Al Barsha, Dubai", 1, 0.80, 0.06, 1.10),
	("WMV", "Waha Marina View", "Dubai Marina, Dubai", 1, 0.82, 0.05, 1.30),
	("WJG", "Waha JVC Gardens", "Jumeirah Village Circle, Dubai", 1, 0.76, 0.07, 1.00),
	("WDP", "Waha Deira Plaza", "Deira, Dubai", 2, 0.74, 0.22, 0.85),
	("WIC", "Waha International City Court", "International City, Dubai", 2, 0.55, 0.08, 0.75),
	("WSO", "Waha Silicon Oasis Towers", "Dubai Silicon Oasis, Dubai", 2, 0.78, 0.06, 0.95),
	("WMH", "Waha Mirdif Heights", "Mirdif, Dubai", 3, 0.79, 0.05, 1.05),
	("WAN", "Waha Al Nahda Residence", "Al Nahda, Sharjah", 3, 0.81, 0.07, 0.80),
	("WAQ", "Waha Al Qusais Court", "Al Qusais, Dubai", 3, 0.72, 0.09, 0.85),
]

# room type: (share of rooms, base monthly rent in AED)
ROOM_TYPES = {"Studio": (0.40, 3000), "1 BHK": (0.35, 4500), "2 BHK": (0.20, 6500), "3 BHK": (0.05, 9000)}

NAMES = {
	"United Arab Emirates": (["Ahmed", "Mohammed", "Khalid", "Fatima", "Mariam", "Saeed", "Hamdan", "Aisha"],
		["Al Mansoori", "Al Nuaimi", "Al Shamsi", "Al Ketbi", "Al Mazrouei", "Al Falasi"]),
	"India": (["Arjun", "Priya", "Rahul", "Anjali", "Vikram", "Deepa", "Arshad", "Fathima"],
		["Nair", "Menon", "Sharma", "Iyer", "Pillai", "Khan", "Reddy", "Kumar"]),
	"Pakistan": (["Imran", "Ayesha", "Bilal", "Sana", "Usman", "Hira"], ["Qureshi", "Malik", "Butt", "Chaudhry", "Siddiqui"]),
	"Philippines": (["Maria", "Jose", "Angelica", "Mark", "Joy", "Carlo"], ["Santos", "Reyes", "Cruz", "Bautista", "Garcia"]),
	"Egypt": (["Omar", "Nour", "Mostafa", "Yasmin", "Karim", "Salma"], ["Hassan", "Farouk", "Mahmoud", "Abdelrahman", "Saleh"]),
	"Jordan": (["Laith", "Rania", "Zaid", "Dana"], ["Haddad", "Khoury", "Nasser", "Odeh"]),
	"United Kingdom": (["James", "Emily", "Oliver", "Sophie", "Harry"], ["Smith", "Taylor", "Brown", "Wilson", "Evans"]),
	"Bangladesh": (["Rafiq", "Nusrat", "Tanvir", "Farhana"], ["Hossain", "Rahman", "Islam", "Akter"]),
}
NATIONALITY_WEIGHTS = [10, 30, 12, 14, 10, 6, 6, 12]

MAINTENANCE_ISSUES = [
	"AC not cooling", "Water leak in bathroom", "Kitchen sink blocked", "Electrical socket not working",
	"Door lock broken", "Water heater not working", "Ceiling paint peeling", "Window does not close",
]
MONTHLY_EXPENSES = {"Utilities": 160000, "Cleaning": 60000, "Security": 75000, "Staff Salaries": 190000}


def create():
	random.seed(42)  # same data on every run
	start_time = time.time()

	clear_existing_data()
	create_users()
	rooms = create_buildings_and_rooms()
	agreements = create_tenants_and_agreements(rooms)
	create_payments(agreements)
	create_maintenance_requests(rooms)
	create_expenses()

	for b in BUILDINGS:
		update_total_rooms(b[0])

	frappe.db.commit()
	print(f"Demo data created in {time.time() - start_time:.0f} seconds:")
	for doctype in reversed(WAHA_DOCTYPES):
		print(f"  {doctype}: {frappe.db.count(doctype)}")


def clear_existing_data():
	for doctype in WAHA_DOCTYPES:
		frappe.db.delete(doctype)
	frappe.db.delete("User Permission", {"allow": "Building"})
	# A raw delete does not clear Frappe's cache; without this, add_user_permission() would
	# find the old (deleted) permissions in the cache and skip creating the new ones.
	frappe.cache.delete_value("user_permissions")
	# Restart numbering (TEN-00001, RA-2026-00001, ...)
	for prefix in ("TEN-", "RA-", "PAY-", "MR-", "EXP-"):
		frappe.db.sql("delete from `tabSeries` where name like %s", prefix + "%")


def create_users():
	users = [("owner@waha.test", "Waha", "Owner", "Waha Owner")]
	users += [(f"manager{i}@waha.test", "Manager", str(i), "Waha Property Manager") for i in (1, 2, 3)]
	for email, first, last, role in users:
		if frappe.db.exists("User", email):
			continue
		frappe.get_doc(
			{
				"doctype": "User",
				"email": email,
				"first_name": first,
				"last_name": last,
				"send_welcome_email": 0,
				"new_password": PASSWORD,
				"roles": [{"role": role}],
			}
		).insert(ignore_permissions=True)


def common_fields(name, docstatus=0):
	timestamp = now()
	return [name, timestamp, timestamp, "Administrator", "Administrator", docstatus]


COMMON = ["name", "creation", "modified", "owner", "modified_by", "docstatus"]


def create_buildings_and_rooms():
	rooms = []  # dicts used by the next steps
	rows = []
	for code, name, address, manager, occupancy, late_share, rent_factor in BUILDINGS:
		# Normal insert: Building.on_update gives the manager a User Permission.
		frappe.get_doc(
			{"doctype": "Building", "code": code, "building_name": name, "address": address,
			 "property_manager": f"manager{manager}@waha.test"}
		).insert()

		room_count = random.randint(600, 700)
		floors = 20 if room_count < 650 else 22
		for i in range(room_count):
			floor = i // (room_count // floors + 1) + 1
			room_number = f"{floor}{i % (room_count // floors + 1) + 1:02d}"
			room_type = random.choices(list(ROOM_TYPES), [t[0] for t in ROOM_TYPES.values()])[0]
			rent = round(ROOM_TYPES[room_type][1] * rent_factor * random.uniform(0.92, 1.08), -2)
			roll = random.random()
			status = "Occupied" if roll < occupancy else ("Reserved" if roll < occupancy + 0.01 else "Available")
			room = {"name": f"{code}-{room_number}", "building": code, "rent": rent, "status": status,
				"late_share": late_share}
			rooms.append(room)
			rows.append(common_fields(room["name"]) + [code, room_number, floor, room_type, rent, status])

	frappe.db.bulk_insert("Room", COMMON + ["building", "room_number", "floor", "room_type", "monthly_rent", "status"], rows)
	return rooms


def create_tenants_and_agreements(rooms):
	tenant_rows, agreement_rows, agreements = [], [], []
	current_date = getdate(today())
	nationalities = list(NAMES)

	for n, room in enumerate([r for r in rooms if r["status"] == "Occupied"], start=1):
		nationality = random.choices(nationalities, NATIONALITY_WEIGHTS)[0]
		first, last = random.choice(NAMES[nationality][0]), random.choice(NAMES[nationality][1])
		tenant = f"TEN-{n:05d}"
		full_name = f"{first} {last}"
		id_number = f"784-{random.randint(1965, 2003)}-{n:07d}-{random.randint(0, 9)}"
		email = f"{first}.{last}.{n}".lower().replace(" ", "") + "@example.test"
		phone = f"+9715{random.choice('024568')}{random.randint(1000000, 9999999)}"
		tenant_rows.append(common_fields(tenant) + [full_name, phone, email, id_number, nationality])

		# Started 20-375 days ago, 1-year contracts: some end soon (expiring alerts),
		# a few already ended and wait for Checkout or Renew (status Expired).
		start = add_days(current_date, -random.randint(20, 375))
		end = add_days(add_months(start, 12), -1)
		frequency = random.choices(["Monthly", "Quarterly", "Yearly"], [75, 20, 5])[0]
		status = "Active" if getdate(end) >= current_date else "Expired"
		name = f"RA-2026-{n:05d}"
		agreement_rows.append(common_fields(name, docstatus=1) + [
			tenant, full_name, room["name"], room["building"], status, start, end, frequency,
			room["rent"], room["rent"]])
		agreements.append({"name": name, "tenant": tenant, "tenant_name": full_name, "room": room["name"],
			"building": room["building"], "start": start, "end": end, "frequency": frequency,
			"rent": room["rent"], "late": random.random() < room["late_share"]})

	frappe.db.bulk_insert("Tenant", COMMON + ["full_name", "phone", "email", "emirates_id_or_passport", "nationality"], tenant_rows)
	frappe.db.bulk_insert("Rental Agreement", COMMON + ["tenant", "tenant_name", "room", "building", "status",
		"start_date", "end_date", "payment_frequency", "monthly_rent", "security_deposit"], agreement_rows)
	set_series("TEN-", len(tenant_rows))
	set_series("RA-2026-", len(agreement_rows))
	return agreements


def create_payments(agreements):
	"""Same schedule as RentalAgreement.create_payment_schedule, with payment history."""
	rows = []
	current_date = getdate(today())
	for a in agreements:
		months = MONTHS_PER_INSTALMENT[a["frequency"]]
		amount = a["rent"] * months
		due_dates = []  # every instalment of the agreement, in order
		instalment = 0
		due_date = getdate(a["start"])
		while due_date <= getdate(a["end"]):
			due_dates.append(due_date)
			instalment += 1
			due_date = getdate(add_months(a["start"], instalment * months))

		# Late payers have not paid their last 1-2 instalments that are past due.
		overdue_from = len([d for d in due_dates if d < current_date]) - (random.choice([1, 2]) if a["late"] else 0)

		for i, due in enumerate(due_dates):
			paid, payment_date = 0, None
			if due < current_date:
				if i < overdue_from:
					paid, payment_date = amount, add_days(due, random.randint(0, 5))
				elif random.random() < 0.3:
					paid = round(amount * 0.5, -2)  # partly paid, still overdue
					payment_date = add_days(due, 3)
			status = "Paid" if paid >= amount else ("Overdue" if due < current_date else "Unpaid")
			rows.append(common_fields(f"PAY-2026-{len(rows) + 1:05d}") + [
				a["name"], a["tenant"], a["tenant_name"], a["room"], a["building"], status,
				due, amount, paid, payment_date, amount - paid])

	frappe.db.bulk_insert("Rent Payment", COMMON + ["rental_agreement", "tenant", "tenant_name", "room", "building",
		"status", "due_date", "amount_due", "amount_paid", "payment_date", "outstanding_amount"], rows)
	set_series("PAY-2026-", len(rows))


def create_maintenance_requests(rooms):
	"""Normal inserts, so the real rules run: Under Maintenance rooms, expenses on completion."""
	current_date = getdate(today())
	for code, *_ in BUILDINGS:
		building_rooms = [r for r in rooms if r["building"] == code]
		for _ in range(random.randint(8, 14)):
			unavailable = random.random() < 0.3
			# Rooms that need to be taken out of use are chosen among the vacant ones.
			pool = [r for r in building_rooms if r["status"] == "Available"] if unavailable else building_rooms
			room = random.choice(pool)
			created = add_days(current_date, -random.randint(0, 60))
			estimate = random.choice([250, 400, 600, 900, 1500, 3000])
			mr = frappe.get_doc({
				"doctype": "Maintenance Request", "building": code, "room": room["name"],
				"room_unavailable": 1 if unavailable else 0,
				"description": random.choice(MAINTENANCE_ISSUES),
				"priority": random.choices(["Low", "Medium", "High", "Urgent"], [20, 45, 25, 10])[0],
				"assigned_to": random.choice(["In-house Technician", "HVAC Team", "Plumbing Team", "Electrical Team"]),
				"created_on": created, "estimated_cost": estimate,
				"status": random.choices(["Open", "In Progress"], [60, 40])[0],
			}).insert()
			if unavailable:
				room["status"] = "Under Maintenance"
			elif random.random() < 0.5:
				# About half of the normal requests are already done; completing creates the Expense.
				mr.status = "Completed"
				mr.completed_on = min(getdate(add_days(created, random.randint(0, 5))), current_date)
				mr.actual_cost = round(estimate * random.uniform(0.8, 1.2), -1)
				mr.save()


def create_expenses():
	"""Regular monthly running costs for the last 6 months, per building."""
	rows = []
	current_date = getdate(today())
	for code, _, _, _, _, _, rent_factor in BUILDINGS:
		for months_back in range(6):
			expense_date = getdate(add_months(current_date, -months_back)).replace(day=1)
			for category, base in MONTHLY_EXPENSES.items():
				amount = round(base * rent_factor * random.uniform(0.9, 1.1), -1)
				description = f"{category} - {expense_date.strftime('%B %Y')}"
				rows.append(common_fields(None) + [code, category, amount, expense_date, description])

	start = frappe.db.count("Expense")  # maintenance expenses already exist
	for i, row in enumerate(rows, start=start + 1):
		row[0] = f"EXP-2026-{i:05d}"
	frappe.db.bulk_insert("Expense", COMMON + ["building", "category", "amount", "expense_date", "description"], rows)
	set_series("EXP-2026-", start + len(rows))


def set_series(prefix, current):
	"""Tell Frappe's naming series where the bulk-inserted numbers ended."""
	frappe.db.sql(
		"insert into `tabSeries` (name, current) values (%s, %s) on duplicate key update current = %s",
		(prefix, current, current),
	)
