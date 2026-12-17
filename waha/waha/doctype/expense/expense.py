# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt

from waha.waha.doctype.room.room import validate_room_in_building


class Expense(Document):
	def validate(self):
		if flt(self.amount) <= 0:
			frappe.throw(_("Amount must be greater than zero."))

		validate_room_in_building(self.room, self.building)

		if self.maintenance_request:
			mr_building = frappe.db.get_value("Maintenance Request", self.maintenance_request, "building")
			if mr_building != self.building:
				frappe.throw(
					_("Maintenance Request {0} belongs to Building {1}, not {2}.").format(
						self.maintenance_request, mr_building, self.building
					)
				)
