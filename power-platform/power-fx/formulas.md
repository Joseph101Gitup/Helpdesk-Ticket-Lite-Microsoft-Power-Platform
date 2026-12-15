# Power Apps Canvas App – Screen Design & Power Fx Formulas

> **Important:** Dataverse logical names, display names, choice namespaces, and lookup column names vary by environment and publisher prefix. Add `Tickets`, `Technicians`, and `Comments` to the app first and use Power Apps IntelliSense to confirm exact identifiers.

---

## App Properties & Theme
- **App Name:** Helpdesk Ticket App
- **Layout:** Tablet (16:9 responsive containers)
- **Theme:** Light canvas (`#FFFFFF` / `#F8FAFC`), Navy sidebar (`#0F172A`), Primary blue actions (`#2563EB`)
- **Recommended Screens:**
  - `scrLogin` / `scrWelcome` – Entra ID identity verification and role-based landing redirect (Canvas Apps use Microsoft Entra SSO rather than storing passwords)
  - `scrDashboard` – KPI cards, category/priority summaries, recent tickets
  - `scrTickets` – Searchable, filterable, sortable ticket gallery
  - `scrCreateTicket` – Validated intake form with automatic SLA due date
  - `scrTicketDetails` – Ticket metadata, SLA countdown, and comment thread
  - `scrAssignTicket` – Admin-only technician assignment and priority/status update
  - `scrTechWorkspace` – Technician queue, SLA deadlines, and resolution workflow
  - `scrFeedback` – Requester CSAT rating (1–5) and comment form
  - `scrAnalytics` – Summary KPIs, category/priority/status aggregations, CSAT, and embedded Power BI tile

> **Security Note:** Enforce role-based access in Dataverse security roles (owner/team permissions and column security). Canvas `Visible` / `DisplayMode` checks improve UX only and are not a security boundary.

---

## 1. App OnStart & Role Routing (`scrLogin` / `App.OnStart`)
Canvas Apps authenticate via Microsoft Entra ID (`User()`). Determine role context on startup and route users appropriately:
```powerfx
Set(varCurrentUser, User());
Set(
    varTechRecord,
    LookUp(Technicians, Lower(Email) = Lower(varCurrentUser.Email) && 'Is Active' = true)
);
Set(varIsTechnician, !IsBlank(varTechRecord));
// Check admin team/roster or Dataverse security role membership
Set(varIsAdmin, varCurrentUser.Email in colAdminEmails);

// btnContinue.OnSelect (on scrLogin / welcome screen)
If(
    varIsTechnician && !varIsAdmin,
    Navigate(scrTechWorkspace, ScreenTransition.Fade),
    Navigate(scrDashboard, ScreenTransition.Fade)
)
```

---

## 2. Dashboard Screen (`scrDashboard`)

### KPI Cards
```powerfx
// Total Tickets
CountRows(Tickets)

// New Tickets
CountIf(Tickets, Status = 'Status (Tickets)'.New)

// Assigned Tickets
CountIf(Tickets, Status = 'Status (Tickets)'.Assigned)

// In Progress Tickets
CountIf(Tickets, Status = 'Status (Tickets)'."In Progress")

// Resolved Tickets
CountIf(Tickets, Status = 'Status (Tickets)'.Resolved)

// Closed Tickets
CountIf(Tickets, Status = 'Status (Tickets)'.Closed)

// High / Critical Open Tickets
CountIf(
    Tickets,
    (Priority = 'Priority (Tickets)'.High || Priority = 'Priority (Tickets)'.Critical) &&
    Status <> 'Status (Tickets)'.Resolved &&
    Status <> 'Status (Tickets)'.Closed
)
```

---

## 3. Ticket Listing Screen (`scrTickets`)

### Filter Dropdowns
```powerfx
// drpStatus.Items
Choices('Status (Tickets)')

// drpPriority.Items
Choices('Priority (Tickets)')

// drpCategory.Items
Choices('Category (Tickets)')
```

### Gallery Items (`galTickets.Items`)
```powerfx
SortByColumns(
    Filter(
        Tickets,
        (IsBlank(txtSearch.Text) ||
         StartsWith(Title, txtSearch.Text) ||
         StartsWith('Ticket Reference', txtSearch.Text)) &&
        (IsBlank(drpStatus.Selected) || Status = drpStatus.Selected.Value) &&
        (IsBlank(drpPriority.Selected) || Priority = drpPriority.Selected.Value) &&
        (IsBlank(drpCategory.Selected) || Category = drpCategory.Selected.Value)
    ),
    "createdon",
    If(varSortDesc, SortOrder.Descending, SortOrder.Ascending)
)
```

### Gallery OnSelect
```powerfx
Set(varSelectedTicket, ThisItem);
Navigate(scrTicketDetails, ScreenTransition.Fade)
```

### New Ticket Button OnSelect
```powerfx
Set(varSelectedTicket, Blank());
NewForm(frmCreateTicket);
Navigate(scrCreateTicket, ScreenTransition.Fade)
```

---

## 4. Create Ticket Screen (`scrCreateTicket`)

### SLA Due Date Calculation (`Due Date` DataCard `Update` property)
```powerfx
Switch(
    drpCreatePriority.Selected.Value,
    'Priority (Tickets)'.Critical, DateAdd(Now(), 2, TimeUnit.Hours),
    'Priority (Tickets)'.High,     DateAdd(Now(), 4, TimeUnit.Hours),
    'Priority (Tickets)'.Medium,   DateAdd(Now(), 24, TimeUnit.Hours),
    'Priority (Tickets)'.Low,      DateAdd(Now(), 48, TimeUnit.Hours),
    DateAdd(Now(), 24, TimeUnit.Hours)
)
```

### Default Status (`Status` DataCard `DefaultSelectedItems`)
```powerfx
['Status (Tickets)'.New]
```

### Submit & Validation (`btnSubmitTicket.OnSelect`)
```powerfx
If(
    IsBlank(Trim(txtTitle.Text)) || IsBlank(Trim(txtDescription.Text)),
    Notify("Title and Description are required.", NotificationType.Warning),
    SubmitForm(frmCreateTicket)
)
```

### Form OnSuccess / OnFailure
```powerfx
// frmCreateTicket.OnSuccess
Notify("Ticket submitted successfully.", NotificationType.Success);
Refresh(Tickets);
Set(varSelectedTicket, frmCreateTicket.LastSubmit);
Navigate(scrTicketDetails, ScreenTransition.Fade)

// frmCreateTicket.OnFailure
Notify("Unable to save ticket: " & frmCreateTicket.Error, NotificationType.Error)
```

---

## 5. Ticket Details Screen (`scrTicketDetails`)

### SLA Remaining / Overdue Indicator (`lblSLAStatus.Text`)
```powerfx
If(
    varSelectedTicket.Status = 'Status (Tickets)'.Resolved || varSelectedTicket.Status = 'Status (Tickets)'.Closed,
    "Completed",
    If(
        Now() > varSelectedTicket.'Due Date',
        "OVERDUE by " & Round(DateDiff(varSelectedTicket.'Due Date', Now(), TimeUnit.Hours), 1) & "h",
        Round(DateDiff(Now(), varSelectedTicket.'Due Date', TimeUnit.Hours), 1) & "h remaining"
    )
)
```

### Comments Gallery (`galComments.Items`)
```powerfx
SortByColumns(
    Filter(Comments, Ticket.Ticket = varSelectedTicket.Ticket),
    "createdon",
    SortOrder.Ascending
)
```

### Add Comment Button (`btnAddComment.OnSelect`)
```powerfx
If(
    IsBlank(Trim(txtComment.Text)),
    Notify("Please enter a comment before submitting.", NotificationType.Warning),
    Patch(
        Comments,
        Defaults(Comments),
        {
            'Comment': Trim(txtComment.Text),
            'Author Display Name': User().FullName,
            Ticket: varSelectedTicket
        }
    );
    Reset(txtComment);
    Refresh(Comments);
    Notify("Comment added.", NotificationType.Success)
)
```

---

## 6. Ticket Assignment Screen (`scrAssignTicket` – Admin)
```powerfx
// drpTechnician.Items (Active technicians only)
Filter(Technicians, 'Is Active' = true)

// btnAssign.OnSelect
Patch(
    Tickets,
    varSelectedTicket,
    {
        'Assigned To': drpTechnician.Selected,
        Status: 'Status (Tickets)'.Assigned
    }
);
Refresh(Tickets);
Notify("Ticket assigned to " & drpTechnician.Selected.'Technician Name', NotificationType.Success);
Navigate(scrTicketDetails, ScreenTransition.Fade)
```

---

## 7. Technician Workspace (`scrTechWorkspace`)
```powerfx
// galMyAssignedTickets.Items
SortByColumns(
    Filter(
        Tickets,
        Lower('Assigned To'.Email) = Lower(User().Email) &&
        Status <> 'Status (Tickets)'.Closed
    ),
    "hdt_duedate",
    SortOrder.Ascending
)

// btnMarkResolved.OnSelect
Patch(
    Tickets,
    varSelectedTicket,
    {
        Status: 'Status (Tickets)'.Resolved,
        'Resolved Date': Now()
    }
);
Refresh(Tickets);
Notify("Ticket marked as Resolved.", NotificationType.Success)
```

---

## 8. Feedback Screen (`scrFeedback` – Requester CSAT)
Prevent duplicate submissions by checking `IsBlank(varSelectedTicket.'CSAT Rating')`:
```powerfx
// btnSubmitCSAT.DisplayMode
If(
    IsBlank(varSelectedTicket.'CSAT Rating') &&
    (varSelectedTicket.Status = 'Status (Tickets)'.Resolved || varSelectedTicket.Status = 'Status (Tickets)'.Closed),
    DisplayMode.Edit,
    DisplayMode.Disabled
)

// btnSubmitCSAT.OnSelect
Patch(
    Tickets,
    varSelectedTicket,
    {
        'CSAT Rating': Value(drpRating.Selected.Value),
        'CSAT Comment': Trim(txtCSATComment.Text)
    }
);
Refresh(Tickets);
Notify("Thank you for your feedback!", NotificationType.Success);
Navigate(scrTicketDetails, ScreenTransition.Fade)
```

---

## 9. Analytics Screen (`scrAnalytics` – Admin)
Display summary metrics directly from Dataverse alongside an embedded Power BI tile connected to `Helpdesk Ticket Analytics`:
```powerfx
// Resolved tickets table for duration calculations (excludes unresolved tickets)
ClearCollect(
    colResolvedTickets,
    Filter(
        Tickets,
        (Status = 'Status (Tickets)'.Resolved || Status = 'Status (Tickets)'.Closed) &&
        !IsBlank('Resolved Date')
    )
);

// Average Resolution Hours (lblAvgResolution.Text)
Round(
    Average(
        colResolvedTickets,
        DateDiff(CreatedOn, 'Resolved Date', TimeUnit.Minutes) / 60
    ),
    2
) & " hrs"

// Average CSAT Score (lblAvgCSAT.Text)
Round(
    Average(Filter(Tickets, !IsBlank('CSAT Rating')), 'CSAT Rating'),
    2
) & " / 5"

// SLA Compliance % (lblSLACompliance.Text)
With(
    {
        varMetCount: CountIf(colResolvedTickets, 'Resolved Date' <= 'Due Date'),
        varTotalResolved: CountRows(colResolvedTickets)
    },
    If(
        varTotalResolved = 0,
        "N/A",
        Round(100 * varMetCount / varTotalResolved, 1) & "%"
    )
)

// Category Breakdown Gallery (galCategorySummary.Items)
ForAll(
    Choices('Category (Tickets)') As cat,
    {
        CategoryName: cat.Value,
        TicketCount: CountIf(Tickets, Category = cat.Value)
    }
)

// Technician Workload Gallery (galTechWorkload.Items)
ForAll(
    Filter(Technicians, 'Is Active' = true) As tech,
    {
        TechnicianName: tech.'Technician Name',
        OpenCount: CountIf(
            Tickets,
            'Assigned To'.Technician = tech.Technician &&
            Status <> 'Status (Tickets)'.Resolved &&
            Status <> 'Status (Tickets)'.Closed
        ),
        ResolvedCount: CountIf(
            Tickets,
            'Assigned To'.Technician = tech.Technician &&
            (Status = 'Status (Tickets)'.Resolved || Status = 'Status (Tickets)'.Closed)
        )
    }
)
```
> **Power BI Tile Control:** Insert a **Power BI tile** (`Controls → Charts → Power BI tile`) on `scrAnalytics` and bind `Workspace`, `Dashboard`, and `Tile` to the published Power BI workspace report built from `power-platform/power-bi/measures.dax`.
