# Power BI DAX Measures

Before using these measures, check the imported table and column names. Dataverse Choice fields may import as labels, numeric values, or expanded related fields. If necessary, use Power Query to create clean text columns.

## Total Tickets
```dax
Total Tickets =
COUNTROWS(Tickets)
```

## Open Tickets
```dax
Open Tickets =
CALCULATE(
    [Total Tickets],
    FILTER(
        Tickets,
        Tickets[Status Label] <> "Resolved"
            && Tickets[Status Label] <> "Closed"
    )
)
```

## Resolved Tickets
```dax
Resolved Tickets =
CALCULATE(
    [Total Tickets],
    Tickets[Status Label] = "Resolved"
)
```

## Average Resolution Time (Hours)
```dax
Average Resolution Time (Hours) =
AVERAGEX(
    FILTER(
        Tickets,
        NOT ISBLANK(Tickets[Resolved On])
    ),
    DATEDIFF(
        Tickets[Created On],
        Tickets[Resolved On],
        MINUTE
    ) / 60.0
)
```

## SLA Breaches
```dax
SLA Breaches =
COUNTROWS(
    FILTER(
        Tickets,
        NOT ISBLANK(Tickets[Due Date])
            &&
            (
                (
                    NOT ISBLANK(Tickets[Resolved On])
                    && Tickets[Resolved On] > Tickets[Due Date]
                )
                ||
                (
                    ISBLANK(Tickets[Resolved On])
                    && Tickets[Status Label] <> "Closed"
                    && NOW() > Tickets[Due Date]
                )
            )
    )
)
```

## CSAT Average
```dax
Average CSAT =
AVERAGE(Tickets[CSAT Rating])
```

## Notes
- `Status Label` is a suggested Power Query text column; create it if the imported field has another name.
- Replace `Resolved On`, `Created On`, `Due Date`, and `CSAT Rating` with actual imported names.
- DAX `NOW()` is evaluated during model refresh/query context; it is not a continuously running timer.
- For open-ticket SLA breach calculations, refresh the model regularly.
