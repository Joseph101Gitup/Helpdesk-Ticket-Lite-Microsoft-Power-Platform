# 3–5 Minute Demo Script – Helpdesk Ticket Lite

## 0:00–0:30 – Introduction
"Hello, this is **Helpdesk Ticket Lite**, an IT support ticket management system designed for Microsoft Power Platform with a companion local Flask and SQLite reference application."

## 0:30–1:15 – Dashboard & Ticket Listing
Show the Dashboard KPI cards, ticket list, search bar, status/priority/category filters, and SLA deadline indicators.

## 1:15–2:00 – Ticket Creation & SLA
Log in as a Requester and create a sample ticket (e.g., `"Laptop not booting"`, Category: `Hardware`, Priority: `High`). Explain automatic creator capture, initial status `New`, and automatic 4-hour SLA calculation.

## 2:00–2:40 – Notification & Assignment
Show the Teams notification (in Power Platform) and switch to Administrator view to assign a technician (`Assigned` status).

## 2:40–3:20 – Technician Workspace & Resolution
Switch to Technician view, add an investigation comment, move status to `In Progress`, and mark the ticket `Resolved`.

## 3:20–4:00 – CSAT Feedback
Demonstrate the feedback request and submit a 1–5 CSAT rating and comment as the Requester, showing duplicate-submission prevention.

## 4:00–4:40 – Analytics
Open the Analytics view / Power BI dashboard showing volume by category, priority, status, average resolution hours, technician workload, average CSAT, and SLA compliance.

## 4:40–5:00 – Conclusion
Summarize how Dataverse (or SQLite locally), Canvas Apps, Power Automate, Teams, and Power BI form a complete IT helpdesk lifecycle.
