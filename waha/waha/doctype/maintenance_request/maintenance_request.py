# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import getdate, today

from waha.waha.doctype.room.room import validate_room_in_building


class MaintenanceRequest(Document):
	def validate(self):
		validate_room_in_building(self.room, self.building)

		# "Room unavailable" only makes sense when a room is selected.
		if not self.room:
			self.room_unavailable = 0

		if self.status == "Completed" and not self.completed_on:
			self.completed_on = today()

		if self.completed_on and getdate(self.completed_on) < getdate(self.created_on):
			frappe.throw(_("Completed On cannot be before Created On."))
