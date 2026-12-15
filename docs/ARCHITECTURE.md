# System Architecture – Helpdesk Ticket Lite

## 1. Overview
**Helpdesk Ticket Lite** separates its **cloud Microsoft Power Platform implementation** (Dataverse, Canvas Apps, Power Automate, Microsoft Teams, Power BI, and optional Copilot Studio) from its **local reference implementation** (`local-demo/` built with Python Flask, SQLite, HTML5, CSS3, JavaScript, and Jinja2). SQLite is used strictly for local development and evaluation; the cloud Power Platform deployment uses Microsoft Dataverse.

---

## 2. Cloud Power Platform Architecture

```mermaid
flowchart TD
    U[Employee / Requester] --> APP[Power Apps Canvas App]
    T[Technician] --> APP
    A[Administrator] --> APP
    APP --> DV[(Microsoft Dataverse)]
    DV --> TK[Tickets]
    DV --> TECH[Technicians]
    DV --> C[Comments]
    DV --> F1[Power Automate: New Ticket Notification]
    F1 --> TEAMS[Microsoft Teams Helpdesk Channel]
    DV --> F2[Power Automate: Critical Ticket Escalation]
    F2 --> APR[Admin / Helpdesk Lead Approval]
    DV --> F3[Power Automate: Resolution Feedback]
    F3 --> FB[Teams Adaptive Card / Email CSAT]
    FB --> DV
    DV --> PBI[Power BI Analytics]
    BOT[Optional Copilot Studio] --> F4[Authorized Ticket Creation Flow]
    F4 --> DV
```

---

## 3. Local Reference Implementation Architecture

```mermaid
flowchart LR
    B[Browser UI: HTML5 / CSS3 / JS] --> F[Flask App Factory: app.py]
    F --> AUTH[RBAC & Session Auth: auth.py]
    F --> SLA[SLA Engine: sla.py]
    F --> DB[(SQLite: instance/helpdesk.db)]
    DB --> T1[users]
    DB --> T2[technicians]
    DB --> T3[tickets]
    DB --> T4[comments]
```

---

## 4. End-to-End Ticket Lifecycle Sequence

```mermaid
sequenceDiagram
    actor Req as Requester
    participant App as Canvas App / Flask UI
    participant DB as Dataverse / SQLite
    participant Flow as Power Automate
    participant Teams as Microsoft Teams
    actor Admin as Administrator
    actor Tech as Technician
    participant BI as Power BI / Analytics

    Req->>App: 1. Submit ticket (Title, Category, Priority, Description)
    App->>DB: Save row (Status=New, DueDate=Created + SLA)
    DB-->>Flow: Trigger New Ticket Notification
    Flow-->>Teams: 2. Post alert to Helpdesk channel
    Admin->>App: 3. Select active technician & assign
    App->>DB: Update AssignedTo, Status=Assigned
    Tech->>App: 4. Open workspace, post comment, set In Progress
    App->>DB: Save comment & status update
    Tech->>App: 5. Mark ticket Resolved
    App->>DB: Set Status=Resolved, ResolvedDate=Now
    DB-->>Flow: Trigger CSAT Flow (CSATSent == No)
    Flow-->>Req: 6. Send 1-5 feedback request
    Req->>App: 7. Submit CSAT Rating & Comment
    App->>DB: Save CSAT (guard against duplicates)
    Admin->>BI: 8. Refresh & review KPIs, SLA %, CSAT
```

---

## 5. Role-Based Access Boundaries
- **Administrator:** Full ticket visibility, technician assignment, priority/status management, technician roster maintenance, analytics.
- **Technician:** Assigned tickets, comments, status progression (`In Progress` → `Resolved`), SLA deadline tracking. Blocked from reassigning tickets to others.
- **Requester / End User:** Create tickets, search/view only their own tickets (`CreatedBy == current user`), comment, and submit post-resolution CSAT feedback once.

In Dataverse, permissions are enforced with Dataverse Security Roles, record ownership, and column security. In `local-demo/`, permissions are enforced server-side via `@login_required`, `@roles_required(...)`, and `can_access_ticket()` in [auth.py](../local-demo/auth.py).
