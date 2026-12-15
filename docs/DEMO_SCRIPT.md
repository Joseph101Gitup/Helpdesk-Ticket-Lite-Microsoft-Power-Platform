# 3–5 Minute Demo Script – Helpdesk Ticket Lite

This script walks through all **8 steps of the ticket lifecycle** in both the **Local Flask + SQLite Demo** (`http://127.0.0.1:5000`) and the **Microsoft Power Platform** cloud build.

---

## 0:00–0:30 – Step 0: Introduction & Architecture
- **Narration:** *"Hello, this is **Helpdesk Ticket Lite**, an IT helpdesk management system built for Microsoft Power Platform (Dataverse, Canvas Apps, Power Automate, Teams, Power BI) alongside a working local Flask + SQLite reference application."*
- **Show:** [ARCHITECTURE.md](./ARCHITECTURE.md) diagram or the Login screen.

## 0:30–1:15 – Step 1: Requester Logs In & Creates Ticket
- **Local Demo:** Sign in as `demo.user` (`HelpdeskDemo!2026`). Show **Dashboard** KPIs and **Tickets** search/filters. Click **+ New Ticket**, create `"Laptop not booting"` (`Category: Hardware`, `Priority: High`), and submit.
- **Power Platform:** Open `Helpdesk Ticket App` → `scrCreateTicket`, submit the same ticket.
- **Highlight:** Automatic creator capture, `Status = New`, unique reference (`HD-xxxx`), and automatic **4-hour SLA** calculation.

## 1:15–1:45 – Step 2: Administrator Receives Notification
- **Power Platform:** Open the **Microsoft Teams** `IT Helpdesk` channel to show **Flow 1**'s automated alert containing ticket reference, title, priority, requester, and SLA deadline.
- **Local Demo:** Point out the simulated notification banner on assignment/status updates.

## 1:45–2:20 – Step 3: Administrator Assigns Technician
- **Local Demo:** Sign in as `admin`, open the new ticket, click **Assign / Manage**, select `Arun Kumar` (active Hardware technician), confirm `Status = Assigned`, and click **Save Assignment & Notify**.
- **Power Platform:** Navigate to `scrAssignTicket`, select `Arun Kumar`, and save to Dataverse.

## 2:20–3:05 – Steps 4 & 5: Technician Investigates, Comments & Resolves
- **Local Demo:** Sign in as `arun.demo` (auto-redirected to **Technician Workspace**). Open the ticket, add comment `"Inspected power rail and replaced faulty AC adapter."`, click **Mark In Progress**, then click **Mark Resolved**.
- **Power Platform:** Open `scrTechWorkspace`, add a comment on `scrTicketDetails`, and click **Mark Resolved** (recording `Resolved Date`).

## 3:05–3:45 – Steps 6 & 7: User Receives Feedback Request & Submits CSAT
- **Power Platform:** Show **Flow 2** (`Resolution Feedback Request`) delivering the Teams adaptive card / feedback form once (`CSATSent = Yes` guard).
- **Local Demo:** Sign back in as `demo.user`, open the resolved ticket, click **Submit Feedback**, select rating `5 – Very Satisfied` with comment `"Fast turnaround!"`, and submit. Re-visit `/feedback` to demonstrate duplicate-submission prevention.

## 3:45–4:35 – Step 8: Administrator Reviews Analytics
- **Local Demo:** Sign in as `admin` → **Analytics** (`/analytics`). Show total/open/resolved counts, category/priority/status breakdowns, **Average Resolution Hours** (excluding unresolved tickets), **Technician Workload**, **Average CSAT**, and **SLA Compliance %**.
- **Power Platform:** Open **Power BI** (`Helpdesk Ticket Analytics`), refresh the Dataverse model, and demonstrate interactive slicers.

## 4:35–5:00 – Conclusion
- **Narration:** *"Helpdesk Ticket Lite delivers end-to-end ticket tracking, SLA accountability, role-based security, automated Teams workflows, and actionable analytics."*
