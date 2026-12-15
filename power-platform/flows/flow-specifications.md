# Power Automate Flow Specifications

Build all cloud flows inside the **Helpdesk Ticket Lite** Dataverse solution using connection references (Microsoft Dataverse, Microsoft Teams, Approvals / Outlook as applicable).

> **Choice Values Rule:** Always pick the Dataverse Choice label dynamically in the Power Automate designer or check the environment's generated Choice option values. Never hardcode unverified numeric option-set IDs.

---

## Flow 1: New Ticket Notification
**Goal:** Notify the IT Helpdesk team in Microsoft Teams immediately when a new ticket is logged.

- **Trigger:** Microsoft Dataverse – *When a row is added, modified or deleted*
  - Change type: `Added`
  - Table name: `Tickets`
  - Scope: `Organization`
- **Actions:**
  1. **Dataverse – Get a row by ID** (optional if lookup display fields such as Created By user name need expansion).
  2. **Compose / Condition:** Identify ticket priority (`Priority` label).
  3. **Microsoft Teams – Post message in a chat or channel:**
     - Post as: `Flow bot`
     - Post in: `Channel` (`IT Helpdesk` team → `Support Alerts` channel)
     - Message content:
       - **Ticket Reference & Title**
       - **Category**
       - **Priority**
       - **Requester** (`Created By` / `Requester Email`)
       - **SLA Due Date**
       - Direct link to the Canvas app or Dataverse record
- **Verification:** Create a new ticket and confirm exactly one Teams message is posted with accurate SLA due date and priority.

---

## Flow 2: Resolution Feedback Request (CSAT)
**Goal:** Request a 1–5 satisfaction rating and optional comments from the requester once a ticket is resolved, without sending duplicate requests.

- **Trigger:** Microsoft Dataverse – *When a row is added, modified or deleted*
  - Change type: `Modified`
  - Table name: `Tickets`
  - Select columns: `hdt_status` (limit trigger noise to status changes)
  - Scope: `Organization`
- **Trigger / Guard Condition:**
  - `Status` equals `Resolved`
  - `CSAT Sent` equals `No` (`false`)
  - `CSAT Rating` is null
- **Actions:**
  1. **Retrieve Requester Details:** Get user email from `Requester Email` or `Created By` (`SystemUsers` row).
  2. **Send Feedback Request (Choose one supported option):**
     - *Option A (Teams):* **Post adaptive card and wait for a response** directly to the requester's 1:1 Teams chat (includes 1–5 Choice input and multiline comment box).
     - *Option B (Email + Forms):* Send Outlook email with ticket reference and feedback link, paired with a Form-response flow that writes back to the Ticket ID.
  3. **Dataverse – Update a row (`Tickets`):**
     - `CSAT Rating`: captured integer (1–5)
     - `CSAT Comment`: captured comment text
     - `CSAT Sent`: `Yes` (`true`)
     - `Resolved Date`: `utcNow()` if not already populated
- **Loop & Duplicate Prevention:**
  - Set `CSAT Sent = Yes` **before or immediately upon dispatch** if asynchronous, or use `CSAT Sent == false` as a Power Automate **Trigger Condition** (`@equals(triggerOutputs()?['body/hdt_csatsent'], false)`) so subsequent edits to a resolved ticket never re-trigger the survey.

---

## Flow 3 (Optional): Critical Ticket Escalation
**Goal:** Escalate `Critical` priority tickets (2-hour SLA) to the administrator and helpdesk lead.

- **Trigger:** Microsoft Dataverse – *When a row is added, modified or deleted*
  - Change type: `Added or Modified`
  - Table name: `Tickets`
  - Scope: `Organization`
- **Guard Condition:**
  - `Priority` equals `Critical`
  - `Approval Processed` equals `No` (`false`)
- **Actions:**
  1. **Highlight & Notify Immediately:** Post an urgent Teams alert (or @mention) to the Administrator and Helpdesk Lead including the 2-hour SLA deadline.
  2. **Approvals – Start and wait for an approval** (*Approve/Reject – First to respond*) assigned to the Helpdesk Lead / Admin.
  3. **Condition on Outcome:**
     - If `Approve`: set `Approval Processed = Yes` and ensure status moves forward (`Assigned` if technician selected).
     - If `Reject`: set `Approval Processed = Yes`, log a Dataverse comment documenting the escalation decision, and notify requester/admin.
- **Loop Prevention:** Use `Approval Processed == false` in a Trigger Condition so updating `Approval Processed = true` does not re-trigger the flow.

---

## Operational Checklist
- Turn on all flows inside the solution.
- Verify Dataverse and Teams connection references are authenticated with non-personal/service or test credentials.
- Inspect **Run history** after every test case (`TC10`–`TC16`).
- Never store API keys, passwords, or tokens inside flow variables.
