# Resolving names and owners

Transcripts get names wrong ("Kristen" for "Kristin", first names only, "the BSA lead"), and sessions often don't say who owns a follow-up. Before filling any person field (Raised By, Assigned To, Hackett Owner, SR Owner), check what's already known from materials uploaded before. Use them to get names right and to propose owners. Never let them replace what was said in the session.

## Names must match RAID_Contacts exactly

The Smartsheet's formulas (Assigned Org and the lead columns) look people up in the RAID_Contacts sheet, whose names are in `contacts` in `assets/config.json` and listed in `roster.md`. Whatever a source calls someone, write the RAID_Contacts spelling: "PJ Patel", "Mohammad Mehkari", "Siddhanth Shetty", "Jeevan Mahajanshetti", "Janis Ditota". If a person isn't in RAID_Contacts, use their full name as the sources give it, add a Flag saying they need adding to RAID_Contacts, and expect the sheet to show "Not in Contacts" until they are.

## Where to look

Search all of these, not just the first that returns something:

1. `references/roster.md`: RAID_Contacts (the names the sheet recognizes), plus the program roster from the org chart and Hackett resources list (names, roles, orgs and the Business Process & Data Owners). Check it first. If the user has uploaded a newer roster or org chart, that replaces it.
2. This conversation and the project knowledge base: roster, stakeholder list, org chart, RACI, attendee lists, earlier RAID log exports, workshop schedules.
3. Past chats, using `conversation_search` (and `read_conversation` to check the exact text). Search on terms such as roster, stakeholder, attendees, org chart, process owner, RACI, ePlus team, the person's first name, and the role or topic ("CFO", "costing", "O2C"). Only the text that reached a past chat can be found this way, not the original file.
4. The current RAID log export: names already used in Raised By, Assigned To, Hackett Owner and the lead columns, which shows the spelling the sheet already uses.
5. Connected apps, if available: the Smartsheet Roster sheet (as an export), and SharePoint or Teams for stakeholder lists and meeting invites (invite attendee lists give full names and emails).
6. Claude's memory files about the ePlus engagement.

## What counts as evidence

Weigh it by origin:

- **Strong**: a document the user uploaded (roster, org chart, RACI, invite), something the user said directly, or the RAID log itself.
- **Weak**: Claude's own past summaries, slides or suggestions. They can point you to where to look, but on their own never support a name or an owner. If that's all there is, ask.

## Rules

1. **The session wins.** If the session names an owner, use that person, even if older materials say someone else owns the area. Mention the difference as a Flag if it looks significant.
2. **Completing a partial name is allowed only when it's unambiguous.** A first name, nickname or misspelling the session gave can be completed to a full name, but only when exactly one person in strong evidence matches it. Record the source on the Names & Owners tab.
   - "Leah" becomes "Leah Green" if only one Leah appears in the roster.
   - If two people could match, leave the field blank and ask.
3. **Roles are a lookup, not a guess.** "The CFO said…" can be resolved to a name only if a strong source says who the CFO is.
4. **Proposing owners requires a question.** When the session doesn't say who owns an item, but a strong source documents an owner for that process or area (for example, "process owner, O2C"), don't fill it in. Propose it in the Step 5 question list with the source, alongside the default owner from rule 8, so the user can pick. Fill it only after confirmation.
5. **Org follows the person.** The Hackett team list (`hackett_team` in `assets/config.json`) is definitive. It decides who can go in Hackett Owner, and it must include everyone RAID_Contacts records as Hackett; the build warns when it doesn't, and that warning goes to the user. Assigned Org is a formula in the Smartsheet, so it's delivered blank; the Org column on the Names & Owners tab records Hackett or ePlus, with everyone who isn't Hackett (ePlus staff and people from SEI, NetWeb, Bailiwick, Suavis or others) recorded as ePlus.
6. **When sources disagree, ask.** This covers conflicting spellings, roles or orgs.
7. **No match anywhere.** Use the name as given in the session, add a Flag, and ask for the full name.
8. **Default owner by workstream, as the last resort.** Use it only when no owner comes from the session, its notes and workshop materials, or a confirmed documented owner (rule 4). It needs no question when rule 4 found nothing to propose: apply it, note it, and list it in the summary. The rules live in `default_owners` in `assets/config.json`.

### Default owners by Module

Module names are the Integrated RAID Log's.

| Module | Default owner |
|---|---|
| Order Management, Pricing, CPQ, Sales Automation, Purchasing, Self Service Procurement, Sourcing, Supplier Portal, Supplier Qualification Management, Procurement Contracts, Inventory Management, Warehouse Management, Product Hub, Replenishment Planning, Supply Planning, Demand Management, Global Order Promising, Supply Chain Orchestration, Transportation Management | Jeevan Mahajanshetti and Eddie Zucker, as co-leads |
| Finance and EPM: General Ledger, Intercompany, Subledger Accounting, Payables, Payments, Receivables, Advanced Collections, Revenue Management, Assets, Lease Accounting, Cash Management, Expenses, Tax, Third-Party Tax Engine (Avalara / Vertex – TBD), Account Reconciliation, Enterprise Data Management, Financial Consolidation & Close, Planning, Profitability & Cost Management, Narrative Reporting, Tax Reporting | Jay Surface |
| Technical: BI Publisher, OTBI, Fusion Data Intelligence, Oracle Analytics Cloud, Oracle Integration Cloud, OCI (PaaS), Security Console & Role Management | Jonathan Stevenson, unless the item serves only one functional area; then that area's owner |
| FBDI / HDL & conversion tooling | Eddie Zucker, even when workstream-specific |
| None, Multiple / Cross-module, N/A – Program-level, Cost Management, Project Costing, Configurator, Installed Base, Maintenance, Global Trade Management, Risk Management (Advanced Controls), Customer Data Management, Subscription Management, B2B Service, Field Service, Oracle Guided Learning | No default: check Workstream, otherwise ask |

### Default owners by Workstream

The same rules are also mapped to the Integrated RAID Log's Workstream values (`default_owners.by_workstream` in config), so a default can be applied when Module is blank. Module is checked first, then Workstream.

| Workstream | Default owner |
|---|---|
| P2P and P2R workstreams | Jeevan Mahajanshetti and Eddie Zucker, except P2P invoice processing, payment processing and expense management (Jay Surface) |
| Q2C account and opportunity, pricing, quoting, and order management | Jeevan Mahajanshetti and Eddie Zucker |
| Q2C billing, revenue recognition, AR and cash application | Jay Surface |
| R2R, A2R and P2PF workstreams | Jay Surface |
| DA reporting, analytics and KPI workstreams; XF – Technical; XF – Security | Jonathan Stevenson |
| XF – Data Conversion | Eddie Zucker |
| P2R – Inventory costing & valuation; Q2C – Customer master & credit management; Q2C – Service contracts & subscriptions; Q2C – Service order management & delivery; Q2C – Customer service & case management; DA – Data governance & quality; XF – PMO; XF – OCM | No default: ask |

### How to apply a default

- Co-leads go together in both Assigned To and Hackett Owner as "Jeevan Mahajanshetti, Eddie Zucker".
- A technical item is workstream-specific when it serves one functional area only (for example, an Order Management report, or an integration that feeds Purchasing only). It then takes that area's owner. If it serves several areas, it stays with Jonathan Stevenson.
- Add a Review Note with Note Type `Default Owner` for every item assigned this way, saying which rule was applied (e.g., "No owner named in transcript, recap or deck; Order Management default"). The build checks the owner against the rules only on items that carry this note, so never skip it.
- List those people on the Names & Owners tab with Basis "Default owner by workstream". If the same person was also stated in a session for another item, give them a second row with that Basis.
- In the chat summary, list the items that got a default owner so the user can change any.
- If an item's area has no default, or the area itself is unclear, ask.

## Names & Owners tab

Record every person who appears in a person field in the spec's `people` list:

| Field | Content |
|---|---|
| Name as Heard | How the session or notes referred to them ("Kristen", "PJ", "the BSA lead") |
| Resolved Name | The name used in the log |
| Org | Hackett or ePlus (everyone who isn't Hackett is ePlus) |
| Role | Only if a strong source gives it |
| Source | Where the resolution came from (e.g., "Roster upload, chat 'Workshop schedule' 9/15"; "Session: introduced herself") |
| Basis | One of: Stated in session · Completed from past material · Proposed owner – confirmed by user · Default owner by workstream · Needs confirmation |

One row per person per Basis. The build rejects a person field whose name isn't on this list. That keeps every name in the log traceable.
