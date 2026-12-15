# Canvas App Screen Design

## App properties
- App name: Helpdesk Ticket App
- Layout: Tablet
- Theme: light, navy sidebar, blue primary actions
- Screens: scrBrowse, scrDetails, scrEdit

## scrBrowse – Browse Tickets
Controls:
- Header label: Helpdesk Ticket Lite
- Text input: txtSearch
- Dropdown/ComboBox: drpStatus
- Dropdown/ComboBox: drpPriority
- Gallery: galTickets
- Button: btnNewTicket
- KPI labels: Total, Open, In Progress, Resolved

Gallery fields:
- Title
- Category
- Priority
- Status
- Due Date
- Assigned technician

OnSelect:
Set(varSelectedTicket, ThisItem); Navigate(scrDetails, ScreenTransition.Fade)

New button:
Set(varSelectedTicket, Blank()); NewForm(frmTicket); Navigate(scrEdit, ScreenTransition.Fade)

## scrDetails – Ticket Details
- Display form: frmDetails
- Comments gallery: galComments
- Text input: txtComment
- Button: btnAddComment
- Button: btnEdit
- Button: btnBack

## scrEdit – Create/Edit
- Edit form: frmTicket
- Include Title, Description, Category, Priority, Status, Assigned To, Due Date.
- Save button: SubmitForm(frmTicket)
- Cancel button: ResetForm(frmTicket); Back()

## UX recommendations
- Show priority and status as colored badges.
- Disable Save when required fields are missing.
- Show success/error notifications.
- Keep requester and technician experiences clear.
- For production, implement role-specific security in Dataverse; hiding controls alone is not security.
