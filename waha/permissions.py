# Row-level access for Tenant (registered in hooks.py).
#
# Every other Waha DocType has a `building` field, so User Permissions on Building
# restrict it automatically. Tenant has no building, so a manager would see all tenants.
# Rule: a manager sees tenants that have an agreement in one of their buildings,
# plus tenants they registered themselves (new tenant, agreement not created yet).

import frappe


def is_restricted_manager(user):
	roles = frappe.get_roles(user)
	return "Waha Property Manager" in roles and not {"Waha Owner", "System Manager"} & set(roles)


def get_manager_buildings(user):
	# Same source of truth as the rest of the app: the user's Building User Permissions.
	return frappe.get_all("User Permission", {"user": user, "allow": "Building"}, pluck="for_value")


def tenant_query_conditions(user=None):
	"""Filters list views, reports, link search and the REST list API."""
	user = user or frappe.session.user
	if not is_restricted_manager(user):
		return ""

	condition = f"`tabTenant`.owner = {frappe.db.escape(user)}"
	buildings = get_manager_buildings(user)
	if buildings:
		building_list = ", ".join(frappe.db.escape(b) for b in buildings)
		condition += f""" or `tabTenant`.name in (
			select tenant from `tabRental Agreement`
			where docstatus < 2 and building in ({building_list}))"""
	return f"({condition})"


def tenant_has_permission(doc, ptype=None, user=None):
	"""Checks opening one tenant directly (form URL or REST API).

	A has_permission hook can only take access away: True means "no extra restriction"
	(role permissions still apply), False denies.
	"""
	user = user or frappe.session.user
	if not is_restricted_manager(user) or ptype == "create" or doc.owner == user:
		return True

	return bool(
		frappe.db.exists(
			"Rental Agreement",
			{"tenant": doc.name, "docstatus": ["<", 2], "building": ["in", get_manager_buildings(user)]},
		)
	)
