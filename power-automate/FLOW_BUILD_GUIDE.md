# Power Automate Flow Build Guide

Build these flows inside the same solution where possible. Connector actions and trigger labels can vary by tenant.

## Flow 1 – Helpdesk: New Ticket Notification

Trigger:
- Microsoft Dataverse: When a row is added, modified or deleted
- Change type: Added
- Table: Tickets
- Scope: Organization

Actions:
1. Microsoft Teams – Post a message in a chat or channel.
2. Post as Flow bot (if available).
3. Post in the Helpdesk team/channel.
4. Compose message with Ticket Title, Category, Priority, Created By, Due Date, and record link if available.

Suggested message:
**New IT Support Ticket**
- Ticket: [Title]
- Category: [Category]
- Priority: [Priority]
- Created by: [Created By]
- Due: [Due Date]
Please review and assign a technician.

Test: create a new ticket and confirm one message is posted.

## Flow 2 – Helpdesk: Critical Ticket Approval

Trigger:
- Dataverse row added or modified on Tickets.
- Use a condition to check Priority = Critical and Approval Status is not already approved.
- Add a Yes/No column `Approval Processed` (default No) if needed to prevent repeated approvals.

Actions:
1. Start and wait for an approval.
2. Approval type: Approve/Reject – First to respond.
3. Assigned to: supervisor/test approver email.
4. Condition: Outcome equals Approve.
5. If approved: update ticket Status to Assigned and Approval Processed = Yes.
6. If rejected: update Status to Pending, add a comment/notification, set Approval Processed = Yes.

Avoid recursive trigger loops by using trigger conditions or a guard column. Updating the same ticket can retrigger a modified-row flow.

## Flow 3 – Helpdesk: Resolution CSAT

Recommended additional columns:
- CSAT Sent (Yes/No, default No)
- Requester Email (Email)
- Resolved On (Date and time)

Trigger:
- Dataverse: When a row is added, modified or deleted.
- Change type: Modified.
- Table: Tickets.

Condition:
- Status is Resolved
- CSAT Sent is No

Actions:
1. Obtain requester email and ticket title.
2. Send a feedback request. Option A: Teams adaptive card to requester; Option B: Outlook email with a Microsoft Forms feedback link.
3. Capture rating 1–5 and free-text feedback.
4. Dataverse Update a row using the trigger Row ID:
   - CSAT Rating = response rating
   - CSAT Comment = response text
   - CSAT Sent = Yes
   - Resolved On = current timestamp if not already set

Important:
- Ensure the flow only sends once. A `CSAT Sent` guard is essential.
- If using a Teams card, ensure the requester can receive/respond to the card and the connector supports the chosen chat/channel action.
- For an email/Forms approach, include the ticket identifier in the response so the correct ticket is updated.
- A Teams channel post is not a private CSAT request to an individual requester.

## Flow reliability checklist
- Turn on each flow.
- Confirm the Dataverse and Teams/Outlook connections.
- Check run history after every test.
- Add failure notifications for production use.
- Do not store passwords or tokens in flow variables.
