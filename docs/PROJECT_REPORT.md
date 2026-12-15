# Helpdesk Ticket Lite – Complete Project Report

## 1. Project Abstract
**Helpdesk Ticket Lite** is a lightweight IT Service Management (ITSM) and helpdesk ticketing application engineered for **Microsoft Power Platform** (Canvas Apps, Microsoft Dataverse, Power Automate, Microsoft Teams, Power BI, and optional Copilot Studio) alongside a fully functional **local reference implementation** built with Python Flask and SQLite (`local-demo/`). The system manages the full support lifecycle—ticket intake with priority-based SLA deadlines, administrator triage and technician assignment, technician resolution updates and comments, automated Teams notifications, post-resolution Customer Satisfaction (CSAT) feedback collection, and interactive analytics—enforcing strict role-based access control across Administrator, Technician, and Requester personas.

---

## 2. Introduction
Organizations frequently manage internal IT incidents across fragmented channels such as ad-hoc emails, chat messages, or verbal requests. Without a centralized system, incidents lose ownership, SLA deadlines go untracked, and leadership lacks visibility into workload or user satisfaction. Helpdesk Ticket Lite delivers a clean, structured, low-code Power Platform architecture paired with a testable local Python/SQLite reference implementation suitable for technical evaluation and production prototyping.

---

## 3. Problem Statement
Informal IT support handling introduces four operational failures:
1. Unrecorded or forgotten support requests with no unique reference ID.
2. Absence of priority-driven SLA targets and overdue visibility.
3. Lack of clear technician accountability and status history.
4. No systematic capture of post-resolution CSAT feedback or resolution-time analytics.

---

## 4. Objectives
- Record IT support requests with validated fields and unique ticket references (`HD-1001`, etc.).
- Automatically calculate priority-based SLA resolution deadlines (`2h`, `4h`, `24h`, `48h`).
- Enforce role-based access control for **Administrators**, **Technicians**, and **Requesters**.
- Notify support staff via Microsoft Teams when new tickets arrive and escalate `Critical` tickets.
- Enable technicians to log comments and transition tickets through `Assigned` → `In Progress` → `Resolved`.
- Collect 1–5 CSAT ratings after resolution while preventing duplicate feedback submissions.
- Visualize ticket volume, SLA compliance, technician workload, CSAT, and actual resolution time in Power BI (and the local Analytics screen).

---

## 5. Scope
The project encompasses:
- **Cloud Power Platform Blueprint (`power-platform/`):** Dataverse schema (`schema.json`), 9-screen Canvas App Power Fx formulas (`formulas.md`), 3 Power Automate flow specifications (`flow-specifications.md`), Power BI DAX measures (`measures.dax`) and dashboard design (`dashboard-spec.md`), and optional Copilot Studio assistant topics (`topic-outline.md`).
- **Local Reference Application (`local-demo/`):** Working Flask + SQLite web app implementing all 9 UI screens, technician management, SLA tracking, hashed passwords, RBAC enforcement, and automated `pytest` tests.
- **Documentation & Testing (`docs/`):** Architecture diagrams, data dictionary, build/deployment guide, test plan, and demo script.

---

## 6. Technology Stack

| Layer | Cloud Power Platform Stack | Local Reference Stack (`local-demo/`) |
|---|---|---|
| User Interface | Microsoft Power Apps (Canvas App) | HTML5, CSS3, JavaScript, Jinja2 |
| Application / Logic | Power Fx | Python 3 + Flask |
| Database | Microsoft Dataverse | SQLite (`PRAGMA foreign_keys = ON`) |
| Workflow Automation | Microsoft Power Automate + Microsoft Teams | Flask route actions + simulated notification flashes |
| Analytics | Microsoft Power BI Desktop (DAX) | Server-computed Analytics dashboard |
| AI Assistant (Optional) | Microsoft Copilot Studio | Specification in `power-platform/copilot-studio/` |
| Testing & VCS | Power Platform Acceptance Checklist | `pytest`, Git, GitHub |

---

## 7. System Architecture
Detailed Mermaid component and sequence diagrams are documented in [ARCHITECTURE.md](./ARCHITECTURE.md). The cloud architecture routes Canvas App interactions into Dataverse, triggers Power Automate flows for Teams alerts, Critical escalations, and CSAT surveys, and surfaces aggregated metrics in Power BI. The local architecture mirrors the exact same domain model and RBAC rules using Flask, `auth.py`, `sla.py`, and SQLite.

---

## 8. Database Design
The system uses three core domain tables (`Tickets`, `Technicians`, `Comments`) plus `users` in the local SQLite reference implementation (Dataverse uses built-in `SystemUser` via `createdby`). Full column definitions, data types, Choice sets, and constraints are specified in [DATA_DICTIONARY.md](./DATA_DICTIONARY.md) and [schema.json](../power-platform/dataverse/schema.json).

---

## 9. Entity Relationships

```mermaid
erDiagram
    USERS ||--o{ TICKETS : "creates (CreatedBy)"
    USERS ||--o| TECHNICIANS : "maps to (UserID)"
    TECHNICIANS ||--o{ TICKETS : "assigned (AssignedTo)"
    TICKETS ||--o{ COMMENTS : "has (TicketID)"
    USERS ||--o{ COMMENTS : "authors (Author)"
```

- **One Technician → Many Tickets** (`Tickets.AssignedTo` lookup to `Technicians`).
- **One Ticket → Many Comments** (`Comments.TicketID` lookup to `Tickets`, cascade delete in SQLite).
- **One User → Many Tickets** (`Tickets.CreatedBy`).

---

## 10. Module Descriptions
1. **Authentication & RBAC Module (`auth.py` / Dataverse Security Roles):** Verifies credentials (`check_password_hash` locally, Microsoft Entra ID in Power Platform) and enforces role and row-ownership rules server-side.
2. **SLA Engine (`sla.py` / Power Fx `DateAdd`):** Maps `Critical` (2h), `High` (4h), `Medium` (24h), and `Low` (48h) to `DueDate`, flags overdue active tickets, and measures actual resolution duration (`ResolvedDate - CreatedDate`) separately.
3. **Ticket Intake & Listing (`app.py` / `scrCreateTicket`, `scrTickets`):** Validates mandatory fields, sets initial status `New`, generates `TicketRef`, and provides search/filter/sort.
4. **Triage & Assignment (`scrAssignTicket`):** Allows Administrators to assign active technicians, adjust priority/status, and dispatch notifications.
5. **Technician Workspace (`scrTechWorkspace`):** Displays assigned queues sorted by urgency/deadline and permits `In Progress` / `Resolved` transitions.
6. **CSAT Feedback (`scrFeedback`):** Captures 1–5 ratings and optional comments exclusively after resolution and blocks duplicate submissions.
7. **Analytics (`analytics.html` / Power BI):** Reports category/priority/status volume, technician workload, average CSAT, SLA compliance %, and average resolution hours (excluding unresolved tickets).

---

## 11. User Roles
- **Administrator:** View all tickets, create/assign tickets, change priority/status, manage technicians, monitor analytics, and review CSAT feedback.
- **Technician:** View assigned tickets, read descriptions/SLAs, add comments, transition assigned tickets (`In Progress` → `Resolved`). Cannot reassign tickets to other technicians.
- **Requester / End User:** Create tickets, search/view only their own tickets, add comments on their tickets, view resolution status, and submit CSAT feedback once after resolution.

---

## 12. Application Workflow
1. **Requester** signs in and submits a new ticket (`Status = New`, SLA `DueDate` computed).
2. **Power Automate (Flow 1)** posts a new-ticket alert to the Microsoft Teams Helpdesk channel.
3. **Administrator** reviews the ticket and assigns an active **Technician** (`Status = Assigned`).
4. **Technician** opens their workspace, adds investigation comments, and updates status to `In Progress`.
5. **Technician** resolves the issue and sets status to `Resolved` (`ResolvedDate` recorded).
6. **Power Automate (Flow 2)** detects `Status = Resolved` with `CSATSent = No` and sends a feedback request.
7. **Requester** submits a 1–5 rating and optional comment (`CSATRating` saved; duplicates blocked).
8. **Administrator** monitors updated KPIs, SLA compliance, and CSAT scores in **Power BI** / **Analytics**.

---

## 13. Power Automate Workflow Explanation
Detailed trigger, action, and loop-prevention specifications are maintained in [flow-specifications.md](../power-platform/flows/flow-specifications.md):
- **Flow 1 (New Ticket Notification):** Triggers on Dataverse row creation (`Tickets`) and posts formatted ticket metadata and SLA deadline to the Teams Helpdesk channel.
- **Flow 2 (Resolution Feedback Request):** Triggers on `Status` modification to `Resolved` when `CSATSent == false`, collects 1–5 rating + comment via Teams adaptive card or email/Forms, updates the ticket, and sets `CSATSent = true` to prevent duplicates.
- **Flow 3 (Optional Critical Ticket Escalation):** Triggers on `Critical` tickets when `ApprovalProcessed == false`, alerts Admin/Helpdesk Lead, runs an approval workflow, and updates `ApprovalProcessed = true` to prevent recursion.

---

## 14. Power BI Dashboard Explanation
Specified in [measures.dax](../power-platform/power-bi/measures.dax) and [dashboard-spec.md](../power-platform/power-bi/dashboard-spec.md):
- **KPI Cards:** `Total Tickets`, `Open Tickets`, `Resolved Tickets`, `Average Resolution Hours`, `Average CSAT`, `SLA Compliance Percentage`, and `SLA Breaches`.
- **Visuals & Slicers:** Category bar chart, Priority donut chart, Status column chart, Technician workload/resolution bar chart, monthly trend line chart, and ticket detail table with slicers for Date, Category, Priority, Status, and Technician.
- **Accuracy Guard:** `Average Resolution Hours` strictly filters `NOT ISBLANK(Tickets[Resolved Date])` so unresolved tickets never skew actual resolution time.

---

## 15. Security Implementation
- **Local Reference App:** Uses `werkzeug.security.generate_password_hash` / `check_password_hash`, `HttpOnly` + `SameSite=Lax` session cookies, environment-loaded `SECRET_KEY` (`.env`), parameterized `?` SQLite queries (preventing SQL injection), input validation, and server-side RBAC decorators (`@login_required`, `@roles_required`, `can_access_ticket()`).
- **Power Platform:** Enforces permissions in Dataverse Security Roles, table ownership, and column security rather than relying on Canvas `Visible` properties; never stores secrets in flows or asks for passwords/MFA codes in Copilot Studio.

---

## 16. Installation Instructions (Windows 10/11 + VS Code)
```powershell
cd d:\personal\Helpdesk_Ticket_Lite\local-demo
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python seed.py
python -m flask --app app run
```
Open `http://127.0.0.1:5000` in a browser. See [local-demo/README.md](../local-demo/README.md) for demo login accounts.

---

## 17. Testing Procedures
- **Automated Local Suite:** Run `python -m pytest -v` inside `local-demo/` to validate login/RBAC, ticket creation, SLA math, search/filtering, assignment, status progression, comments, CSAT duplicate guards, and full end-to-end lifecycle updates.
- **Power Platform Checklist:** Execute `TC01`–`TC18` in [TEST_PLAN.md](./TEST_PLAN.md) against your live Developer environment and record screenshot evidence.

---

## 18. Deployment Instructions
Full cloud provisioning steps (Developer environment, Dataverse solution, CSV import, Canvas App publishing, Power Automate connection references, Power BI Dataverse connection, and Solution `.zip` export) are documented in [POWER_PLATFORM_BUILD.md](./POWER_PLATFORM_BUILD.md).

---

## 19. Limitations
- Live `.msapp`, Dataverse solution `.zip`, and `.pbix` artifacts are tenant-bound and must be created/exported inside your Microsoft Power Platform environment.
- SLA calculations use elapsed wall-clock hours (`2h`, `4h`, `24h`, `48h`) rather than business-hour/holiday calendars.
- Local Flask notifications simulate Teams/email dispatch via flash banners because no external SMTP/Teams webhook is connected in `local-demo/`.

---

## 20. Future Enhancements
- Business-hours and holiday-aware SLA calendars with automatic pause on `Pending Customer`.
- Automated escalation webhooks and audit-trail history table.
- Full knowledge-base article linking inside Copilot Studio.
- Multi-department technician routing rules and email-to-ticket ingestion.

---

## 21. Conclusion
Helpdesk Ticket Lite demonstrates a complete, security-conscious IT helpdesk solution spanning relational data modeling, role-based access control, SLA tracking, low-code Microsoft Power Platform design, workflow automation, analytics, and automated local verification.
