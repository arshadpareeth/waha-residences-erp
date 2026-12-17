# Scheduled jobs (registered in hooks.py under scheduler_events).

import frappe
from frappe.utils import today


def daily():
	mark_overdue_payments()
	expire_agreements()


def mark_overdue_payments():
	"""Business rule 3: unpaid or partly paid instalments past their due date are Overdue.

	One SQL update instead of loading every document, so it stays fast with thousands of rows.
	"""
	frappe.db.sql(
		"""
		update `tabRent Payment`
		set status = 'Overdue'
		where status in ('Unpaid', 'Partly Paid') and due_date < %s
		""",
		today(),
	)


def expire_agreements():
	"""Active agreements past their end date become Expired.

	The room stays Occupied until the manager clicks Checkout or Renew,
	because the tenant may still be living there.
	"""
	frappe.db.sql(
		"""
		update `tabRental Agreement`
		set status = 'Expired'
		where docstatus = 1 and status = 'Active' and end_date < %s
		""",
		today(),
	)
