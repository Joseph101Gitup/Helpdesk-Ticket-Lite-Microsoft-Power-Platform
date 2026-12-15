# Dataverse Schema

Create all tables inside the `Helpdesk Ticket Lite` solution. Keep Dataverse-generated primary keys and record ownership columns.

## 1. Technicians
Primary name column: `Technician Name`

| Display name | Suggested schema name | Type | Required / notes |
|---|---|---|---|
| Technician Name | `hdt_TechnicianName` | Text | Required |
| Email | `hdt_Email` | Email | Optional |
| Department | `hdt_Department` | Text | Optional |
| Availability | `hdt_Availability` | Choice | Available, Busy, Offline |
| Phone | `hdt_Phone` | Phone | Optional |

Sample data: see `../data/Technicians.csv`.

## 2. Tickets
Primary name column: `Title` (or retain the default primary name column and rename its display name).

| Display name | Suggested schema name | Type | Required / notes |
|---|---|---|---|
| Title | `hdt_Title` | Text | Required |
| Description | `hdt_Description` | Multiline text | Required |
| Category | `hdt_Category` | Choice | Hardware, Software, Network, Access, Other |
| Priority | `hdt_Priority` | Choice | Low, Medium, High, Critical |
| Status | `hdt_Status` | Choice | New, Assigned, In Progress, Pending, Resolved, Closed |
| Assigned To | `hdt_AssignedTo` | Lookup → Technicians | Optional |
| Due Date | `hdt_DueDate` | Date and time | Use user-local time; include time |
| Resolved On | `hdt_ResolvedOn` | Date and time | Optional |
| CSAT Rating | `hdt_CSATRating` | Whole number | Min 1, max 5 |
| CSAT Comment | `hdt_CSATComment` | Multiline text | Optional |
| CSAT Sent | `hdt_CSATSent` | Yes/No | Default No; prevents duplicate requests |
| Requester Email | `hdt_RequesterEmail` | Email | Useful for sending feedback to requester |
| Requester Name | `hdt_RequesterName` | Text | Optional; Created By is also available |

Use Dataverse system columns `Created On` and `Created By`; do not recreate them.

### Choice values
Category: Hardware, Software, Network, Access, Other.
Priority: Low, Medium, High, Critical.
Status: New, Assigned, In Progress, Pending, Resolved, Closed.

## 3. Comments
Primary name column: `Comment` or default primary name.

| Display name | Suggested schema name | Type | Required / notes |
|---|---|---|---|
| Comment Text | `hdt_CommentText` | Multiline text | Required |
| Commented By | `hdt_CommentedBy` | Text | Use User().FullName in app |
| Comment Date | `hdt_CommentDate` | Date and time | Set to Now() |
| Ticket | `hdt_Ticket` | Lookup → Tickets | Required |

## Relationships
1. Technicians (1) → Tickets (N), via Tickets.Assigned To.
2. Tickets (1) → Comments (N), via Comments.Ticket.

## Notes
- Actual logical/schema names are generated based on your publisher prefix. Use the names shown in your environment.
- A Dataverse Choice field is not plain text in Power Fx. Use the generated option set values or compare selected choice records appropriately.
- For a demo, add at least 8 tickets and 4 technicians.
