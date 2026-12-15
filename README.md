# Helpdesk Ticket Lite
A Microsoft Power Platform mini-project for IT helpdesk ticket intake, assignment, resolution, feedback, and analytics.

## Components
- Microsoft Dataverse: Tickets, Technicians, Comments
- Power Apps Canvas App: Browse, Details, Create/Edit
- Power Automate: New-ticket Teams notification, critical-ticket approval, resolution CSAT
- Power BI: Ticket volume, priority, status, resolution time, SLA breaches
- Optional Copilot Studio: FAQ assistant and ticket creation

## Important deployment note
This package is a complete implementation kit: schema, sample data, formulas, flow specifications, DAX, documentation, and test cases. It is **not** a pre-exported `.msapp` or Dataverse solution. Those artifacts must be created/exported inside your Microsoft Power Platform environment because they depend on your tenant, environment, connection references, table logical names, and licensing.

## Recommended build order
1. Create a Power Platform Developer environment with Dataverse.
2. Create a solution named `Helpdesk Ticket Lite`.
3. Create tables and relationships using `docs/DATAVERSE_SCHEMA.md`.
4. Import sample CSVs from `data/`.
5. Build the Canvas app using `power-apps/POWER_FX_FORMULAS.md`.
6. Create flows using `power-automate/FLOW_BUILD_GUIDE.md`.
7. Build Power BI report using `power-bi/DAX_MEASURES.md`.
8. Run `testing/TEST_PLAN.md`.
9. Export your solution from Power Apps and add the exported ZIP to your final submission.

## Contents
- `docs/`: project report, architecture, database schema, setup/deployment guide
- `data/`: sample CSVs
- `power-apps/`: screen design and formulas
- `power-automate/`: flow specifications
- `power-bi/`: DAX measures and dashboard design
- `testing/`: end-to-end test plan
- `submission/`: email template and demo script
- `assets/`: architecture diagram (Mermaid source)

## Suggested GitHub repository
`helpdesk-ticket-lite`

## Security
Use test identities and synthetic data. Do not commit passwords, access tokens, connection secrets, real employee personal data, or environment URLs containing sensitive tenant details.
