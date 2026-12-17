# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today

from waha.waha.doctype.room.room import has_active_agreement, validate_room_in_building


class MaintenanceRequest(Document):
	def validate(self):
		validate_room_in_building(self.room, self.building)

		# "Room unavailable" only makes sense when a room is selected.
		if not self.room:
			self.room_unavailable = 0

		before = self.get_doc_before_save()
		if before and before.status == "Completed" and self.status != "Completed":
			frappe.throw(_("A completed request cannot be reopened. Create a new request instead."))

		if self.status == "Completed" and not self.completed_on:
			self.completed_on = today()

		if self.completed_on and getdate(self.completed_on) < getdate(self.created_on):
			frappe.throw(_("Completed On cannot be before Created On."))

	def on_update(self):
		if self.room:
			self.update_room_status()
		if self.status == "Completed":
			self.create_expense()

	def update_room_status(self):
		"""Business rule 4: an unavailable room is Under Maintenance until the work is done."""
		if self.room_unavailable and self.status != "Completed":
			frappe.db.set_value("Room", self.room, "status", "Under Maintenance")
		elif self.room_unavailable or self.has_value_changed("room_unavailable"):
			# Work completed, or the manager unticked "room unavailable".
			self.restore_room()

	def restore_room(self):
		if frappe.db.get_value("Room", self.room, "status") != "Under Maintenance":
			return
		status = "Occupied" if has_active_agreement(self.room) else "Available"
		frappe.db.set_value("Room", self.room, "status", status)

	def create_expense(self):
		"""Record the actual cost once, as a Maintenance expense of the building."""
		if not self.actual_cost or frappe.db.exists("Expense", {"maintenance_request": self.name}):
			return
		frappe.get_doc(
			{
				"doctype": "Expense",
				"building": self.building,
				"room": self.room,
				"maintenance_request": self.name,
				"category": "Maintenance",
				"amount": self.actual_cost,
				"expense_date": self.completed_on,
				"description": _("Maintenance {0}: {1}").format(self.name, self.description),
			}
		).insert()
