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


def has_active_agreement(room):
	return bool(frappe.db.exists("Rental Agreement", {"room": room, "docstatus": 1, "status": "Active"}))


def validate_room_in_building(room, building):
	"""Used by DocTypes that have a building and an optional room (Maintenance, Expense)."""
	if room and frappe.db.get_value("Room", room, "building") != building:
		frappe.throw(_("Room {0} does not belong to Building {1}.").format(room, building))
