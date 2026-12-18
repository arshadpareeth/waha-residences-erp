# Waha Residences – Property Management ERP (prototype)

A property management system for **Waha Residences**: 9 residential buildings with about 6,000 rooms, run by 1 owner and 3 property managers.
It is built as a custom **Frappe v16** app called `waha`. ERPNext is not required.

It replaces spreadsheets with one system for buildings, rooms, tenants, rental agreements, rent collection, maintenance and expenses. Each user sees a role-based dashboard, and access is limited per building at the backend.

---

## 1. Installation

**Requirements:** a working Frappe v16 bench (Python 3.14, MariaDB, Redis, Node).

```bash
cd ~/frappe-bench
bench get-app https://github.com/arshadpareeth/waha-residences-erp.git --branch version-16      # or copy the app into apps/waha
bench new-site waha.localhost                       # skip if the site already exists
bench --site waha.localhost install-app waha
bench --site waha.localhost migrate                 # syncs DocTypes, roles, reports, dashboards
bench --site waha.localhost enable-scheduler        # daily job: overdue payments and expired agreements
```

**Load the demo data** (takes about 10 seconds, and is safe to run again because it clears Waha data first):

```bash
bench --site waha.localhost execute waha.demo_data.create
bench start          # then open http://waha.localhost:8000
```

The demo data contains 9 buildings, 5,919 rooms, 4,489 tenants and agreements, about 44,000 rent payments, 106 maintenance requests and 261 expenses.

## 2. Demo logins

The password for every demo user is **`Waha@2026`**.

| User | Role | Buildings |
|---|---|---|
| `owner@waha.test` | Waha Owner | All 9 (read everything; sets up buildings and rooms, reassigns managers) |
| `manager1@waha.test` | Waha Property Manager | WBR, WMV, WJG |
| `manager2@waha.test` | Waha Property Manager | WDP, WIC, WSO |
| `manager3@waha.test` | Waha Property Manager | WMH, WAN, WAQ |
| `Administrator` | System Manager | Everything |

Two buildings have a deliberate problem in the demo data, so the owner has something to find:
- **WIC** (International City) has low occupancy, about 58%.
- **WDP** (Deira Plaza) has the highest overdue rent, more than AED 800k.

After logging in, open the desktop tile: **Owner Dashboard** for the owner, **Waha Residences** for a manager.

## 3. Architecture

```
Browser (Frappe Desk UI: forms, lists, reports, dashboards)
        │  REST / RPC (every request goes through Frappe permission checks)
        ▼
Frappe v16 app "waha"
  ├── DocTypes (JSON + Python controllers)  ← business rules (validate / on_submit / on_cancel ...)
  ├── permissions.py                        ← Tenant visibility per manager
  ├── Script Reports (5)                    ← permission-aware queries (frappe.get_list)
  ├── dashboard.py + Number Cards + Charts  ← computed figures, never hardcoded
  ├── tasks.py (scheduler, daily)           ← Overdue / Expired status updates
  └── demo_data.py                          ← bulk demo data generator
        ▼
MariaDB (one site database)          Redis (cache, queue)
```

**Key design choices**

- **Standard Frappe first.** Login, roles, list views (search, filter, pagination), validation, the submit/cancel workflow, reports, number cards and dashboards all come from the framework. Custom code exists only for the business rules.
- **Access control with User Permissions on Building.** Every transactional DocType has a `building` field. Each manager gets a User Permission for their buildings, and Frappe applies it to every list, form, report, link field and REST API call. Changing `Building.property_manager` moves the permission automatically (`Building.on_update`).
- **Tenant has no building field**, because one tenant can rent in more than one building. `permissions.py` adds a `permission_query_conditions` hook and a `has_permission` hook, so a manager sees only tenants with an agreement in their buildings or tenants they registered themselves.
- **The Rental Agreement is submittable.** Once submitted, its terms are locked. Status changes (Expired, Terminated) are the only edits allowed after submit, and cancelling is blocked once rent has been paid.
- **The rent schedule is generated as records.** One `Rent Payment` is created per instalment on submit, so "overdue", "collected" and "expected" are plain queries.
- **Reports and cards use `frappe.get_list`**, which applies permissions. The same report therefore shows a manager only their own buildings, without extra code.
- **Dashboards, cards and charts are shipped as files** (`importable_doctypes` in `hooks.py`), so they install with `bench migrate`.

**Code map** (`waha/`)

| Path | Contents |
|---|---|
| `waha/doctype/*` | 7 DocTypes: JSON definition, Python controller, form JS, list JS (status colours) |
| `waha/report/*` | Building Performance, Overdue Payments, Expiring Agreements, Vacant Rooms, Open Maintenance |
| `waha/number_card`, `dashboard_chart`, `dashboard_chart_source`, `dashboard` | Owner Dashboard and Manager Dashboard |
| `workspace_sidebar`, `desktop_icon` | Role-based desktop tiles and sidebar menus |
| `permissions.py` | Tenant visibility hooks |
| `dashboard.py` | Custom card values (occupancy %, profit this month) and chart data |
| `tasks.py` | Daily scheduler job |
| `demo_data.py` | Demo data generator |
| `fixtures/role.json` | Roles: Waha Owner, Waha Property Manager |

## 4. Database design

```mermaid
erDiagram
    BUILDING ||--o{ ROOM : has
    BUILDING ||--o{ MAINTENANCE_REQUEST : has
    BUILDING ||--o{ EXPENSE : has
    ROOM ||--o{ RENTAL_AGREEMENT : "rented by"
    TENANT ||--o{ RENTAL_AGREEMENT : signs
    RENTAL_AGREEMENT ||--o{ RENT_PAYMENT : "schedules"
    RENTAL_AGREEMENT |o--o| RENTAL_AGREEMENT : "renewed_from"
    ROOM |o--o{ MAINTENANCE_REQUEST : "optional"
    MAINTENANCE_REQUEST |o--o| EXPENSE : "creates on completion"
```

| DocType | Naming | Main fields |
|---|---|---|
| **Building** | code, e.g. `WBR` | building_name (unique), code, address, property_manager (User), total_rooms (auto-counted) |
| **Room** | `{building}-{room_number}`, e.g. `WBR-1204` | building, room_number, floor, room_type (Studio / 1–3 BHK), monthly_rent, status (Available / Occupied / Reserved / Under Maintenance) |
| **Tenant** | `TEN-00001` | full_name, phone, email, emirates_id_or_passport (unique), nationality |
| **Rental Agreement** (submittable) | `RA-2026-00001` | tenant, room, building (fetched), start/end date, payment_frequency (Monthly / Quarterly / Yearly), monthly_rent, security_deposit, status (Active / Expired / Terminated), renewed_from, termination_date |
| **Rent Payment** | `PAY-2026-00001` | rental_agreement, tenant, room, building (fetched), due_date, amount_due, amount_paid, payment_date, outstanding_amount, status (Unpaid / Partly Paid / Paid / Overdue) |
| **Maintenance Request** | `MR-2026-00001` | building, room (optional), room_unavailable, priority, status (Open / In Progress / Completed), assigned_to, estimated/actual cost, created_on, completed_on |
| **Expense** | `EXP-2026-00001` | building, room (optional), maintenance_request (optional), category, amount, expense_date |

- The Room name includes the building, so **building + room number is unique by primary key**.
- `building` is stored on every transactional record (fetched where possible). This lets User Permissions filter everything, and lets reports group by building without joins.
- Filter columns (`building`, `status`, `room`, due/end/expense dates) are indexed. Reports run in under 0.5 s on the full demo data.

## 5. Business rules

1. **One active agreement per room.** Submitting is blocked if the room already has an Active agreement, or if it is not Available or Reserved.
2. **Submit** sets the room to Occupied and generates the rent schedule: 12 monthly, 4 quarterly or 1 yearly instalment per year of the agreement.
3. **Payments:** outstanding = due − paid, and overpaying is blocked. The status is computed on every save: Paid, Partly Paid, Unpaid, or Overdue (past due date and not fully paid). A daily job also marks overdue instalments.
4. **Renew** creates a new draft agreement for the same room, starting the day after the old one ends. Submitting it marks the old agreement Expired, and the room stays Occupied.
5. **Checkout** terminates the agreement, deletes future unpaid instalments and sets the room to Available. **Cancel** is allowed only if nothing has been paid yet.
6. **Maintenance:** if "Room Unavailable" is ticked, the room becomes Under Maintenance. **Completing** the request restores the room (Occupied if it has an active agreement, otherwise Available) and creates one Expense for the actual cost. A completed request cannot be reopened.
7. **Expenses and maintenance requests** must reference a room in the same building.
8. **Daily scheduler:** unpaid instalments past their due date become Overdue, and Active agreements past their end date become Expired.

## 6. Completed features

**Demo scenarios (all five work end to end)**
1. **Owner overview:** the Owner Dashboard shows 12 KPI cards and 2 charts across all 9 buildings. The Building Performance report highlights occupancy under 70% in red, and every number links to the filtered records.
2. **Tenant onboarding:** Building → *View → Vacant Rooms* → Room → *Create Agreement* → new Tenant inline → Submit → *Record Payment* → *Mark as Fully Paid*. Occupancy and the dashboards update immediately.
3. **Overdue collection:** the Overdue Payments report (with ageing buckets and phone numbers) → open a payment → *Mark as Fully Paid*. The overdue total drops on both dashboards.
4. **Maintenance:** create a request with "Room Unavailable" ticked and the room becomes Under Maintenance. Complete it with the actual cost: the room is restored and the building's expenses increase.
5. **Access control:** a manager opening another manager's building (form, URL or REST API) gets *Not Permitted* from the backend. The owner sees everything.

**Also included**
- Role-based desktop tiles and sidebars: Owner Dashboard and Waha Residences.
- Building form summary (occupancy, vacant, overdue, this month's collections and expenses) with quick links.
- Five Script Reports with drill-down links, charts and summaries.
- Colour-coded statuses in every list view.
- Renew and Checkout buttons on agreements.
- The owner can bulk-load rooms with the standard Data Import tool.
- The demo data generator inserts about 60,000 records in about 10 seconds using bulk inserts.

## 7. Assumptions

- Rent is quoted **per month**. A quarterly or yearly instalment is the monthly rent × 3 or × 12.
- A room is rented to **one tenant** (one agreement) at a time. Shared rooms or bed-spaces are out of scope.
- Rent is collected outside the system (cash, cheque, transfer). The system **records** payments and does not process them.
- One currency (AED) is used, and VAT is not handled.
- An expired agreement keeps the room **Occupied** until the manager does Checkout or Renew, because in practice tenants often overstay while a renewal is negotiated.
- Emirates ID and passport numbers in the demo data are synthetic.

## 8. Known limitations

- **No pro-rating:** the last instalment is a full period, even when the agreement ends mid-period.
- **One payment date per instalment:** if an instalment is paid in parts, only one `payment_date` is stored (*Mark as Fully Paid* sets it to today). "Collected this month" therefore counts the whole paid amount in the month of that date. A production system would store each receipt separately (see Payment Entry below).
- **Security deposits** are recorded on the agreement, but their refund is not tracked.
- **Maintenance restore** puts the room back to Occupied only for an *Active* agreement. A room with an expired but not checked-out agreement returns to Available.
- **Tenant visibility:** a manager sees a tenant if the tenant has any agreement in the manager's buildings. A tenant who moved to another manager's building stays visible to the previous manager.
- No email or SMS reminders for overdue rent or expiring agreements.
- The prototype is tested on the demo data only, without automated unit tests in the repo.

## 9. Path to production

1. **ERPNext Accounts integration:** Rent Payment creates a Sales Invoice and Payment Entry, and Expense creates a Purchase Invoice or Journal Entry. This gives a general ledger, receivables ageing, VAT, deposits as liabilities, and real financial statements per building (as a cost center).
2. **Payment gateway:** online card and bank payments (for example Stripe, Telr or Network International), with automatic reconciliation against the instalment.
3. **Tenant portal:** tenants log in to see their agreement, pay rent, download receipts and raise maintenance requests (Frappe web forms or portal pages).
4. **Notifications:** email, SMS or WhatsApp reminders before the due date and for overdue rent, plus renewal reminders 60 or 30 days before expiry (Frappe Notification and scheduler).
5. **AI assistant:** natural-language questions such as "Which buildings lost occupancy this quarter?", a late-payment risk score per tenant, and auto-triage of maintenance requests by priority.
6. **Hardening:** automated tests (`FrappeTestCase`) for each business rule, an audit trail review, backups, deployment on Frappe Cloud or Docker with HTTPS, and per-payment receipts.
7. **More operations:** Ejari (tenancy contract registration) fields and documents, move-in and move-out inspections, preventive maintenance schedules, and vendor management.

## License

MIT
