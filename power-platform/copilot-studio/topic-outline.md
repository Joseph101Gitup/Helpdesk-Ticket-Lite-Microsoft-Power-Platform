# Microsoft Copilot Studio – Helpdesk AI Assistant Design

## Assistant Overview
- **Bot Name:** Helpdesk Lite Assistant
- **Channel:** Microsoft Teams / Power Apps embedded chat
- **Security Guardrail:** **Never** ask for, log, or store user passwords, PINs, MFA one-time passcodes, recovery keys, or confidential credentials.

---

## Topic 1: VPN Troubleshooting
**Trigger Phrases:**
- "VPN not connecting"
- "Cannot connect to corporate VPN"
- "VPN error"
- "Help with VPN"

**Conversation Flow:**
1. **Acknowledge & Safety Reminder:** Inform the user that the assistant can walk through standard checks and will never ask for their password or MFA code.
2. **Step 1 – Internet Connectivity Check:** Confirm the user has active Wi-Fi/Ethernet access (ask them to load an external website).
   - If *No*: Advise reconnecting to local Wi-Fi or restarting the router before retrying VPN.
3. **Step 2 – Organization-Approved Client Reset:**
   - Instruct the user to fully quit the VPN client from the system tray, wait 10 seconds, reopen the approved client, and verify the correct gateway profile is selected.
   - Advise checking that system date/time are set to automatic sync.
4. **Step 3 – MFA Prompt Check:** Remind the user to check their authenticator app for an approval prompt without sharing any codes in chat.
5. **Resolution Branch:** Ask *"Did these steps resolve your VPN issue?"*
   - If *Yes*: End conversation politely.
   - If *No*: Offer to redirect directly to **Topic 2: Create Support Ticket** with Category pre-selected as `Network`.

---

## Topic 2: Create Support Ticket via Chat
**Trigger Phrases:**
- "Create a ticket"
- "Report an IT issue"
- "Open support request"
- "Log helpdesk ticket"

**Slot-Filling & Validation Flow:**
1. **Ask Issue Title (`varTitle`):** *"Briefly summarize the issue in one sentence (e.g., 'Laptop battery not charging')."*
2. **Ask Category (`varCategory`):** Present choice buttons: `Hardware`, `Software`, `Network`, `Access`, `Other`.
3. **Ask Priority (`varPriority`):** Present choice buttons with SLA context:
   - `Critical` (2h SLA – system down / security outage)
   - `High` (4h SLA – major work blocker)
   - `Medium` (24h SLA – standard issue)
   - `Low` (48h SLA – minor request)
4. **Ask Issue Description (`varDescription`):** *"Please describe what happened and any error message shown. Do not include passwords or MFA codes."*
5. **Confirmation Card:** Display the collected Title, Category, Priority, and Description and ask *"Submit this ticket now?"* (`Yes` / `Cancel`).
6. **Power Automate Action (`Copilot – Create Helpdesk Ticket`):**
   - Inputs: `Title`, `Category`, `Priority`, `Description`, `RequesterEmail` (from authenticated Teams/Entra user context, never unverified free text).
   - Flow calculates `DueDate` based on priority SLA, sets `Status = New`, inserts row into Dataverse `Tickets`, and returns `TicketReference` (e.g., `HD-1042`) and `DueDate`.
7. **Confirmation Reply:** *"Your ticket **HD-1042** has been created with a target SLA deadline of **[DueDate]**. Our IT team has been notified."*
