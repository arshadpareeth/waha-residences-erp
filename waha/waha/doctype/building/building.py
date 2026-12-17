# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Building(Document):
	pass


def update_total_rooms(building):
	"""Recount the rooms of a building and store the number on the Building.

	Called by Room after a room is created or deleted, so total_rooms is
	always calculated from the Room records, never typed in by hand.
	"""
	total = frappe.db.count("Room", {"building": building})
	frappe.db.set_value("Building", building, "total_rooms", total)
