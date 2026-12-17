# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.model.mapper import get_mapped_doc
from frappe.utils import add_days, add_months, flt, getdate, today

# How many months one instalment covers.
MONTHS_PER_INSTALMENT = {"Monthly": 1, "Quarterly": 3, "Yearly": 12}


class RentalAgreement(Document):
	def validate(self):
		if getdate(self.end_date) <= getdate(self.start_date):
			frappe.throw(_("End Date must be after Start Date."))

		if self.monthly_rent <= 0:
			frappe.throw(_("Monthly Rent must be greater than zero."))

		if self.renewed_from and frappe.db.get_value("Rental Agreement", self.renewed_from, "room") != self.room:
			frappe.throw(_("A renewal must be for the same room as the previous agreement."))

	def before_submit(self):
		self.validate_room_is_free()
		self.status = "Active"

	def on_submit(self):
		if self.renewed_from:
			frappe.db.set_value("Rental Agreement", self.renewed_from, "status", "Expired")
		frappe.db.set_value("Room", self.room, "status", "Occupied")
		self.create_payment_schedule()

	def before_cancel(self):
		if frappe.db.exists("Rent Payment", {"rental_agreement": self.name, "amount_paid": [">", 0]}):
			frappe.throw(_("Rent has already been received for this agreement. Use Checkout instead of Cancel."))

	def on_cancel(self):
		# Nothing was paid (checked above), so the generated schedule can simply be removed.
		frappe.db.delete("Rent Payment", {"rental_agreement": self.name})
		self.db_set("status", "Terminated")
		if not self.renewed_from:
			frappe.db.set_value("Room", self.room, "status", "Available")

	def validate_room_is_free(self):
		"""Business rule 1: a room can have only ONE active agreement at a time."""
		other_active = frappe.db.get_value(
			"Rental Agreement",
			{
				"room": self.room,
				"docstatus": 1,
				"status": "Active",
				"name": ["not in", [self.name, self.renewed_from or ""]],
			},
		)
		if other_active:
			frappe.throw(_("Room {0} already has an active agreement: {1}.").format(self.room, other_active))

		# A renewal keeps the same tenant in the room, so the room is Occupied on purpose.
		room_status = frappe.db.get_value("Room", self.room, "status")
		if not self.renewed_from and room_status not in ("Available", "Reserved"):
			frappe.throw(_("Room {0} is {1} and cannot be rented.").format(self.room, room_status))

	def create_payment_schedule(self):
		"""Create one Rent Payment per instalment from start_date until end_date."""
		months = MONTHS_PER_INSTALMENT[self.payment_frequency]
		start = getdate(self.start_date)
		end = getdate(self.end_date)

		instalment = 0
		due_date = start
		while due_date <= end:
			frappe.get_doc(
				{
					"doctype": "Rent Payment",
					"rental_agreement": self.name,
					"due_date": due_date,
					"amount_due": flt(self.monthly_rent) * months,
				}
			).insert()
			instalment += 1
			# Always count from the start date, so 31 Jan -> 28 Feb -> 31 Mar (no drift).
			due_date = add_months(start, instalment * months)

	@frappe.whitelist()
	def checkout(self):
		"""Tenant leaves: end the agreement, drop future unpaid instalments, free the room."""
		self.check_permission("write")
		if self.docstatus != 1 or self.status == "Terminated":
			frappe.throw(_("Only a submitted, not yet terminated agreement can be checked out."))

		self.db_set({"status": "Terminated", "termination_date": today()})
		# Instalments not yet due are no longer owed. Past ones stay, so arrears remain visible.
		frappe.db.delete(
			"Rent Payment",
			{"rental_agreement": self.name, "amount_paid": 0, "due_date": [">", today()]},
		)
		frappe.db.set_value("Room", self.room, "status", "Available")


@frappe.whitelist()
def make_renewal(source_name):
	"""Renew button: copy the agreement into a new draft for the next 12 months.

	get_mapped_doc copies the fields (tenant, room, rent, frequency, deposit)
	and postprocess sets what is different for the renewal.
	"""

	def postprocess(source, target):
		target.renewed_from = source.name
		target.start_date = add_days(source.end_date, 1)
		target.end_date = add_days(add_months(target.start_date, 12), -1)

	return get_mapped_doc(
		"Rental Agreement",
		source_name,
		{"Rental Agreement": {"doctype": "Rental Agreement", "validation": {"docstatus": ["=", 1]}}},
		postprocess=postprocess,
	)
