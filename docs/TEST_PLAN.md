# Test Plan – Helpdesk Ticket Lite

> **Reporting Policy:** Do not mark any test as Passed unless it has actually been executed against the target environment and observed passing.

---

## 1. Local Reference App Automated Tests (`local-demo/tests/`)
Target coverage for `pytest`:
1. Successful login (Admin, Technician, Requester) and role-based redirection.
2. Invalid login rejected with error feedback and no session established.
3. Ticket creation with mandatory field validation and automatic priority SLA deadline.
4. Ticket listing sorted by creation date.
5. Ticket search and filtering (status, priority, category).
6. Administrator technician assignment and status update.
7. Technician status progression (`Assigned` → `In Progress` → `Resolved`) and `ResolvedDate` recording.
8. Comment creation linked to ticket and author.
9. Requester CSAT feedback submission (1–5 + comment) and duplicate submission prevention.
10. Unauthorized access protection (Requester blocked from viewing another user's ticket; Technician blocked from reassigning tickets or accessing admin assignment routes).

---

## 2. Power Platform Acceptance Checklist
Execute in your Microsoft Power Platform Developer environment using synthetic test identities. Record Pass/Fail, date, and screenshot evidence.

| ID | Test Case | Steps | Expected Result | Status |
|---|---|---|---|---|
| TC01 | Create ticket | Submit valid title, description, category, priority | Ticket saved in Dataverse with status `New` | Not run |
| TC02 | Required validation | Submit without title or description | Validation prevents save | Not run |
| TC03 | Search | Search for a known ticket title or reference | Matching ticket appears | Not run |
| TC04 | Status filter | Filter by `In Progress` | Only matching tickets appear | Not run |
| TC05 | Priority filter | Filter by `Critical` | Only critical tickets appear | Not run |
| TC06 | Ticket details | Open ticket from gallery | Correct metadata and SLA shown | Not run |
| TC07 | Edit / Update | Update description/status and save | Dataverse row updated | Not run |
| TC08 | Assign technician | Admin assigns active technician | `Assigned To` lookup saved | Not run |
| TC09 | Add comment | Submit a comment on ticket | Comment linked to selected ticket | Not run |
| TC10 | Teams alert | Create a new ticket | One Teams channel alert posted | Not run |
| TC11 | Critical escalation | Create a `Critical` ticket | Escalation / approval triggered once | Not run |
| TC12 | Approval outcome | Approve or reject escalation | Status and `Approval Processed` updated | Not run |
| TC13 | Resolve ticket | Technician sets status to `Resolved` | `Resolved Date` recorded | Not run |
| TC14 | CSAT request | Resolve ticket with requester email | Feedback request sent once | Not run |
| TC15 | Save feedback | Requester submits rating 1–5 + comment | CSAT saved to the ticket row | Not run |
| TC16 | Duplicate CSAT guard | Edit resolved ticket again | No duplicate CSAT request sent | Not run |
| TC17 | SLA calculation | Create tickets at Critical/High/Med/Low | Due date matches 2h/4h/24h/48h | Not run |
| TC18 | Power BI analytics | Refresh Power BI model | Measures & charts reflect Dataverse | Not run |

---

## 3. End-to-End Acceptance Scenario
`Requester creates ticket` → `Administrator receives Teams alert & assigns technician` → `Technician updates status & comments` → `Technician marks ticket Resolved` → `Requester receives feedback request & submits CSAT` → `Administrator views updated Power BI analytics`.
