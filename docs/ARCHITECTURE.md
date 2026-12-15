# System Architecture – Helpdesk Ticket Lite

## 1. Overview
**Helpdesk Ticket Lite** separates its **cloud Microsoft Power Platform implementation** (Dataverse + Canvas Apps + Power Automate + Teams + Power BI + optional Copilot Studio) from its **local reference implementation** (`local-demo/` using Python Flask + SQLite). SQLite is strictly for local development and evaluation; the cloud Power Platform deployment uses Microsoft Dataverse.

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

## 3. End-to-End Ticket Lifecycle

```mermaid
flowchart LR
    S1[1. User Creates Ticket] --> S2[2. Admin Notified via Teams]
    S2 --> S3[3. Admin Assigns Technician]
    S3 --> S4[4. Technician Investigates & Comments]
    S4 --> S5[5. Technician Marks Resolved]
    S5 --> S6[6. User Receives CSAT Request]
    S6 --> S7[7. User Submits 1-5 Rating]
    S7 --> S8[8. Admin Reviews Power BI Analytics]
```

## 4. Role-Based Access Boundaries
- **Administrator:** Full ticket visibility, technician assignment, priority/status management, technician roster maintenance, analytics.
- **Technician:** Assigned tickets, comments, status progression (`Assigned` → `In Progress` → `Resolved`), SLA deadline tracking.
- **Requester / End User:** Create tickets, search/view only their own tickets, comment, and submit post-resolution CSAT feedback once.

In Dataverse, permissions are enforced with Dataverse Security Roles, table ownership, and column security rather than Canvas UI visibility alone.
