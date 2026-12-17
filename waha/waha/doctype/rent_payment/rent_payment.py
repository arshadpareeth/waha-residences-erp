# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt, getdate, today


class RentPayment(Document):
	def validate(self):
		if frappe.db.get_value("Rental Agreement", self.rental_agreement, "docstatus") != 1:
			frappe.throw(_("Rental Agreement {0} must be submitted first.").format(self.rental_agreement))

		if flt(self.amount_due) <= 0:
			frappe.throw(_("Amount Due must be greater than zero."))

		if flt(self.amount_paid) > flt(self.amount_due):
			frappe.throw(_("Amount Paid cannot be more than Amount Due."))

		if flt(self.amount_paid) > 0 and not self.payment_date:
			self.payment_date = today()

		self.outstanding_amount = flt(self.amount_due) - flt(self.amount_paid)
		self.set_status()

	def set_status(self):
		if flt(self.amount_paid) >= flt(self.amount_due):
			self.status = "Paid"
		elif getdate(self.due_date) < getdate(today()):
			# Past the due date and not fully paid: Overdue wins over Partly Paid,
			# because that is what the manager has to act on.
			self.status = "Overdue"
		elif flt(self.amount_paid) > 0:
			self.status = "Partly Paid"
		else:
			self.status = "Unpaid"
