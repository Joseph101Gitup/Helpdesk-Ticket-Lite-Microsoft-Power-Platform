# Helpdesk Ticket Lite

An IT Helpdesk Ticket Management System designed for **Microsoft Power Platform** (Dataverse, Canvas Apps, Power Automate, Microsoft Teams, Power BI, and optional Copilot Studio), paired with a structured local reference workspace (`local-demo/` for Python Flask + SQLite).

> **Deployment Note:** This repository contains implementation-ready schemas, formulas, flow specifications, DAX measures, Copilot Studio topic designs, documentation, and sample data. Live `.msapp` and Dataverse solution `.zip` artifacts must be generated and exported inside your Microsoft Power Platform Developer environment. SQLite is used exclusively for the local reference application.

---

## Repository Structure

```text
Helpdesk_Ticket_Lite/
├── README.md
├── PROJECT_STATUS.md
├── PROJECT_MANIFEST.json
├── LICENSE
├── .gitignore
├── assets/
│   └── ARCHITECTURE.mmd
├── data/
│   ├── Technicians.csv
│   ├── Tickets.csv
│   └── Comments.csv
├── local-demo/
│   ├── templates/
│   ├── static/
│   ├── tests/
│   └── instance/
├── power-platform/
│   ├── dataverse/
│   │   └── schema.json
│   ├── power-fx/
│   │   └── formulas.md
│   ├── flows/
│   │   └── flow-specifications.md
│   ├── power-bi/
│   │   ├── measures.dax
│   │   └── dashboard-spec.md
│   └── copilot-studio/
│       └── topic-outline.md
└── docs/
    ├── ARCHITECTURE.md
    ├── DATA_DICTIONARY.md
    ├── POWER_PLATFORM_BUILD.md
    ├── TEST_PLAN.md
    ├── DEMO_SCRIPT.md
    └── PROJECT_REPORT.md
```

---

## Recommended Build Order

1. **Local Reference App (`local-demo/`):** Implement and test the Flask + SQLite reference app (`templates/`, `static/`, `tests/`).
2. **Power Platform Environment:** Create a Microsoft Developer environment with Dataverse (`docs/POWER_PLATFORM_BUILD.md`).
3. **Dataverse Schema & Seed Data:** Provision `Technicians`, `Tickets`, and `Comments` from `power-platform/dataverse/schema.json` and import CSVs from `data/`.
4. **Canvas App:** Build screens and Power Fx logic using `power-platform/power-fx/formulas.md`.
5. **Power Automate & Teams:** Implement notification, escalation, and CSAT flows from `power-platform/flows/flow-specifications.md`.
6. **Power BI Analytics:** Connect Power BI Desktop to Dataverse and apply `power-platform/power-bi/measures.dax`.
7. **Verification & Demo:** Execute `docs/TEST_PLAN.md` and present via `docs/DEMO_SCRIPT.md`.

---

## Security

- Never commit `.env`, SQLite `.db` files, passwords, client secrets, tokens, or personal data.
- Enforce role-based permissions server-side in Dataverse Security Roles and Flask backend routes rather than relying on UI visibility alone.
