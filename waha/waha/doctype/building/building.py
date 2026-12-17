# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.permissions import add_user_permission


class Building(Document):
	def on_update(self):
		if self.has_value_changed("property_manager"):
			self.sync_manager_permission()

	def sync_manager_permission(self):
		"""Access control: the assigned manager gets a User Permission on this building.

		A User Permission on Building restricts every DocType that links to Building
		(Room, Rental Agreement, Rent Payment, Maintenance Request, Expense) for that user,
		in list views, reports, links and the REST API, because Frappe enforces it on the server.
		"""
		before = self.get_doc_before_save()
		old_manager = before.property_manager if before else None

		old_permission = frappe.db.get_value(
			"User Permission", {"user": old_manager, "allow": "Building", "for_value": self.name}
		)
		if old_manager and old_permission:
			# ignore_permissions: the owner may reassign buildings but has no
			# permission to manage User Permission records directly.
			frappe.delete_doc("User Permission", old_permission, ignore_permissions=True)

		if self.property_manager:
			add_user_permission("Building", self.name, self.property_manager, ignore_permissions=True)


def update_total_rooms(building):
	"""Recount the rooms of a building and store the number on the Building.

	Called by Room after a room is created or deleted, so total_rooms is
	always calculated from the Room records, never typed in by hand.
	"""
	total = frappe.db.count("Room", {"building": building})
	frappe.db.set_value("Building", building, "total_rooms", total)


@frappe.whitelist()
def get_building_summary(building):
	"""Figures for the Building form, taken from the Building Performance report (same numbers)."""
	from waha.waha.report.building_performance.building_performance import execute

	frappe.has_permission("Building", "read", building, throw=True)
	_columns, data, *_rest = execute({"building": building})
	return data[0] if data else {}
