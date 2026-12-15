# Power BI Dashboard Specification

**Report Name:** Helpdesk Ticket Analytics  
**Data Source:** Microsoft Dataverse (`Tickets`, `Technicians`, `Comments`)

## KPI Cards
1. `Total Tickets`
2. `Open Tickets`
3. `Resolved Tickets`
4. `Average Resolution Hours`
5. `Average CSAT`
6. `SLA Compliance Percentage` (alongside `SLA Breaches`)

## Required Visualizations
| Visual | Axis / Legend | Values |
|---|---|---|
| Clustered bar chart | `Category` | `Total Tickets` |
| Donut chart | `Priority` | `Total Tickets` |
| Column chart | `Status` | `Total Tickets` |
| Bar chart | `Assigned Technician` | `Total Tickets` & `Average Resolution Hours` |
| Line chart | `Created Date` (Month/Day) | `Total Tickets` |
| Gauge / KPI card | — | `Average CSAT` (1–5 scale) & `SLA Compliance Percentage` |
| Detail table | Ticket Ref, Title, Priority, Status, Due Date, Resolved Date | SLA Compliance Status |

## Interactive Slicers
- Created Date (Date range)
- Category
- Priority
- Status
- Assigned Technician

## Layout Guidelines
- **Header:** Report title, refresh timestamp, and global date/category/priority/status slicers.
- **Top Row:** KPI cards.
- **Middle Row:** Distribution charts (Category, Priority, Status) and SLA Compliance gauge.
- **Bottom Row:** Technician workload & average resolution hours + Ticket detail table.
- Exclude unresolved tickets from `Average Resolution Hours` so target deadlines and actual resolution performance remain distinct.
