# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document

from waha.waha.doctype.building.building import update_total_rooms


class Room(Document):
	# The room ID is "<building code>-<room number>" (e.g. WMT-1204), so the
	# primary key itself guarantees that a room number is unique per building.

	def validate(self):
		if self.monthly_rent <= 0:
			frappe.throw(_("Monthly Rent must be greater than zero."))

	def after_insert(self):
		update_total_rooms(self.building)

	def after_delete(self):
		update_total_rooms(self.building)
