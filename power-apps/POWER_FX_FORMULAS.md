# Power Fx Formula Reference

Important: Dataverse logical names, display names, choice namespaces, and lookup primary-key names vary by environment. Add the tables in the app first and use IntelliSense to select the actual generated names. The examples below assume the table display names are Tickets, Technicians, and Comments.

## Browse screen

### Status dropdown Items
```powerfx
["All", "New", "Assigned", "In Progress", "Pending", "Resolved", "Closed"]
```

### Priority dropdown Items
```powerfx
["All", "Low", "Medium", "High", "Critical"]
```

### Gallery Items – starter pattern
For Choice fields, the exact comparison syntax depends on your generated Dataverse option set. A robust approach is to use ComboBoxes populated from the actual choice options and compare records.

```powerfx
SortByColumns(
    Filter(
        Tickets,
        IsBlank(txtSearch.Text) ||
        StartsWith(Title, txtSearch.Text)
    ),
    "createdon",
    SortOrder.Descending
)
```

Add status and priority predicates after confirming the exact choice syntax in IntelliSense. Do not compare Dataverse Choice fields to arbitrary text strings.

### Gallery OnSelect
```powerfx
Set(varSelectedTicket, ThisItem);
Navigate(scrDetails, ScreenTransition.Fade)
```

### New Ticket button OnSelect
```powerfx
Set(varSelectedTicket, Blank());
NewForm(frmTicket);
Navigate(scrEdit, ScreenTransition.Fade)
```

## Details screen

### Display form
- DataSource: Tickets
- Item: varSelectedTicket

### Edit button
```powerfx
EditForm(frmTicket);
Navigate(scrEdit, ScreenTransition.Fade)
```

### Comments gallery Items
```powerfx
Filter(Comments, Ticket = varSelectedTicket)
```
If the lookup comparison is not accepted, select the lookup relationship field through IntelliSense and compare its record reference to `varSelectedTicket`.

### Add comment button
```powerfx
Patch(
    Comments,
    Defaults(Comments),
    {
        'Comment Text': txtComment.Text,
        'Commented By': User().FullName,
        'Comment Date': Now(),
        Ticket: varSelectedTicket
    }
);
Reset(txtComment);
Refresh(Comments);
Notify("Comment added successfully", NotificationType.Success)
```
Replace display names with the actual column names in your environment.

## Edit screen

### Save button
```powerfx
SubmitForm(frmTicket)
```

### Form OnSuccess
```powerfx
Notify("Ticket saved successfully", NotificationType.Success);
Refresh(Tickets);
Set(varSelectedTicket, frmTicket.LastSubmit);
Navigate(scrBrowse, ScreenTransition.Fade)
```

### Form OnFailure
```powerfx
Notify(
    "Unable to save ticket: " & frmTicket.Error,
    NotificationType.Error
)
```

### Cancel button
```powerfx
ResetForm(frmTicket);
Back()
```

## KPI formulas
```powerfx
CountRows(Tickets)
```
For open tickets, use the actual Dataverse Status Choice options:
```powerfx
CountIf(
    Tickets,
    Status <> 'Status (Tickets)'.Resolved &&
    Status <> 'Status (Tickets)'.Closed
)
```
The option-set namespace shown by IntelliSense may differ.

## SLA due date – use in the Due Date data card Update property
Illustrative example if `drpPriority` returns text:
```powerfx
Switch(
    drpPriority.Selected.Value,
    "Critical", DateAdd(Now(), 2, TimeUnit.Hours),
    "High", DateAdd(Now(), 4, TimeUnit.Hours),
    "Medium", DateAdd(Now(), 24, TimeUnit.Hours),
    "Low", DateAdd(Now(), 48, TimeUnit.Hours),
    DateAdd(Now(), 24, TimeUnit.Hours)
)
```
For a Dataverse Choice field, use the actual choice value selected in the form. Do not overwrite a manually entered Due Date unless that is the intended UX.
