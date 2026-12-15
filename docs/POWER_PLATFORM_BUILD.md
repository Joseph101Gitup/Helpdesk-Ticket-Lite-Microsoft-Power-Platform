# Power Platform Build & Deployment Guide

## Prerequisites
- Eligible Microsoft work or school account.
- Power Apps Developer Plan (or valid Power Apps + Dataverse licensing).
- Microsoft Teams access for channel notifications and adaptive cards.
- Power BI Desktop (Windows) for report authoring.

---

## A. Create Developer Environment & Solution
1. Sign in at `https://make.powerapps.com/`.
2. Open **Environments** and create or select a **Developer environment** with **Dataverse** enabled.
3. Navigate to **Solutions → New solution**:
   - **Display Name:** `Helpdesk Ticket Lite`
   - **Name:** `HelpdeskTicketLite`
   - **Publisher Prefix:** `hdt`
   - **Version:** `1.0.0.0`

---

## B. Create Dataverse Tables & Security Roles
1. Inside the solution, create `Technicians`, `Tickets`, and `Comments` using [schema.json](../power-platform/dataverse/schema.json) and [DATA_DICTIONARY.md](./DATA_DICTIONARY.md).
2. Create global or local Choice sets for `Category`, `Priority`, and `Status`.
3. Create Lookup columns:
   - `Tickets.Assigned To` → `Technicians`
   - `Comments.Ticket` → `Tickets`
4. Configure Dataverse Security Roles for **Administrator**, **Technician**, and **Requester** so access restrictions are enforced server-side.
5. Import sample data from `../data/` in dependency order:
   1. `Technicians.csv`
   2. `Tickets.csv`
   3. `Comments.csv`

---

## C. Build & Publish the Canvas App
1. Inside the solution: **New → App → Canvas app** (Tablet layout, name: `Helpdesk Ticket App`).
2. Add Dataverse tables `Tickets`, `Technicians`, and `Comments` as data sources.
3. Build screens and bind Power Fx expressions using [formulas.md](../power-platform/power-fx/formulas.md).
4. **Save** and **Publish** the app.

---

## D. Configure Power Automate & Microsoft Teams
1. Inside the solution: **New → Automation → Cloud flow → Automated**.
2. Create connection references for **Microsoft Dataverse** and **Microsoft Teams** (plus **Approvals** / **Office 365 Outlook** if used).
3. Implement Flow 1 (New Ticket Notification), Flow 2 (Resolution Feedback Request), and Optional Flow 3 (Critical Ticket Escalation) from [flow-specifications.md](../power-platform/flows/flow-specifications.md).
4. Turn on every flow and validate with test tickets in **Run history**.

---

## E. Connect Power BI Desktop
1. Open **Power BI Desktop** → **Get Data → Microsoft Dataverse**.
2. Enter your Dataverse environment URL and authenticate.
3. Load `Tickets`, `Technicians`, and `Comments`.
4. Add DAX measures from [measures.dax](../power-platform/power-bi/measures.dax) and build visuals from [dashboard-spec.md](../power-platform/power-bi/dashboard-spec.md).
5. Save locally as `Helpdesk_Analytics.pbix` (ignored by `.gitignore` unless explicitly shared cleanly without secrets).

---

## F. Optional Copilot Studio Integration
1. Open `https://copilotstudio.microsoft.com/` in the same environment.
2. Create `Helpdesk Lite Assistant` and implement the topics in [topic-outline.md](../power-platform/copilot-studio/topic-outline.md).

---

## G. Export Power Platform Solution
1. In **Solutions**, select `Helpdesk Ticket Lite`.
2. Run **Publish all customizations**.
3. Choose **Export solution** (Unmanaged for initial submission/review, or Managed if required).
4. Store the exported `.zip` outside secret-bearing files and never commit credentials or tenant tokens.
