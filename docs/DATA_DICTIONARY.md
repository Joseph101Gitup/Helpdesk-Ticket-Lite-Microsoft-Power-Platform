# Data Dictionary & Schema Reference

Canonical machine-readable Dataverse definition: [schema.json](../power-platform/dataverse/schema.json).

Create all tables inside the **Helpdesk Ticket Lite** Dataverse solution. Use Dataverse system columns (`createdon`, `createdby`) for creation audit metadata rather than duplicating them.

---

## 1. Table: `Tickets` (`hdt_Ticket`)

| Field | Logical / Suggested Name | Dataverse Type | SQLite Reference Type | Description |
|---|---|---|---|---|
| TicketID | `hdt_ticketid` / `hdt_TicketNumber` | Uniqueidentifier + AutoNumber (`HD-{SEQNUM:4}`) | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique ticket reference |
| Title | `hdt_Title` | Text (200) | `TEXT NOT NULL` | Short issue summary |
| Description | `hdt_Description` | Multiline Text (4000) | `TEXT NOT NULL` | Detailed issue description |
| Category | `hdt_Category` | Choice | `TEXT NOT NULL` | `Hardware`, `Software`, `Network`, `Access`, `Other` |
| Priority | `hdt_Priority` | Choice | `TEXT NOT NULL` | `Low`, `Medium`, `High`, `Critical` |
| Status | `hdt_Status` | Choice | `TEXT NOT NULL` | `New`, `Assigned`, `In Progress`, `Resolved`, `Closed` |
| CreatedBy | `createdby` | System Lookup (`SystemUser`) | `INTEGER NOT NULL` (FK `users.id`) | Requester user reference |
| AssignedTo | `hdt_AssignedTo` | Lookup (`hdt_Technician`) | `INTEGER` (FK `technicians.TechnicianID`) | Assigned technician |
| CreatedDate | `createdon` | DateTime | `DATETIME NOT NULL` | Creation timestamp |
| DueDate | `hdt_DueDate` | DateTime (User Local) | `DATETIME NOT NULL` | Priority-based SLA deadline |
| ResolvedDate | `hdt_ResolvedDate` | DateTime (User Local) | `DATETIME` | Actual resolution timestamp |
| CSATRating | `hdt_CSATRating` | Whole Number (1–5) | `INTEGER` (`CHECK 1..5`) | Post-resolution satisfaction rating |
| CSATComment | `hdt_CSATComment` | Multiline Text (2000) | `TEXT` | Optional requester feedback |
| CSATSent | `hdt_CSATSent` | Boolean (default `No`) | `INTEGER DEFAULT 0` | Prevents duplicate feedback requests |
| ApprovalProcessed | `hdt_ApprovalProcessed` | Boolean (default `No`) | — | Guard against recursive Critical escalation triggers |

---

## 2. Table: `Technicians` (`hdt_Technician`)

| Field | Logical / Suggested Name | Dataverse Type | SQLite Reference Type | Description |
|---|---|---|---|---|
| TechnicianID | `hdt_technicianid` | Uniqueidentifier | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique technician ID |
| TechnicianName | `hdt_TechnicianName` | Text (120) | `TEXT NOT NULL` | Display name |
| Email | `hdt_Email` | Email (160) | `TEXT UNIQUE NOT NULL` | Work/test email |
| Specialization | `hdt_Specialization` | Text (100) | `TEXT` | e.g., Networking, Hardware, Identity |
| IsActive | `hdt_IsActive` | Boolean (default `Yes`) | `INTEGER NOT NULL DEFAULT 1` | Whether technician can receive new assignments |

Sample seed CSV: [Technicians.csv](../data/Technicians.csv).

---

## 3. Table: `Comments` (`hdt_Comment`)

| Field | Logical / Suggested Name | Dataverse Type | SQLite Reference Type | Description |
|---|---|---|---|---|
| CommentID | `hdt_commentid` | Uniqueidentifier | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique comment ID |
| TicketID | `hdt_Ticket` | Lookup (`hdt_Ticket`, Required) | `INTEGER NOT NULL` (FK `tickets.TicketID`) | Parent ticket |
| Author | `createdby` / `hdt_CommentedBy` | System Lookup + Text | `INTEGER NOT NULL` (FK `users.id`) | Comment author |
| Comment | `hdt_CommentText` | Multiline Text (2000) | `TEXT NOT NULL` | Comment body |
| CreatedDate | `createdon` | DateTime | `DATETIME NOT NULL` | Comment timestamp |

Sample seed CSV: [Comments.csv](../data/Comments.csv).

---

## 4. Entity Relationships & SLA Rules

- `Technicians (1)` → `Tickets (N)` via `Tickets.AssignedTo`
- `Tickets (1)` → `Comments (N)` via `Comments.TicketID`
- `Users (1)` → `Tickets (N)` via `Tickets.CreatedBy`

| Priority | Target Resolution SLA |
|---|---|
| Critical | 2 hours |
| High | 4 hours |
| Medium | 24 hours |
| Low | 48 hours |

---

## 5. Dataverse Security Roles & Access Control

Enforce role-based permissions server-side in Microsoft Dataverse rather than relying on Canvas app `Visible` formulas:

| Security Role | `Tickets` Table | `Technicians` Table | `Comments` Table | Column / Ownership Notes |
|---|---|---|---|---|
| **Helpdesk Administrator** | Organization Read, Create, Write, Assign, Append/AppendTo | Organization Read, Create, Write | Organization Read, Create, Write | Full visibility, technician assignment, priority/status management, and analytics |
| **Helpdesk Technician** | Business Unit or Assigned Read/Write (cannot Assign unless explicitly granted) | Organization Read | Read/Create on accessible tickets | Status progression (`In Progress`, `Resolved`) on assigned records; no unauthorized reassignment |
| **Helpdesk Requester (Basic User)** | **User-owned** Read, Create, Write (restricted) | None or minimal Read | **User / Parent-ticket** Read & Create | Requesters can only view/search their own `CreatedBy` tickets; column security restricts status/assignee fields while allowing post-resolution CSAT submission |
