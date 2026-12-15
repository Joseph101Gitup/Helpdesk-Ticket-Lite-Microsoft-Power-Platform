# Helpdesk Ticket Lite – Project Report

## 1. Introduction
Helpdesk Ticket Lite is a lightweight IT service-management application built with Microsoft Power Platform. It enables employees to report technical issues, allows technicians to manage assigned work, and captures requester feedback after resolution.

## 2. Problem Statement
IT support requests are often received through informal messages, calls, or email. This makes ownership, prioritization, progress tracking, response time, and user satisfaction difficult to monitor. The proposed system centralizes requests and provides basic workflow automation and analytics.

## 3. Objectives
- Create and track IT support tickets.
- Categorize and prioritize incidents.
- Assign tickets to technicians.
- Record ticket comments and status changes.
- Notify the helpdesk team when a ticket is created.
- Request customer satisfaction feedback after resolution.
- Calculate target due dates using a simple priority-based SLA.
- Visualize ticket volume and resolution performance.

## 4. Scope
The scope includes Dataverse tables, a multi-screen Canvas app (`scrLogin`, `scrDashboard`, `scrTickets`, `scrCreateTicket`, `scrTicketDetails`, `scrAssignTicket`, `scrTechWorkspace`, `scrFeedback`, `scrAnalytics`), two core automation flows, an optional critical-ticket escalation flow, a Power BI report, and a companion local Flask + SQLite reference application. Copilot Studio is an optional extension.

## 5. Technology Stack
| Technology | Responsibility |
|---|---|
| Power Apps Canvas | User interface |
| Dataverse | Relational data storage |
| Power Automate | Notifications, approvals, feedback |
| Microsoft Teams | Helpdesk notifications |
| Power BI Desktop | Analytics |
| Copilot Studio | Optional conversational assistant |

## 6. Functional Requirements
1. A user can create a ticket with title, description, category, priority, and due date.
2. Users can browse, search, and filter tickets.
3. A ticket can be assigned to a technician.
4. A technician can update ticket status and add comments.
5. A new ticket triggers a Teams notification.
6. Critical tickets can require supervisor approval.
7. A resolved ticket triggers a feedback request.
8. Feedback is stored against the original ticket.
9. Analytics show ticket volume and average resolution time.

## 7. Non-Functional Requirements
- Use Dataverse security roles to control access.
- Validate required fields.
- Use consistent choice values.
- Avoid duplicate CSAT requests.
- Use synthetic data for demonstration.
- Keep the app responsive and easy to navigate.

## 8. Database Design
See [DATA_DICTIONARY.md](./DATA_DICTIONARY.md) and [schema.json](../power-platform/dataverse/schema.json). The solution uses three main tables: `Tickets`, `Technicians`, and `Comments`. `Tickets` has a many-to-one relationship with `Technicians`; `Comments` has a many-to-one relationship with `Tickets`.

## 9. Application Design
- Login / Welcome (`scrLogin`): Entra ID SSO / password validation and role-based redirection.
- Dashboard (`scrDashboard`): KPI cards, category/priority breakdowns, and recent tickets.
- Ticket Listing (`scrTickets`): searchable, filterable, sortable ticket table/gallery.
- Create Ticket (`scrCreateTicket`): validated intake form with automatic SLA due date.
- Ticket Details (`scrTicketDetails`): full metadata, SLA countdown/overdue badge, and comments.
- Ticket Assignment (`scrAssignTicket`): administrator technician assignment and notification.
- Technician Workspace (`scrTechWorkspace`): assigned queue, deadlines, and status workflow.
- Feedback (`scrFeedback`): post-resolution 1–5 CSAT rating with duplicate prevention.
- Analytics (`scrAnalytics`): summary KPIs, technician workload, CSAT, and Power BI integration.

## 10. Workflow Automation
- New ticket: Dataverse row-created trigger posts a message to the Helpdesk Teams channel.
- Critical approval: critical-priority ticket starts an approval and updates status based on outcome.
- Resolution feedback: status transition to Resolved sends a feedback request and updates CSAT fields.

## 11. SLA Rules
| Priority | Target |
|---|---:|
| Critical | 2 hours |
| High | 4 hours |
| Medium | 24 hours |
| Low | 48 hours |

This is an elapsed-time SLA, not a business-hours calendar. A production version should account for business hours, holidays, pause states, and escalation policies.

## 12. Analytics
The Power BI report includes total tickets, open tickets, resolved tickets, average resolution time, SLA breaches, ticket count by category, priority, status, and technician.

## 13. Testing
See [TEST_PLAN.md](./TEST_PLAN.md).

## 14. Limitations
- Power Platform connectors and features depend on tenant licensing and permissions.
- The Canvas app and flows must be created in the target tenant.
- Power BI Desktop report authoring is included; publishing/sharing may require additional licensing.
- Sample data is synthetic.
- Copilot Studio is an optional stretch goal.

## 15. Future Enhancements
- Role-specific views for requester, technician, and administrator.
- Business-hours SLA and automatic escalation.
- Email notifications and service-level reports.
- Knowledge base and Copilot Studio integration.
- Audit history and richer technician workload analytics.

## 16. Conclusion
Helpdesk Ticket Lite demonstrates an end-to-end low-code IT support workflow using Microsoft Power Platform, connecting relational data, a Canvas interface, automation, feedback, and analytics.
