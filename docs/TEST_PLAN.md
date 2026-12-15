# Test Plan – Helpdesk Ticket Lite

> **Reporting Policy:** Do not mark any test as Passed unless it has actually been executed against the target environment and observed passing.

---

## 1. Local Reference App Automated Tests (`local-demo/tests/`)

**Executed:** `2026-12-15` via `.\.venv\Scripts\python.exe -m pytest -v` in `local-demo/`  
**Result:** **`12 passed in 24.39s`**

| Test Function | Coverage | Observed Result |
|---|---|---|
| `test_successful_login_and_role_redirection` | Admin/Requester → `/dashboard`, Technician → `/technician` | PASSED |
| `test_invalid_login_rejected` | Invalid password returns HTTP 401 and blocks `/dashboard` | PASSED |
| `test_create_ticket_validation_and_sla` | Mandatory validation (`400`), `Status=New`, `HD-` ref, +2h Critical SLA | PASSED |
| `test_ticket_listing_search_and_filtering` | Search by title, filter by status, priority, category | PASSED |
| `test_admin_assigns_technician_and_technician_updates_status_and_comments` | Admin assignment flash, tech workspace, comment, `In Progress` → `Resolved` | PASSED |
| `test_feedback_submission_and_duplicate_prevention` | Blocks pre-resolution CSAT (`400`), saves 1–5 CSAT, blocks duplicate (`400`) | PASSED |
| `test_rbac_and_unauthorized_access_restrictions` | Cross-requester `403`, cross-technician `403`, role escalation `403`/`400` | PASSED |
| `test_end_to_end_lifecycle_updates_admin_analytics` | Full 8-step lifecycle reflected on `/analytics` | PASSED |
| `test_sla_metrics_overdue_and_resolution_duration` | Overdue flagging and separate actual resolution hours | PASSED |
| `test_init_db_enables_foreign_keys_and_creates_tables` | `PRAGMA foreign_keys = ON`, schema tables, FK enforcement | PASSED |
| `test_seed_database_loads_users_csv_and_is_idempotent` | Password hashing, 7 users / 4 technicians / 8 tickets / 3 comments, idempotency | PASSED |
| `test_sla_due_date_calculation` | Critical (2h), High (4h), Medium (24h), Low (48h) targets | PASSED |

### Live Local HTTP Server End-to-End Verification (`http://127.0.0.1:5055`)
Executed against the running Flask development server on `2026-12-15` using authenticated HTTP sessions:
```text
Step 1 Requester created ticket: http://127.0.0.1:5055/tickets/9 status: 200
Step 2 Admin assigned to Arun Kumar: http://127.0.0.1:5055/tickets/9 status: 200
Step 3 Technician commented, In Progress -> Resolved: http://127.0.0.1:5055/tickets/9 status: 200
Step 4 Requester submitted CSAT 5/5 and duplicate was blocked (HTTP 400)
Step 5 Admin verified /analytics: 200
```

> **Browser Screenshots Note:** Automated Chrome DevTools browser connection was attempted on `2026-12-15` and failed because Chrome remote debugging (`DevToolsActivePort`) was not enabled on the local machine. Manual browser screenshots can be captured by running `python -m flask --app app run` and stepping through `docs/DEMO_SCRIPT.md`.

---

## 2. Power Platform Acceptance Checklist
Execute in your live Microsoft Power Platform Developer environment using synthetic test identities. Record Pass/Fail, date, and screenshot evidence (`Not run` until executed inside your Microsoft 365 tenant).

| ID | Test Case | Steps | Expected Result | Status |
|---|---|---|---|---|
| TC01 | Create ticket | Submit valid title, description, category, priority | Ticket saved in Dataverse with status `New` | Not run (requires live tenant) |
| TC02 | Required validation | Submit without title or description | Validation prevents save | Not run (requires live tenant) |
| TC03 | Search | Search for a known ticket title or reference | Matching ticket appears | Not run (requires live tenant) |
| TC04 | Status filter | Filter by `In Progress` | Only matching tickets appear | Not run (requires live tenant) |
| TC05 | Priority filter | Filter by `Critical` | Only critical tickets appear | Not run (requires live tenant) |
| TC06 | Ticket details | Open ticket from gallery | Correct metadata and SLA shown | Not run (requires live tenant) |
| TC07 | Edit / Update | Update description/status and save | Dataverse row updated | Not run (requires live tenant) |
| TC08 | Assign technician | Admin assigns active technician | `Assigned To` lookup saved | Not run (requires live tenant) |
| TC09 | Add comment | Submit a comment on ticket | Comment linked to selected ticket | Not run (requires live tenant) |
| TC10 | Teams alert | Create a new ticket | One Teams channel alert posted | Not run (requires live tenant) |
| TC11 | Critical escalation | Create a `Critical` ticket | Escalation / approval triggered once | Not run (requires live tenant) |
| TC12 | Approval outcome | Approve or reject escalation | Status and `Approval Processed` updated | Not run (requires live tenant) |
| TC13 | Resolve ticket | Technician sets status to `Resolved` | `Resolved Date` recorded | Not run (requires live tenant) |
| TC14 | CSAT request | Resolve ticket with requester email | Feedback request sent once | Not run (requires live tenant) |
| TC15 | Save feedback | Requester submits rating 1–5 + comment | CSAT saved to the ticket row | Not run (requires live tenant) |
| TC16 | Duplicate CSAT guard | Edit resolved ticket again | No duplicate CSAT request sent | Not run (requires live tenant) |
| TC17 | SLA calculation | Create tickets at Critical/High/Med/Low | Due date matches 2h/4h/24h/48h | Not run (requires live tenant) |
| TC18 | Power BI analytics | Refresh Power BI model | Measures & charts reflect Dataverse | Not run (requires live tenant) |

---

## 3. End-to-End Acceptance Scenario
`Requester creates ticket` → `Administrator receives Teams alert & assigns technician` → `Technician updates status & comments` → `Technician marks ticket Resolved` → `Requester receives feedback request & submits CSAT` → `Administrator views updated Power BI analytics`.
