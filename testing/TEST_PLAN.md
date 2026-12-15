# End-to-End Test Plan

Use synthetic records. Record Pass/Fail, test date, and evidence screenshot for each case.

| ID | Test | Steps | Expected result |
|---|---|---|---|
| TC01 | Create ticket | Submit valid title, description, category, priority | Ticket saved in Dataverse |
| TC02 | Required fields | Submit without title | Validation prevents save |
| TC03 | Search | Search for a known ticket title | Matching ticket appears |
| TC04 | Status filter | Select In Progress | Only matching tickets appear |
| TC05 | Priority filter | Select Critical | Only critical tickets appear |
| TC06 | Ticket details | Select a gallery item | Correct details displayed |
| TC07 | Edit ticket | Change description/status and save | Dataverse row updated |
| TC08 | Assign technician | Select a technician | Lookup saved correctly |
| TC09 | Add comment | Submit a comment | Comment linked to selected ticket |
| TC10 | New ticket Teams alert | Create a ticket | One channel notification appears |
| TC11 | Critical approval | Create critical ticket | Approval request is generated |
| TC12 | Approval outcome | Approve/reject test request | Ticket status updated as designed |
| TC13 | Resolve ticket | Change status to Resolved | Resolved timestamp is recorded |
| TC14 | CSAT request | Resolve ticket with requester email | Feedback request sent once |
| TC15 | Save feedback | Submit rating and comment | CSAT values saved to same ticket |
| TC16 | Duplicate prevention | Modify resolved ticket again | No duplicate CSAT request |
| TC17 | SLA | Create tickets at each priority | Due date matches target |
| TC18 | Analytics | Refresh Power BI model | Counts and measures reflect data |

## Acceptance scenario
Create a ticket → assign technician → update status → add comment → resolve → submit feedback → refresh analytics. Save screenshots at each stage.
