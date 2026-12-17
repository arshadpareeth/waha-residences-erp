# Copyright (c) 2026, Muhammed Arshad P P and contributors
# For license information, please see license.txt

from frappe.model.document import Document


class Tenant(Document):
	# Validation is declarative in tenant.json: required fields, Phone and
	# Email formats, and a unique Emirates ID / Passport number.
	pass
