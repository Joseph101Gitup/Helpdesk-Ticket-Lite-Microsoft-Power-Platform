# Setup and Deployment Guide

## Prerequisites
- Eligible Microsoft work/school account.
- Power Apps Developer Plan or other suitable Power Apps/Dataverse entitlement.
- Dataverse-enabled development environment.
- Access to Microsoft Teams for Teams notification demo.
- Power BI Desktop for local report authoring.

## A. Create environment and solution
1. Sign in at https://make.powerapps.com/.
2. Select or create a Developer environment with Dataverse.
3. Open Solutions → New solution.
4. Display name: Helpdesk Ticket Lite.
5. Name: HelpdeskTicketLite.
6. Version: 1.0.0.0.
7. Create the three tables using `DATAVERSE_SCHEMA.md`.

## B. Import sample data
1. Open each Dataverse table.
2. Choose Edit data or the available import option.
3. Import the matching CSV in `../data/`.
4. Create technician rows first.
5. Assign lookup fields after the related records exist.
6. Verify choice values map correctly.

## C. Build Canvas app
1. Open the solution.
2. New → App → Canvas app.
3. Create a tablet app named Helpdesk Ticket App.
4. Add Tickets, Technicians, and Comments as data sources.
5. Create screens `scrBrowse`, `scrDetails`, and `scrEdit`.
6. Follow `../power-apps/SCREEN_DESIGN.md` and `../power-apps/POWER_FX_FORMULAS.md`.
7. Save and publish.

## D. Build flows
Follow `../power-automate/FLOW_BUILD_GUIDE.md`. Create connection references as required. Test each flow with a new test ticket.

## E. Build Power BI report
1. Open Power BI Desktop.
2. Get Data → Microsoft Dataverse.
3. Connect to your environment URL.
4. Load Tickets, Technicians, and Comments.
5. Add measures from `../power-bi/DAX_MEASURES.md`.
6. Build visuals from `../power-bi/DASHBOARD_SPEC.md`.
7. Save as `Helpdesk_Analytics.pbix`.

## F. Export solution
1. In Power Apps, open Solutions.
2. Select Helpdesk Ticket Lite.
3. Choose Export solution.
4. For a first submission, export as Unmanaged unless your evaluator requests Managed.
5. Include required components and connection references.
6. Download the ZIP and place it in your submission package/repository.
7. Do not publish secrets or personal data.

## G. Final checks
- App is saved and published.
- Flows are enabled and tested.
- Teams channel notification works.
- CSAT values are saved to the correct ticket.
- Power BI visuals show sample data.
- Screenshots and demo video are captured.
