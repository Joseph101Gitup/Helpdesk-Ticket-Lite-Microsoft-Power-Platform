# Power BI Dashboard Specification

Report name: Helpdesk Ticket Analytics

## KPI cards
1. Total Tickets
2. Open Tickets
3. Resolved Tickets
4. Average Resolution Time (Hours)
5. SLA Breaches
6. Average CSAT

## Charts
| Visual | Axis / Legend | Values |
|---|---|---|
| Clustered bar | Category | Count of Ticket ID |
| Donut | Priority | Count of Ticket ID |
| Column chart | Status | Count of Ticket ID |
| Line chart | Created On month | Count of Ticket ID |
| Bar chart | Technician | Average Resolution Time |
| Table | Ticket title, priority, status, due date | SLA status |

## Slicers
- Created On date
- Category
- Priority
- Status
- Assigned Technician

## Layout
- Top: report title and date slicer.
- First row: KPI cards.
- Middle: category and priority charts.
- Bottom: monthly trend and technician performance.
- Footer: ticket detail table.

Use consistent labels, accessible contrast, and meaningful chart titles. Avoid presenting sample values as actual business performance.
