app_name = "waha"
app_title = "Waha"
app_publisher = "Muhammed Arshad P P"
app_description = "App for Myndrex AI interview test"
app_email = "156743056+arshadpareeth@users.noreply.github.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "waha",
# 		"logo": "/assets/waha/logo.png",
# 		"title": "Waha",
# 		"route": "/waha",
# 		"has_permission": "waha.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/waha/css/waha.css"
# app_include_js = "/assets/waha/js/waha.js"

# include js, css files in header of web template
# web_include_css = "/assets/waha/css/waha.css"
# web_include_js = "/assets/waha/js/waha.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "waha/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "waha/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "waha.utils.jinja_methods",
# 	"filters": "waha.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "waha.install.before_install"
# after_install = "waha.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "waha.uninstall.before_uninstall"
# after_uninstall = "waha.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "waha.utils.before_app_install"
# after_app_install = "waha.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "waha.utils.before_app_uninstall"
# after_app_uninstall = "waha.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "waha.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "waha.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"waha.tasks.all"
# 	],
# 	"daily": [
# 		"waha.tasks.daily"
# 	],
# 	"hourly": [
# 		"waha.tasks.hourly"
# 	],
# 	"weekly": [
# 		"waha.tasks.weekly"
# 	],
# 	"monthly": [
# 		"waha.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "waha.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "waha.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "waha.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "waha.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["waha.utils.before_request"]
# after_request = ["waha.utils.after_request"]

# Job Events
# ----------
# before_job = ["waha.utils.before_job"]
# after_job = ["waha.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"waha.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# Fixtures
# --------
# The two Waha roles are shipped with the app and created on `bench migrate`.
fixtures = [
	{"dt": "Role", "filters": [["name", "in", ["Waha Owner", "Waha Property Manager"]]]},
]

# Scheduled Tasks
# ---------------
scheduler_events = {
	"daily": ["waha.tasks.daily"],
}

# Permissions
# -----------
# Tenant has no building field, so it gets its own row-level rule (see waha/permissions.py).
permission_query_conditions = {
	"Tenant": "waha.permissions.tenant_query_conditions",
}
has_permission = {
	"Tenant": "waha.permissions.tenant_has_permission",
}

# Dashboard records shipped as files in waha/waha/<doctype>/ and created on `bench migrate`
importable_doctypes = ["Number Card", "Dashboard Chart", "Dashboard"]
