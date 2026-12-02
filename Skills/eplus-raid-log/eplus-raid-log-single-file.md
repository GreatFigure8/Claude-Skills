# ePlus RAID log from meetings and workshops

This is the whole skill in one file: instructions, reference material and the helper script.

## When to use this

Build RAID log entries (Risks, Assumptions, Issues, Actions, Decisions, KDDs) for the ePlus Zenith Oracle Fusion program from meeting and workshop transcripts, with notes, recaps, decks and chats used to add to or clarify them. Outputs rows in the 61-column Smartsheet Integrated RAID Log format, de-duplicates by content against the existing log, proposes updates to existing rows, resolves names and owners from rosters and earlier materials, asks instead of assuming, attaches the transcripts and lists the sessions reviewed. Use whenever the user shares or points to a transcript, recording, workshop or call notes, minutes or a meeting summary, or asks for RAIDs, a RAID log, action items, risks, issues, assumptions, decisions or KDDs, even if they just say "log this meeting", "RAID this" or "what came out of this call". Also use to bring a legacy RAID log or action register into the Integrated RAID Log.

# Part 1: Workflow

Turn meeting and workshop sessions into RAID log rows that can be pasted into the ePlus Zenith Smartsheet Integrated RAID Log (61 columns, in the sheet's own order), without duplicating what's already there.

The user wants the log concise but complete: no excess RAIDs, nothing important missed, and every field precise. Do not assume anything. When a field would need a guess, ask; if the session simply didn't cover it, leave it blank. Prefer one well-written item that captures a whole topic over several thin ones.

Everything needed is in this one file. Before starting, read all of it:

- Part 1: the workflow (this part)
- Part 2: project reference: system names, and how to choose Module and Workstream
- Part 3: resolving names and owners, and default owners
- Part 4: RAID_Contacts, the program roster and the Business Process & Data Owners
- Part 5: bringing in another RAID log or action register (only when asked to)
- Part 6: the helper script, `raid_tool.py`

The script reads its settings from `config.json` (columns, value sets, the Hackett team list, default owners, and which value sets are still provisional). That file is not part of this document and must be supplied separately, in an `assets` folder next to the `scripts` folder that holds `raid_tool.py`. If the environment can't run Python, or `config.json` isn't available, say so, apply the same rules and checks by hand, and deliver the rows as tables in the layout Step 6 describes.

## Step 1: Gather every source for each session

A session is one meeting or workshop. Collect everything that belongs to it:

- **Transcript** (primary evidence): Teams/Zoom .vtt or .docx, or a transcript in the knowledge base or uploads.
- **Meeting notes and summaries**: Teams or Copilot recap, Wispr Flow notes, typed minutes, the facilitator's notes.
- **Workshop objects**: agenda, workshop deck, parking lot, decision or KDD sheets, the workshop schedule entry, follow-up emails, and the meeting chat.

Where to look, in this order:

1. Files the user uploaded or put in the project knowledge base.
2. Connected apps, if their tools are available. With Microsoft 365, search SharePoint and OneDrive for the workshop name and date, search Teams chats and Outlook for the recap and follow-up emails, and check the calendar invite for attachments. With Wispr Flow, pull the meeting and its notes. If the right app isn't connected, offer to connect it rather than skipping these sources.
3. If something you'd expect is missing (for example, a workshop with a deck but no transcript), say so and ask the user for it. Don't fill the gap from elsewhere.

Never use Claude's own past-chat summaries or earlier deliverables as a source for RAIDs. They are interpretations, not records of the session.

Save any text you fetch from a connected app as a file under `/home/claude/sources/`, named `<YYYY-MM-DD>_<Session>.txt`, so it can be attached later. To read a .docx or .vtt as plain text:

```bash
python raid_tool.py text --file <path>
```

Read every source in full before extracting anything. Topics raised early are often settled later, and the ending decides what the item is.

**How notes and workshop objects are used.** The transcript is the record of what was said. Use notes and other objects to clarify a RAID (an owner, a date, the exact option names, correct spellings) or to add one that's specific in the notes but not in the transcript (for example, an action in the recap email). Cite whichever source you used. If the notes and the transcript disagree (say the recap lists something as decided, but the transcript shows it wasn't agreed), don't pick one; ask the user. Notes written after the meeting may record later events, so check their date.

You also need:

- **The session date.** Take it from the transcript, invite or file name. If you can't determine it, ask.
- **The current Integrated RAID Log export** (.xlsx or .csv from Smartsheet). It drives the duplicate check. If it wasn't provided, ask for it once. If the user says to go ahead without it, state plainly that no duplicate check against the log was run.

```bash
python raid_tool.py read --log <log.xlsx>
```

This returns every existing row, any columns that differ from config, and hygiene flags (including column values that aren't in the skill's value sets yet). Read every existing row yourself so you know what's already logged. If `missing_columns` or `unexpected_columns` is not empty, the sheet has changed since config was written: tell the user now, because the build will refuse to write rows that wouldn't line up on paste.

## Step 1b: Resolve names and owners from earlier materials

Before filling any person field, follow Part 3 (Names and owners). Search the materials uploaded before: the project knowledge base, past chats (via `conversation_search`), the RAID log export, a roster or stakeholder list, connected apps, and memory.

Use what you find to complete names the session gave only partly, resolve roles ("the BSA lead") to names, confirm whether each person is Hackett or ePlus, and find documented owners for each process or area.

The rules in brief:

- The session always wins.
- A partial name is completed only when exactly one person in a strong source matches.
- An owner found in earlier materials is proposed as a question, never filled silently.
- Conflicts get asked about.

Write every name exactly as it appears in RAID_Contacts (Part 4 (Program roster)); the sheet's formulas look people up there. Record every person on the Names & Owners list.

## No RAID numbers

Smartsheet assigns RAID IDs when rows are pasted, so any number in the export or the workbook won't match the final sheet. Never refer to an item by its RAID number: not in Descriptions, Mitigation Plans, Notes, Resolutions, review tabs, questions or the chat summary. Refer to an item by its Title (quoted), adding its Date Identified when two existing rows share one. Leave RAID ID blank on new rows. The build rejects any "RAID" followed by a number; the one exception is a verbatim quote in a Source note, which only warns.

Because the Title is how every item is identified, each new one must be unique in the batch and must not match an existing row's. The build compares Titles ignoring case and spacing.

## Step 2: Extract candidate items

### Choosing the RAID Type

Decide the type from where the topic ended up by the close of the session.

- **Decision**: a choice the program has to make, whether or not it was settled in the session. Tick KDD if it's a design choice, and fill the KDD option columns with the alternatives that were discussed.
  - *Agreed in the session*: the people with the say concurred and nobody left it open. Status is Closed / Resolved, Date Closed is the session date, and Resolution states what was decided (plus the reason if one was given).
  - *Still open*: discussed but not agreed, tentative ("let's lean toward…"), or waiting on someone's sign-off. Status is Open (or In Progress if work toward it is already under way), with no Resolution or Date Closed. Put who has to decide and what they need in Notes as "Next steps: …".
  - Something finished or settled during the meeting is logged only if it's an agreed decision.
- **Action**: a specific follow-up someone has to do after the session that produces a deliverable, input, decision or dependency for the project.
- **Issue**: a project problem happening now that is blocking or degrading progress (missing access, missing data, an unavailable SME, a conflicting requirement).
- **Risk**: something that may happen and would hurt scope, schedule, cost or quality.
- **Assumption**: something the program is explicitly treating as true for planning or design without proof, where being wrong would change scope, design or plan (e.g., "configurations or extensions, but no customizations"). Log it only when someone states it as an assumption or a working premise.

Current-state pain points that ePlus describes (e.g., "DOA is handled poorly today") are design findings, not project Issues. Log them only if they create a project risk, an action or a decision.

If you can't tell whether a decision was agreed, that's a question for the user (Step 5), not a judgment call.

### What not to log

- status updates or information sharing with no new follow-up
- general discussion, explanation and current-state walkthroughs
- anything finished in the meeting that isn't a decision
- pure logistics (scheduling a call, sending the slides or recording) unless it gates a deliverable
- restatements of an existing log item with no new information

### Consolidating

- One topic, one item, even if it came up several times or in several sources.
- Several related actions with the same owner and outcome become one Action.
- A shared action goes to one person in Assigned To, with the others in Notes as "Co-owners: <names>" (the log's existing convention; default co-leads are the one exception, see Part 3 (Names and owners), rule 8). If the session doesn't make clear who leads, ask.
- If a Risk or Issue has a follow-up that's just mitigating or carrying it out, put that in its Mitigation Plan. For other types, put a follow-up that's just carrying it out in Notes as "Next steps: …". Log a separate Action only when it's distinct work with its own owner.
- If a new item is related to but distinct from an existing one, add it and write "Related: <Title of the related item>" in Notes.

### Writing the Title and Description

These are the most-read fields, so be exact.

- **Title**: about 10 words. A noun phrase that leads with the subject and names the specific thing, e.g. "Tax vendor selection: Avalara vs. Vertex", not "Tax decision".
- **Description**: 1 to 3 sentences. It must make sense to someone who wasn't there: no "as discussed", no unexplained pronouns or shorthand. Use the system names in Part 2 (Project reference).
  - Risk: cause, possible event, impact ("Because X, Y may happen, which would Z").
  - Issue: what's wrong now and what it's blocking.
  - Action: what must be done and what it produces or unblocks.
  - Decision: the choice to be made (and, if agreed, what was decided) and what it affects.
  - Assumption: what is being assumed and what depends on it.
- **Mitigation Plan** (Risks and Issues): concrete; who does what to reduce or resolve it.
- **Resolution**: only on closed items.
- **Notes**: co-owners, related items and next steps for non-Risk items, each labelled as above and separated by " | ", which is how the log's existing rows are written.
- Stick to what the sources say. Don't add Oracle recommendations or your own analysis.

## Step 3: Fill and categorize the columns

Leave a field blank unless a source supports it. Never invent an owner, a date or an SR number.

| Column | Rule |
|---|---|
| Primary Column, RAID ID | Always blank. Smartsheet assigns the RAID ID on paste. |
| Pod, Process, Assigned Org, Functional Lead (SEI), Technical SME (SEI or ePlus), OCM Lead (SEI), Risk Score, RAG, Open Item, SR Aging (Days), Days Open, Due Status | Always blank. They're formulas in the Smartsheet and fill in on paste (Risk Score = Impact × Probability). |
| Workstream | One value from the confirmed 65-value set, chosen by what the item is about (Part 2 (Project reference)). If two could fit, ask. |
| RAID Type | Risk, Issue, Action, Decision or Assumption (rules above). |
| KDD | Checkbox: a key design decision, open or made. |
| Title / Description | Rules above. |
| Status | See Status rules. |
| Module | Exact value from the 63-value dropdown, chosen with Part 2 (Project reference). If nothing fits, leave blank and flag it. |
| Project Phase | The program's current phase (`current_phase` in config, Blueprint at the time of writing) on every new item. Allowed values: Planning, Mobilize, Blueprint, Build, Test, Deploy, Hypercare. |
| Impact | Risks and Issues: High, Medium or Low (rubric below). Leave blank on other types. |
| Severity (Issue Only) | Issues only: Low, Medium, High or Critical (rubric below). |
| Probability (Risk Only) | Risks only: High, Medium or Low (rubric below). |
| Criticality | Every new item, all RAID types: Low, Medium, High or Critical (rubric below). |
| Raised By | The person who raised the topic. Blank if unclear. |
| Assigned To | The person responsible for the next step. If no source names one, use the default owner by workstream as the last resort (Part 3 (Names and owners), rule 8). |
| Hackett Owner | The Hackett person accountable. If Assigned To is Hackett, the same person. |
| Date Identified | Session date. |
| Due Date | Only if a due date or deadline was stated. Convert relative dates ("by Friday") using the session date; if the reference is unclear, ask. |
| Date Closed | Session date, only on items closed in the session (agreed Decisions, accepted Risks). |
| Mitigation Plan, Resolution, Notes | Rules above. |
| Checkboxes | Tick only on clear grounds (definitions below). More than one can apply. |
| Oracle SR/Note Number, SR Severity, SR Status, SR Open Date, SR Impact, SR Owner | Only when an SR or note is mentioned. SR Severity is Sev 1–4; SR Status is Open, Pending Customer, Pending Oracle or Closed; SR Impact is Low, Medium or High. Fill them only as stated. |
| KDD option columns | Only for KDD items where alternatives were discussed. Impact, Effort and Risk Level (High, Medium, Low) only if a source gives a basis. |

### Status rules

| Status | When to use it |
|---|---|
| Not Started | Default for new Actions. |
| Open | Default for new Risks, Issues, Assumptions and open Decisions. |
| In Progress | Work on the item had already started by the session. |
| On Hold | A source says the item has been explicitly paused. |
| Escalated | A source says the item has been escalated (tick Design Authority Escalation too if it went to the design authority). |
| Closed / Resolved | Decisions agreed in the session (with Date Closed and Resolution). On existing Risks, Issues and Decisions: confirmed resolved. |
| Accepted | A Risk the session explicitly agreed to accept rather than mitigate (with Date Closed). |
| Completed | Existing Actions only: the work was confirmed done. Never on a new row. |
| Cancelled | Existing rows only: the item was explicitly dropped. Never on a new row. |

### Checkbox definitions

- **KDD**: a key design decision, open or made.
- **Design Authority Escalation**: the item needs a decision or escalation from the program's design authority or executive leadership.
- **Business Process Change**: changes how ePlus works today.
- **Scope Change**: adds to, removes from or questions program or phase scope.
- **Config Change**: resolved through Oracle setup or configuration.
- **Enhancement**: needs a RICEW object beyond standard configuration.

### Rating rubrics

The four ratings measure different things, so rate each one on its own question and don't copy one into another. They're your assessments: base them on what the sources say, and list them as flags for the user to confirm.

| Rating | Question it answers | Used on |
|---|---|---|
| Impact | How much would this hurt scope, schedule, cost or quality: if it happens (Risk), or as it stands (Issue)? | Risks, Issues |
| Probability | How likely is the Risk to happen? | Risks |
| Severity | How serious is the Issue's effect right now? | Issues |
| Criticality | How important and time-sensitive is it for the program to act on or resolve this item? | Every type |

Impact (High, Medium, Low):

- High: would threaten go-live or a phase gate, block design or build in a workstream, or cause major scope, cost or data impact.
- Medium: would slow a workstream or change its design, but a workaround or time buffer exists.
- Low: minor or contained; little schedule or design effect.

Probability (High, Medium, Low):

- High: likely to happen, or already showing signs.
- Medium: could plausibly happen.
- Low: unlikely, but worth tracking.

Severity (Low, Medium, High, Critical):

- Critical: the issue is stopping progress now on a phase gate, go-live or the program as a whole, or needs executive escalation now.
- High: the issue is blocking design or build in a workstream now, or causing major scope, cost or data damage.
- Medium: the issue is slowing a workstream now, but there's a workaround.
- Low: the issue is a nuisance with little effect on progress.

Criticality (Low, Medium, High, Critical), judged on importance and urgency together:

- Critical: on the critical path; must be resolved immediately to protect a phase gate, go-live or a dependent workstream.
- High: needed soon to keep a workstream on schedule, or a key design decision that other work depends on.
- Medium: needs resolving within the current phase; other work can proceed meanwhile.
- Low: can wait, or is good to have; little effect on schedule if it slips.

A Risk can have High Impact but Low Probability and Medium Criticality (it's serious if it happens, unlikely, and not urgent yet). An Action can have High Criticality with no Impact at all. Rate what the sources support; if they give nothing to judge a rating on, leave it blank and flag it rather than guessing.

## Step 4: Check for duplicates

Duplicates are judged on content, not ID or wording. Write candidates to a JSON file (a list of `key`, `short` (the Title), `description`, `module`) and run:

```bash
python raid_tool.py dupes --log <log.xlsx> --candidates candidates.json
```

The script shortlists wording overlaps against the log and within the batch. It compares Titles and Descriptions only, and shows the top five matches per candidate. Treat it as a prompt, not the answer, and compare every candidate against the existing rows yourself, including their Resolution and Notes. Then put each candidate in one bucket:

- **Duplicate, no new information**: don't add it. Record it on the Duplicate Review tab as "Skipped – duplicate of existing item".
- **Same topic with new information** (progress, an owner, a date, now decided): propose field changes on the Updates to Existing tab instead. When an existing open item is now agreed, propose Status = Closed / Resolved, Date Closed and the Resolution (and RAID Type = Decision if it was logged as another type).
- **Questionable** (partial overlap, or you can't tell): ask the user in Step 5.
- **New**: add it.

**Log hygiene.** The `read` output summarizes problems in the existing log (blank Status or Title, Titles used twice, values outside the value sets). Mention them once in the chat summary. Propose corrections only for rows a session actually touched, or if the user asks.

## Step 5: Ask before building

Collect every open question into one numbered list and ask before building the workbook, so the user can answer quickly (e.g., "1 skip, 2 add, 3 Jay"). Ask about:

- questionable duplicates: show the candidate beside the existing row (Title and Date Identified), say what overlaps and what differs, recommend skip, update or add as new
- conflicts between the transcript and the notes or other objects
- whether a decision was actually agreed (Closed / Resolved) or is still open
- owners or leads that a source implies but doesn't make clear
- owners proposed from earlier materials (roster, RACI, process-owner lists), grouped as one question with the source for each and the default owner beside it, so the user can accept all, accept some, or edit
- names that could match more than one person, or that no material resolves
- conflicting spellings, roles or orgs between sources
- relative dates you can't pin down
- Workstream or Module when the item could sit in more than one
- any other field where filling it would mean guessing

Don't ask about fields the session simply didn't cover; leave those blank and list them as flags. A default owner applied under Part 3 (Names and owners) rule 8 is not a question either: apply it, note it, and list it in the summary. If there are no questions, say so and build.

## Step 6: Build the workbook

Write a spec JSON:

```json
{
  "new_items": [ { "RAID Type": "Action", "Title": "Körber WMS to Oracle on-hand sync options", "...": "column names exactly as in config; checkboxes as true; dates as YYYY-MM-DD" } ],
  "updates":   [ { "Existing Item": "Tax engine (Vertex vs. Avalara) to be evaluated in parallel; migration sequenced to ERP", "Date Identified": "2026-07-14", "Field": "Status", "Current Value": "Open", "Proposed Value": "Closed / Resolved", "Reason": "..." } ],
  "duplicates":[ { "Candidate": "...", "Candidate Description": "...", "Existing Item": "Move from Average cost in GP to actual cost in Oracle", "Existing Description": "...", "Outcome": "...", "Reason": "..." } ],
  "review_notes": [ { "Item": "Körber WMS to Oracle on-hand sync options", "Session": "Costing Workshop 2", "Note Type": "Source", "Detail": "Transcript [00:14:32] Jay: \"...\"" },
                    { "Item": "Körber WMS to Oracle on-hand sync options", "Session": "Costing Workshop 2", "Note Type": "Flag", "Detail": "Owner not stated" } ],
  "people": [ { "Name as Heard": "Kristen", "Resolved Name": "Kristin Drozdowski", "Org": "ePlus", "Role": "IT Business Solution Architect – R2R", "Source": "Program roster, Part 4 (ERP Program Org Chart, Oct 2026)", "Basis": "Completed from past material" } ],
  "sessions": [ { "Session": "Costing Workshop 2", "Date": "2026-09-30", "Sources Reviewed": "Transcript; Teams recap; workshop deck", "Location": "SharePoint > ePlus > Blueprint > Costing", "New Items": 4, "Updates": 1, "Skipped": 2 } ],
  "transcripts": [ { "Session": "Costing Workshop 2", "path": "/mnt/user-data/uploads/costing_ws2.vtt" } ]
}
```

- Every new item needs at least one Source note: a short supporting quote and where it came from (transcript with timestamp, recap email, deck slide). Updates should have one too. A note's `Item` must be the item's Title, spelled the same.
- Add Flag notes for anything the user should confirm or that was left blank on purpose.
- Each update names its row by `Existing Item` (the Title). Give `Date Identified` as well, as YYYY-MM-DD; it is required when two existing rows share the Title. `Current Value` must be what the log has now: the build compares it and warns if it differs.
- List every person used in a person field in `people`. Basis is one of: Stated in session, Completed from past material, Proposed owner – confirmed by user, Default owner by workstream, Needs confirmation. A person who has a different Basis on different items (stated in the session for one, default owner on another) gets one row per Basis. The build rejects any name that isn't listed.
- List every session reviewed in `sessions`, including ones that produced no RAIDs, and every source checked for it.
- List every transcript in `transcripts` (and saved notes files from Step 1, if useful) so they're attached.

```bash
python raid_tool.py build --spec spec.json --log <log.xlsx> --out /mnt/user-data/outputs/RAID_Update_<YYYY-MM-DD>.xlsx
```

The build refuses to write the workbook (ERROR) when:

- the export's columns differ from config (a column added, removed or renamed)
- a value isn't in its value set, a required column is blank, or an always-blank column is filled
- a Title repeats in the batch or matches an existing row
- an agreed Decision has no Resolution or no Date Closed, or Date Closed is filled on an open item
- Severity is on a non-Issue or Probability on a non-Risk
- a Hackett Owner isn't on the Hackett team list, Assigned To mixes orgs, or a name isn't on the people list
- a default owner doesn't follow the rules
- a new item has no Source note, no sessions are listed, or a transcript file is missing
- an update doesn't resolve to exactly one existing row, or carries a bad date or value
- a RAID number appears anywhere outside a verbatim quote

It only warns (WARNING) on softer points: a missing rating, Impact or Mitigation Plan on the wrong type, a formula column that was filled, a long Title or Description, a name not in RAID_Contacts, a Current Value that doesn't match the log, a note whose Item matches nothing, or a session count that doesn't match its Source notes. Fix every ERROR and rerun. Read the WARNINGs, fix the real ones, and mention any that remain.

If the build stops on a column mismatch, tell the user which columns differ and ask before going further. `--allow-column-mismatch` overrides the stop; use it only when the user confirms the difference doesn't affect pasting.

The workbook has seven tabs:

1. **Integrated RAID Log**: the new rows, in the same layout and formatting as the Integrated RAID Log export (same sheet name, the 61 columns in the sheet's current order, Arial 12 bold headers, Arial 10 wrapped body text, MM/dd/yy dates, the sheet's column widths), so they can be pasted straight in. If the export has the same columns in a different order from `columns` in config, the build follows the export's order and says so; tell the user.
2. **Updates to Existing**
3. **Duplicate Review**
4. **Review Notes**
5. **Names & Owners**
6. **Sessions Reviewed**
7. **Transcripts**, the full text line by line

When bringing in another log, an eighth tab, Source Reconciliation, is added before Sessions Reviewed.

The build also copies the transcript files into a folder named `RAID_Update_<date>_transcripts` beside the workbook.

## Step 7: Report back

Present the workbook and every attached transcript file together. In chat, keep it short:

- counts: new items by type, updates proposed, duplicates skipped
- flags that still need the user's input, grouped
- names completed from earlier materials, in one line, so the user can spot a wrong match
- items assigned a default owner by workstream, in one line, so the user can reassign any
- anything deliberately not logged that the user might expect, in one line
- the log-hygiene summary from `read`, in one line
- any build WARNINGs that remain
- Sessions reviewed, at the end: each session's name, date and the sources reviewed for it

Don't repeat the RAID contents in chat; the workbook has them.

## Multiple sessions

Process sessions in date order, and let a later session update items from an earlier one in the same batch. A topic raised on Monday and agreed on Wednesday is one Decision row, identified Monday and closed Wednesday, with a Source note from each session.

## Bringing in another RAID log or action register

When the user asks to bring items from another log (a legacy RAID log, an action register, a tracker) into the Integrated RAID Log, follow Part 5 (Bringing in another log). Every source row is a candidate and every one must be accounted for.

# Part 2: Project reference

Read this before writing any RAID. It tells you how to name systems correctly and which Module and Workstream a topic belongs to. This file is background for spelling and categorization only; it is never a source for a RAID. Picklist values themselves live in `config.json`; this file explains how to choose between them.

### Program context

- Client: ePlus inc. Target: Oracle Fusion Cloud, delivered in phases. Current phase: Blueprint (`current_phase` in config is the value to use).
- Phase 1 replaces Great Plains (financials). Phase 2 replaces SalesTrak/BOM (quote/order).
- Legacy systems (spell them this way, since transcripts often garble them): Great Plains (GP), SalesTrak/BOM, OpenAir (services/projects), D365 CRM, Körber WMS.
- Körber WMS is retained permanently. It handles quantity and execution only; it does not cost.
- Material flows used in design: Services, Intangible-Internal, Customer Owned, ePlus Owned, Dropship.

### People

Names, orgs and owners are covered in Part 3 (Names and owners) and Part 4 (Program roster); follow those, not this file. Who counts as Hackett is decided by `hackett_team` in `config.json`.

### Choosing the Module

Use the exact dropdown value from `config.json` (63 values, confirmed from the Smartsheet dropdown). Pick the module where the Oracle work will actually happen, not where the topic was discussed.

| Topic | Module |
|---|---|
| Item master, item attributes, item classes | Product Hub |
| Inventory orgs, subinventories, transfers, cycle counts, on-hand, receipts and receiving, Körber quantity sync (functional side) | Inventory Management |
| Warehouse execution in Oracle | Warehouse Management |
| Cost method, valuation, cost accounting, cost of goods | Cost Management |
| Min-max and replenishment | Replenishment Planning |
| Supply planning | Supply Planning |
| Demand planning and forecasting | Demand Management |
| Available-to-promise and sourcing rules for orders | Global Order Promising |
| Dropship, back-to-back and fulfilment orchestration across orders and POs | Supply Chain Orchestration |
| Freight and shipping carriers | Transportation Management |
| Configured items and configuration rules | Configurator |
| Trade compliance | Global Trade Management |
| Installed base and customer-deployed assets | Installed Base |
| Asset maintenance | Maintenance |
| Requisitions, POs, approvals/DOA for purchasing | Purchasing |
| Employee requisitioning | Self Service Procurement |
| Sourcing events and negotiations | Sourcing |
| Supplier onboarding and supplier self-service | Supplier Portal |
| Supplier qualification | Supplier Qualification Management |
| Supplier and purchase agreements | Procurement Contracts |
| Sales orders, order management, fulfilment rules | Order Management |
| Price lists and discounting | Pricing |
| Quotes and configure-price-quote | CPQ |
| Accounts, opportunities, sales pipeline | Sales Automation |
| Customer master | Customer Data Management |
| Subscriptions and service contracts | Subscription Management |
| Customer service cases | B2B Service |
| Field service and service orders | Field Service |
| COA, journals, ledgers, periods | General Ledger |
| Intercompany | Intercompany |
| Accounting rules for subledgers | Subledger Accounting |
| AP invoices | Payables |
| Payment runs and disbursements | Payments |
| AR, invoicing to customers | Receivables |
| Collections | Advanced Collections |
| Revenue recognition | Revenue Management |
| Fixed assets | Assets |
| Leases | Lease Accounting |
| Bank accounts, cash positioning, reconciliation | Cash Management |
| Employee expenses | Expenses |
| Tax setup and rules in Oracle | Tax |
| The external tax engine (Avalara / Vertex) | Third-Party Tax Engine (Avalara / Vertex – TBD) |
| Project costing | Project Costing |
| SOX and access controls | Risk Management (Advanced Controls) |
| Account reconciliations (EPM) | Account Reconciliation |
| Hierarchy and master data governance (EPM) | Enterprise Data Management |
| Consolidation and close | Financial Consolidation & Close |
| Budgeting and forecasting (EPM) | Planning |
| Profitability and cost allocation | Profitability & Cost Management |
| Board books and narrative reports | Narrative Reporting |
| Tax provision and tax reporting | Tax Reporting |
| Pixel-perfect reports and documents | BI Publisher |
| Transactional real-time reports | OTBI |
| Prebuilt analytics and data warehouse | Fusion Data Intelligence |
| Analytics and dashboards on OAC | Oracle Analytics Cloud |
| Data conversion and loads | FBDI / HDL & conversion tooling |
| Integrations and interfaces (e.g., Körber WMS, D365, B2B) | Oracle Integration Cloud |
| PaaS extensions and custom applications | OCI (PaaS) |
| Roles, user access, security setup | Security Console & Role Management |
| In-app guidance for training and adoption | Oracle Guided Learning |
| PMO, governance, OCM and other program-level items with no Oracle module | N/A – Program-level |
| The item genuinely spans several modules | Multiple / Cross-module |

"None" is in the dropdown too, but its use alongside "N/A – Program-level" hasn't been defined; don't use it. If a topic spans modules, choose the one that owns the decision or the work and mention the others in the Description; use "Multiple / Cross-module" only when no single module owns it.

### Choosing the Workstream

The Integrated RAID Log organizes items by Workstream (a process area).

Workstream has a confirmed set of 65 values in `config.json`, taken from the Smartsheet dropdown. Each starts with a process prefix:

| Prefix | Meaning |
|---|---|
| P2P | Procure to pay |
| P2R | Plan to replenish: items, planning, inventory, warehouse, costing |
| Q2C | Quote to cash |
| R2R | Record to report |
| A2R | Acquire to retire: fixed assets and leases |
| P2PF | Plan to perform: EPM planning and reporting |
| DA | Data and analytics |
| XF | Cross-functional: PMO, OCM, data conversion, technical, security |

Pick the one value that matches what the item is about. Copy it exactly, including the en dash ( – ). If two fit (e.g., a dropship item could be "P2P – Purchase order management (incl. drop-ship / back-to-back)" or "Q2C – Order management & orchestration"), ask.

Pod and Process are formulas in the Smartsheet, so they're delivered blank. That's also true of Assigned Org and the Functional Lead, Technical SME and OCM Lead columns.


# Part 3: Names and owners

Transcripts get names wrong ("Kristen" for "Kristin", first names only, "the BSA lead"), and sessions often don't say who owns a follow-up. Before filling any person field (Raised By, Assigned To, Hackett Owner, SR Owner), check what's already known from materials uploaded before. Use them to get names right and to propose owners. Never let them replace what was said in the session.

### Names must match RAID_Contacts exactly

The Smartsheet's formulas (Assigned Org and the lead columns) look people up in the RAID_Contacts sheet, whose names are in `contacts` in `config.json` and listed in Part 4 (Program roster). Whatever a source calls someone, write the RAID_Contacts spelling: "PJ Patel", "Mohammad Mehkari", "Siddhanth Shetty", "Jeevan Mahajanshetti", "Janis Ditota". If a person isn't in RAID_Contacts, use their full name as the sources give it, add a Flag saying they need adding to RAID_Contacts, and expect the sheet to show "Not in Contacts" until they are.

### Where to look

Search all of these, not just the first that returns something:

1. Part 4 (Program roster): RAID_Contacts (the names the sheet recognizes), plus the program roster from the org chart and Hackett resources list (names, roles, orgs and the Business Process & Data Owners). Check it first. If the user has uploaded a newer roster or org chart, that replaces it.
2. This conversation and the project knowledge base: roster, stakeholder list, org chart, RACI, attendee lists, earlier RAID log exports, workshop schedules.
3. Past chats, using `conversation_search` (and `read_conversation` to check the exact text). Search on terms such as roster, stakeholder, attendees, org chart, process owner, RACI, ePlus team, the person's first name, and the role or topic ("CFO", "costing", "O2C"). Only the text that reached a past chat can be found this way, not the original file.
4. The current RAID log export: names already used in Raised By, Assigned To, Hackett Owner and the lead columns, which shows the spelling the sheet already uses.
5. Connected apps, if available: the Smartsheet Roster sheet (as an export), and SharePoint or Teams for stakeholder lists and meeting invites (invite attendee lists give full names and emails).
6. Claude's memory files about the ePlus engagement.

### What counts as evidence

Weigh it by origin:

- **Strong**: a document the user uploaded (roster, org chart, RACI, invite), something the user said directly, or the RAID log itself.
- **Weak**: Claude's own past summaries, slides or suggestions. They can point you to where to look, but on their own never support a name or an owner. If that's all there is, ask.

### Rules

1. **The session wins.** If the session names an owner, use that person, even if older materials say someone else owns the area. Mention the difference as a Flag if it looks significant.
2. **Completing a partial name is allowed only when it's unambiguous.** A first name, nickname or misspelling the session gave can be completed to a full name, but only when exactly one person in strong evidence matches it. Record the source on the Names & Owners tab.
   - "Leah" becomes "Leah Green" if only one Leah appears in the roster.
   - If two people could match, leave the field blank and ask.
3. **Roles are a lookup, not a guess.** "The CFO said…" can be resolved to a name only if a strong source says who the CFO is.
4. **Proposing owners requires a question.** When the session doesn't say who owns an item, but a strong source documents an owner for that process or area (for example, "process owner, O2C"), don't fill it in. Propose it in the Step 5 question list with the source, alongside the default owner from rule 8, so the user can pick. Fill it only after confirmation.
5. **Org follows the person.** The Hackett team list (`hackett_team` in `config.json`) is definitive. It decides who can go in Hackett Owner, and it must include everyone RAID_Contacts records as Hackett; the build warns when it doesn't, and that warning goes to the user. Assigned Org is a formula in the Smartsheet, so it's delivered blank; the Org column on the Names & Owners tab records Hackett or ePlus, with everyone who isn't Hackett (ePlus staff and people from SEI, NetWeb, Bailiwick, Suavis or others) recorded as ePlus.
6. **When sources disagree, ask.** This covers conflicting spellings, roles or orgs.
7. **No match anywhere.** Use the name as given in the session, add a Flag, and ask for the full name.
8. **Default owner by workstream, as the last resort.** Use it only when no owner comes from the session, its notes and workshop materials, or a confirmed documented owner (rule 4). It needs no question when rule 4 found nothing to propose: apply it, note it, and list it in the summary. The rules live in `default_owners` in `config.json`.

#### Default owners by Module

Module names are the Integrated RAID Log's.

| Module | Default owner |
|---|---|
| Order Management, Pricing, CPQ, Sales Automation, Purchasing, Self Service Procurement, Sourcing, Supplier Portal, Supplier Qualification Management, Procurement Contracts, Inventory Management, Warehouse Management, Product Hub, Replenishment Planning, Supply Planning, Demand Management, Global Order Promising, Supply Chain Orchestration, Transportation Management | Jeevan Mahajanshetti and Eddie Zucker, as co-leads |
| Finance and EPM: General Ledger, Intercompany, Subledger Accounting, Payables, Payments, Receivables, Advanced Collections, Revenue Management, Assets, Lease Accounting, Cash Management, Expenses, Tax, Third-Party Tax Engine (Avalara / Vertex – TBD), Account Reconciliation, Enterprise Data Management, Financial Consolidation & Close, Planning, Profitability & Cost Management, Narrative Reporting, Tax Reporting | Jay Surface |
| Technical: BI Publisher, OTBI, Fusion Data Intelligence, Oracle Analytics Cloud, Oracle Integration Cloud, OCI (PaaS), Security Console & Role Management | Jonathan Stevenson, unless the item serves only one functional area; then that area's owner |
| FBDI / HDL & conversion tooling | Eddie Zucker, even when workstream-specific |
| None, Multiple / Cross-module, N/A – Program-level, Cost Management, Project Costing, Configurator, Installed Base, Maintenance, Global Trade Management, Risk Management (Advanced Controls), Customer Data Management, Subscription Management, B2B Service, Field Service, Oracle Guided Learning | No default: check Workstream, otherwise ask |

#### Default owners by Workstream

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

#### How to apply a default

- Co-leads go together in both Assigned To and Hackett Owner as "Jeevan Mahajanshetti, Eddie Zucker".
- A technical item is workstream-specific when it serves one functional area only (for example, an Order Management report, or an integration that feeds Purchasing only). It then takes that area's owner. If it serves several areas, it stays with Jonathan Stevenson.
- Add a Review Note with Note Type `Default Owner` for every item assigned this way, saying which rule was applied (e.g., "No owner named in transcript, recap or deck; Order Management default"). The build checks the owner against the rules only on items that carry this note, so never skip it.
- List those people on the Names & Owners tab with Basis "Default owner by workstream". If the same person was also stated in a session for another item, give them a second row with that Basis.
- In the chat summary, list the items that got a default owner so the user can change any.
- If an item's area has no default, or the area itself is unclear, ask.

### Names & Owners tab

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


# Part 4: Program roster

Taken from two documents the user provided: ERP_Program_Org_Chart_October_2026.pptx (team view and Business Process & Data Owner network, October 2026) and Hackett_Resources.xlsx. These are strong evidence for names, roles and organization (see Part 3 (Names and owners)). The session still wins on who owns an item, and a newer roster from the user replaces this one.

Use this file to complete partial or garbled names ("Kristen" → Kristin Drozdowski), resolve roles ("the BSA lead" → Melinda Fox), and propose client owners. It is never a source for a RAID itself.

**Recording org in the RAID log:** the Org columns below show each person's firm. In the RAID log, only Hackett people are recorded as Hackett. Everyone else, including SEI, NetWeb, Bailiwick and Suavis people, is recorded as ePlus on the Names & Owners tab. (Assigned Org itself is a formula in the sheet and is delivered blank.) Who is Hackett is decided by `hackett_team` in `config.json`, which should include every person marked Hackett below.

### RAID_Contacts (the names the sheet recognizes)

This is the Smartsheet lookup sheet behind Assigned Org and the other people formulas. Always write people's names exactly as they appear here. Where another document spells a name differently, this list wins. Organization is the firm recorded in RAID_Contacts.

| Name | Organization | Role / Pod |
|---|---|---|
| Deanna Davenport | ePlus | Pod Owner / BPDO – POD Deanna |
| John Bengivenni | ePlus | Pod Owner / BPDO – POD Bengi |
| Melissa Dawson | ePlus | Pod Owner / BPDO – POD Melissa |
| Greg Weiner | ePlus | Pod Owner / BPDO – POD Greg |
| Leah Green | ePlus | Pod Owner / BPDO – POD Leah |
| Joe Mauck | ePlus | Pod Owner / BPDO – POD Joe |
| David Kloes | ePlus | Pod Owner / BPDO – POD David |
| Issa Abdi | ePlus | Pod Owner / BPDO – POD Issa |
| Kevin Lee | ePlus | Pod Owner / BPDO – POD Kevin |
| Bill Roos | ePlus | Pod Owner / BPDO – POD Bill |
| Jim Belger | ePlus | Pod Owner / BPDO – POD Jim |
| Jon Moats | ePlus | Pod Owner / BPDO – POD Jon |
| Alisa Barlow | ePlus | Pod Owner / BPDO – POD Alisa |
| Janis Ditota | ePlus | Pod Owner / BPDO – POD Janis |
| Carolyn Lang | ePlus | Pod Owner / BPDO – POD Carolyn |
| Reine Natour | ePlus | Pod Owner / BPDO – POD Reine |
| Josh Eden | ePlus | Business Solutions Architect |
| Chase Liston | ePlus | Business Solutions Architect |
| Kristin Drozdowski | ePlus | Business Solutions Architect |
| Lauren Kerekes | ePlus | Business Solutions Architect / Technical (role text cut off in screenshot) |
| Brad Heim | SEI | OCM Lead – Q2C |
| Gabe Serra | SEI | OCM Lead – P2P |
| Thomas Hardy | SEI | OCM Lead – R2R + BI |
| Annibelle Chatman | SEI | Technical SME (SEI & ePlus) |
| Michael Shugarman | SEI | Technical SME (SEI & ePlus) |
| Pam Buitendorp | SEI | Legacy tracker owner |
| Katie Schneider | SEI | Program Manager |
| Melinda Fox | ePlus | VP, IT |
| Jay Surface | Hackett | Engagement Principal |
| Jason Hanna | SEI | Program Lead |
| Gary Wilkinson | ePlus | Added from legacy RAID log |
| Korey Bliss | ePlus | Added from legacy RAID log |
| Anu Nandyala | ePlus | Added from legacy RAID log |
| David Gillespie | SEI | Added from legacy RAID log |
| Nishant Shah | ePlus | Added from legacy RAID log |
| Riya Shrestha | ePlus | Added from legacy RAID log |
| Mike Yeatman | ePlus | Added from legacy RAID log |
| Eddie Zucker | Hackett | Added from legacy RAID log |
| Siddhanth Shetty | Hackett | Added from legacy RAID log |
| PJ Patel | Hackett | Program Director |
| Krunal Kapadia | Hackett | FCC Lead |
| Chris Khoury | Hackett | EDM Lead |
| Mohammad Mehkari | Hackett | EPB Lead |
| Jeevan Mahajanshetti | Hackett | SCM Lead |
| Jonathan Stevenson | Hackett | Tech Lead |

Differences from the other documents: "Janis Ditota" (org chart: Janice), "Siddhanth Shetty" (resources file: Sid), "PJ Patel", "Mohammad Mehkari", and Lauren Kerekes recorded as ePlus here but SEI on the org chart. People on the program but not in RAID_Contacts include Elaine Marion, Nabil Kaiser, Ramya Bharathi, Sachin Bhabad, Brandon Kostecka, Chintan Dave, Murray Shevlin and Annie Gebhardt.

### Executive sponsor

| Name | Role | Org |
|---|---|---|
| Elaine Marion | Executive Sponsor | ePlus |

### Hackett resources (Hackett_Resources.xlsx)

| Name as listed | Role | Org |
|---|---|---|
| Jay Surface | Engagement Principal / Financials Solution Architect; Program Manager – SI | Hackett |
| PJ Patel | PM / Testing Lead | Hackett |
| Eddie Zucker | Data Lead | Hackett |
| Jeevan Mahajanshetti | SCM Solution Architect | Hackett |
| Jonathan Stevenson | Technical Architect | Hackett |
| Krunal Kapadia | FCCS Architect | Hackett |
| Mohammad Mehkari | EPBCS Architect | Hackett |
| Chris Khoury | EDMCS Architect | Hackett |
| Sid Shetty (RAID_Contacts: Siddhanth Shetty) | Benchmark Lead | Hackett |
| Murray Shevlin | Benchmark Analysis & Support | Hackett |
| Annie Gebhardt | Benchmark Analysis & Support | Hackett |
| Paresh | CX ePlus Executive Relationship | Suavis |
| Sudeep Pendharkar | Sales, CPQ, Post-Sales Service | Suavis |
| Poonam Nagpure | Subscription Cloud, Revenue Management Cloud, Enterprise Contracts | Suavis |
| Satish Das | Commerce Cloud, CX Solution Architecture | Suavis |
| Akhil Ahmed | Commerce Cloud, CX Solution Architecture | Suavis |

### Program team (org chart, team view)

| Name | Role | Area | Org |
|---|---|---|---|
| Jason Hanna | Program Director | PMO | SEI |
| Katie Schneider | Program Manager | PMO | SEI |
| Nishant Shah | ERP Delivery Manager (PMO); Technical Lead – D365, OpenAir, WMS (Technical Architecture) | PMO, Technical | NetWeb |
| Brad Heim | OCM Lead | OCM | SEI |
| Gabe Serra | OCM Support | OCM | SEI |
| Thomas Hardy | OCM Support | OCM | SEI |
| Chintan Dave | Quality & Testing Lead | Quality & Testing | NetWeb |
| (TBD) | Quality & Testing | Quality & Testing | Hackett |
| Michael Shugarman | D&A Lead | Data & Analytics | SEI |
| Nabil Kaiser | D&A PM | Data & Analytics | SEI |
| Annibelle Chatman | MDM Lead | Data & Analytics | SEI |
| Ramya Bharathi | Data Strategy & Architecture | Data & Analytics | ePlus |
| Korey Bliss | Data Conversion / Migration | Data & Analytics | ePlus |
| Lauren Kerekes | Reporting & Analytics | Data & Analytics | SEI |
| Sachin Bhabad | Data Governance | Data & Analytics | ePlus |
| Chase Liston | Technical Lead – UKG; IT Business Solution Architect – P2P | Technical, BSA | ePlus |
| Gary Wilkinson | Security / Compliance | Technical | ePlus |
| (TBD) | Support Readiness Lead | Technical | NetWeb |
| Anu Nandyala | Integration Development | Technical | ePlus |
| Brandon Kostecka | Technical Lead | Technical | Bailiwick |
| Melinda Fox | BSA Lead | Business Solution Architecture | ePlus |
| Josh Eden | IT Business Solution Architect – Q2C | Business Solution Architecture | ePlus |
| Kristin Drozdowski | IT Business Solution Architect – R2R | Business Solution Architecture | ePlus |

### Business Process & Data Owners (all ePlus)

These are the decision makers and data owners for their domains. Use them to propose an owner when the session doesn't name one (always as a question; see Part 3 (Names and owners)). Their workstreams use the org chart's labels (Q2C, R2R, P2P, BI), which are not the RAID log's Workstream values. Pods in the RAID log are named after these owners (e.g., "POD Reine" for Reine Natour's BI pod).

| Owner | Workstream(s) | Domain |
|---|---|---|
| Joe Mauck | Q2C, P2P | Product/service development; supply chain planning; procurement; recalls/trade-ins; Item/Vendor/Site Master; Purchase Orders |
| Deanna Davenport | Q2C | Markets and customer capabilities; customer service strategy, contacts and satisfaction; Customer Master |
| John Bengivenni | Q2C | Pricing strategy; pricing management; sales strategy; Pricing |
| Melissa Dawson | Q2C | Sales plans; Quotes, Sales Orders, Accounts and Opportunities |
| David Kloes | Q2C, P2P | Configure/test product; service delivery governance and strategies |
| Greg Weiner | Q2C | Service delivery resources and systems; service delivery; after-sales service; Service Orders |
| Leah Green | Q2C | Revenue accounting; Accounts Receivable and Invoices |
| Jon Moats | R2R | Planning and management accounting; Company Master, Chart of Accounts Master and Budget |
| Bill Roos | R2R | General accounting and reporting; fixed-asset project accounting; General Ledger |
| Janis Ditota (org chart: Janice) | R2R | Global trade services; Trade |
| Jim Belger | R2R | Internal controls; Account Balances, Assets, Inventory Valuation and Revenue Recognition |
| Carolyn Lang | R2R | Taxes; Tax |
| Alisa Barlow | R2R, P2P | Treasury operations; international funds/consolidation; Bank/Treasury; Accounts payable and expense reimbursements; Accounts Payable |
| Issa Abdi | P2P | Logistics and warehousing; Freight, Fulfillment, Inventory/Warehouse Operations and Returns/RMAs |
| Kevin Lee | P2P | Maintain assets; manage asset end-of-life |
| Reine Natour | BI | Measure and benchmark; develop, manage and deliver analytics; Metrics / KPIs |

Where one domain could match two owners (e.g., procurement and Purchase Orders sit with Joe Mauck in both Q2C and P2P), propose that one owner. Where an item touches two owners' domains, list both options in the question.

### Names seen in the Integrated RAID Log (not on the documents above)

| Name as used in the log | Assigned Org recorded in the log | Notes |
|---|---|---|
| David Gillespie | SEI | Also appears as david.gillespie@eplus.com |
| Pam Buitendorp | SEI | |
| Riya Shrestha | ePlus | |
| Siddhanth Shetty | Hackett | Same person as Sid Shetty on the Hackett resources list; also misspelled "Siddhant" once |
| Anu Nandyala | ePlus | Also appears as anandyala@eplus.com |

Use these to recognize names. Org is still recorded by the rule above, not by what the legacy rows say.


# Part 5: Bringing in another RAID log or action register

When the user asks to bring items from another log (a legacy RAID log, an action register, a tracker) into the Integrated RAID Log, every source row is a candidate and every one must be accounted for. The rest of Part 1 (types, columns, ratings, people, no RAID numbers, the build) still applies.

### Steps

1. Read the Integrated RAID Log export and every source file in full.
2. For each source row, decide one disposition:
   - New item
   - Consolidated into new item
   - Already in Integrated RAID Log (name the existing Title)
   - Not added (completed)
   - Not added (your decision)
   - Pending your decision (ask, as in Step 5)

   When two sources describe the same item (e.g., a register action and a legacy row), one maps to the other; owners or details that conflict between them are questions, not choices.
3. If the user says existing rows won't be updated, never propose updates. An item that answers an existing open row is added as its own row, with "Related: <existing Title>" in Notes, and the summary says the existing row is still open.
4. Consolidate where items share a topic and outcome (e.g., two scheduling actions for the same sessions, a risk and the action that exists only to resolve it), keeping every owner in Assigned To or Notes ("Co-owners: …").
5. Record every source row in the spec's `reconciliation` list, and the size of each source in `reconciliation_sources`:

   ```json
   "reconciliation": [ { "Source": "Legacy RAID Log", "Source Ref": "Row 14", "Source Title": "...", "Disposition": "New item", "Maps To": "<new or existing Title>", "Where": "Integrated RAID Log tab", "Notes": "" } ],
   "reconciliation_sources": [ { "Source": "Legacy RAID Log", "Rows": 87 } ]
   ```

   `Source Ref` is the row number in the source file or the register's own ID, never a RAID number. `Rows` is the number of data rows in that source file, counted from the file itself, not from your list. The build adds a Source Reconciliation tab and refuses to write if a source's reconciliation rows don't equal its `Rows`, if a Disposition isn't one of the six above, or if `Maps To` isn't the Title of a new item (New item, Consolidated) or an existing row (Already in). Rows still "Pending your decision" produce a warning.
6. Put "Legacy: <source name>" (and any register IDs, e.g., "Action Register: A-016") at the start of each new item's Notes.

### Converting rows from the legacy 49-column RAID Log

| Legacy | Integrated RAID Log |
|---|---|
| Action with Status "Pending Decision" (or an action whose substance is a decision) | Decision, Status Open, KDD ticked if it was |
| Decision, Closed | Decision, Closed / Resolved, Date Closed = legacy Date Reported, Resolution carried over |
| Action, Open | Action, Not Started (In Progress if the sources show work under way) |
| Risk or Issue, Open | Same type, Open |
| Severity | Impact on Risks and Issues (High if it was Critical); also Severity (Issue Only) on Issues |
| Criticality | Criticality |
| (none) | Probability on Risks: assess from the description and flag it |
| RAID Short Description / RAID Description | Title / Description |
| Date Reported | Date Identified |
| Next Steps | Mitigation Plan on Risks and Issues; otherwise Notes as "Next steps: …" |
| Collaborator | Notes as "Co-owners: …" |
| Design Authority / Scope | Design Authority Escalation / Scope Change |
| Client Owner, Owner, Target Resolution Date, SR Open, SR Sev | Not carried (no matching column) |
| Assigned To blank | Use the legacy Hackett Owner if they're on the Hackett list, and flag it |
| Hackett Owner not on the Hackett list | Leave Hackett Owner blank and flag it |
| References to other rows by RAID number | Replace with that row's Title, or drop and flag if the reference looks wrong |

### Legacy module names

| Legacy module | Module in the new dropdown |
|---|---|
| Inventory-Costing | Cost Management |
| Inventory-Receiving | Inventory Management |
| PIM / Product Information Management | Product Hub |
| Fixed Assets | Assets |
| Accounts Payable | Payables |
| Accounts Receivable | Receivables |
| Financial Planning, Workforce Planning | Planning |
| Financial Close Consolidation | Financial Consolidation & Close |
| Conversions | FBDI / HDL & conversion tooling |
| Integrations | Oracle Integration Cloud |
| Program Management, Change Management, General | N/A – Program-level |
| Custom Reports, Customer Experience (CX), Enterprise Data Management (when it meant data governance rather than the EPM product) | Map by content |


# Part 6: Helper script (raid_tool.py)

Save this as `scripts/raid_tool.py`. It needs Python 3 with `pandas`, `openpyxl` and `python-docx`, and `assets/config.json` (not included here).

```python
#!/usr/bin/env python3
"""RAID log helper for the ePlus RAID skill.

Commands
  read   --log LOG                      Summarise the existing RAID log (rows, column check, hygiene flags)
  dupes  --log LOG --candidates C.json  Shortlist possible duplicates for candidate items
  text   --file FILE                    Print a transcript or notes file (.txt .vtt .md .docx) as plain text
  build  --spec SPEC.json --out OUT.xlsx [--log LOG] [--allow-column-mismatch]
                                        Validate the spec, write the workbook, and copy the
                                        transcripts into a folder beside it

The duplicate shortlist is only a first pass on wording. The final call on whether two
items are the same is a judgment about meaning, made by reading both.
"""
import argparse
import datetime as dt
import json
import re
import shutil
import sys
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONFIG_PATH = HERE.parent / "assets" / "config.json"

STOP = set("""the a an and or of to for in on with by is are be will need needs must should from at as
that this it its into within between vs versus via per not can may also have has what which who how
their they them there team need needed currently current""".split())

DISPOSITIONS = ["New item", "Consolidated into new item", "Already in Integrated RAID Log",
                "Not added (completed)", "Not added (your decision)", "Pending your decision"]

# "RAID 12", "RAID-12", "RAID #12", but not a date such as "RAID_2026-09-30"
ID_PAT = re.compile(r"\bRAID[\s#_-]*\d{1,5}\b(?![-/.]\d)", re.I)
VTT_TS = re.compile(r"(?:(\d{2,}):)?(\d{2}):(\d{2})\.\d+\s+-->")


# ---------------------------------------------------------------- helpers
def load_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def blank(v):
    return v is None or (isinstance(v, str) and v.strip() == "") or (isinstance(v, float) and v != v)


def text(v):
    if v is None:
        return ""
    if isinstance(v, (dt.date, dt.datetime)):
        return v.strftime("%Y-%m-%d")
    return str(v).strip()


def iso_date(v):
    """A date as YYYY-MM-DD, whatever the export gave (Excel date, 07/14/26, 2026-07-14).
    Returns the text unchanged if it isn't a recognisable date."""
    if blank(v):
        return ""
    if isinstance(v, (dt.date, dt.datetime)):
        return v.strftime("%Y-%m-%d")
    s = str(v).strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%y", "%m/%d/%Y", "%Y-%m-%d %H:%M:%S"):
        try:
            return dt.datetime.strptime(s, fmt).strftime("%Y-%m-%d")
        except ValueError:
            pass
    return s


def is_iso(v):
    try:
        dt.date.fromisoformat(str(v))
        return True
    except ValueError:
        return False


def norm_title(s):
    """Titles identify items, so compare them ignoring case and spacing."""
    return " ".join(text(s).split()).casefold()


def load_log(path):
    import pandas as pd
    p = Path(path)
    if p.suffix.lower() == ".csv":
        df = pd.read_csv(p, dtype=object, keep_default_na=False)
    else:
        xl = pd.ExcelFile(p)
        wanted = [cfgv().get("output_format", {}).get("sheet_name"), "Integrated RAID Log", "RAID Log"]
        sheet = next((s for s in wanted if s and s in xl.sheet_names), xl.sheet_names[0])
        df = pd.read_excel(p, sheet_name=sheet, dtype=object)
    df.columns = [str(c).strip() for c in df.columns]
    rows = []
    for rec in df.to_dict("records"):
        rec = {k: (None if blank(v) else v) for k, v in rec.items()}
        if any(v is not None for v in rec.values()):
            rows.append(rec)
    return list(df.columns), rows


def read_vtt(lines):
    """Spoken lines of a WebVTT file, each cue's first line prefixed with [HH:MM:SS].
    Drops the header, NOTE blocks and cue identifiers (Teams writes one above each timestamp)."""
    out, stamp, in_note = [], None, False
    for i, ln in enumerate(lines):
        s = ln.strip()
        if not s:
            in_note = False
            continue
        if in_note:
            continue
        prev_blank = i == 0 or not lines[i - 1].strip()
        if i == 0 and s.startswith("WEBVTT"):
            continue
        if prev_blank and (s == "NOTE" or s.startswith(("NOTE ", "NOTE\t"))):
            in_note = True
            continue
        m = VTT_TS.match(s)
        if m:
            stamp = f"{m.group(1) or '00'}:{m.group(2)}:{m.group(3)}"
            continue
        nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
        if prev_blank and VTT_TS.match(nxt):
            continue  # cue identifier
        txt = re.sub(r"<v ([^>]+)>", r"\1: ", s)
        txt = re.sub(r"</?[a-zA-Z][^>]*>", "", txt).strip()
        if not txt:
            continue
        out.append(f"[{stamp}] {txt}" if stamp else txt)
        stamp = None
    return out


def read_source_text(path):
    """Plain text of a transcript or notes file, one list item per line."""
    p = Path(path)
    suf = p.suffix.lower()
    if suf == ".docx":
        import docx
        d = docx.Document(str(p))
        lines = [para.text for para in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                lines.append(" | ".join(c.text.strip() for c in row.cells))
    else:
        lines = p.read_text(encoding="utf-8-sig", errors="replace").splitlines()
        if suf == ".vtt":
            lines = read_vtt(lines)
    return [ln.rstrip() for ln in lines if ln.strip()]


def cmd_text(args):
    for ln in read_source_text(args.file):
        print(ln)


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2}


def similarity(a, b):
    ta = tokens(a["short"] + " " + a["description"])
    tb = tokens(b["short"] + " " + b["description"])
    if not ta or not tb:
        return 0.0
    inter = len(ta & tb)
    jac = inter / len(ta | tb)
    contain = inter / min(len(ta), len(tb))
    sr = SequenceMatcher(None, a["short"].lower(), b["short"].lower()).ratio()
    score = 0.45 * contain + 0.25 * jac + 0.30 * sr
    if a.get("module") and a.get("module") == b.get("module"):
        score += 0.10
    return round(min(score, 1.0), 3)


_CFG = None


def cfgv():
    global _CFG
    if _CFG is None:
        _CFG = load_config()
    return _CFG


def TITLE():
    return cfgv()["title_col"]


def DESC():
    return cfgv()["description_col"]


def DATE_ID():
    return cfgv()["date_identified_col"]


def as_item(r):
    return {
        "date_identified": iso_date(r.get(DATE_ID())),
        "type": text(r.get("RAID Type")),
        "status": text(r.get("Status")),
        "workstream": text(r.get("Workstream")),
        "pod": text(r.get("Pod")),
        "module": text(r.get("Module")),
        "short": text(r.get(TITLE())),
        "description": text(r.get(DESC())),
        "mitigation_plan": text(r.get("Mitigation Plan")),
        "resolution": text(r.get("Resolution")),
        "notes": text(r.get("Notes")),
    }


# ---------------------------------------------------------------- read
def cmd_read(args):
    cfg = cfgv()
    cols, rows = load_log(args.log)
    missing = [c for c in cfg["columns"] if c not in cols]
    extra = [c for c in cols if c not in cfg["columns"]]
    hygiene = []
    closed = set(cfg["closed_statuses"])
    open_dec = [r for r in rows if text(r.get("RAID Type")) == "Decision" and text(r.get("Status")) not in closed]
    if open_dec:
        hygiene.append(f"{len(open_dec)} existing Decision rows are still open (Not Started / Open / In Progress). "
                       "Check new decisions against them: a session that settles one is an update, not a new row.")
    for r in rows:
        t = text(r.get(TITLE()))
        if not text(r.get("Status")):
            hygiene.append(f"'{t}': Status is blank.")
        if not t:
            hygiene.append(f"Row with Description '{text(r.get(DESC()))[:60]}…' has no Title.")
    counts = Counter(norm_title(r.get(TITLE())) for r in rows if text(r.get(TITLE())))
    shown = set()
    for r in rows:
        t = text(r.get(TITLE()))
        k = norm_title(t)
        if t and counts[k] > 1 and k not in shown:
            shown.add(k)
            hygiene.append(f"'{t}': Title is used by {counts[k]} existing rows; "
                           f"identify these rows by Title plus {DATE_ID()}.")
    for c in cfg["picklists"]:
        if c in cols:
            allowed = cfg["picklists"][c]
            seen_vals = {text(r.get(c)) for r in rows if text(r.get(c))}
            extra_vals = sorted(v for v in seen_vals if allowed and v not in allowed)
            if extra_vals:
                hygiene.append(f"Column '{c}' has values not in the skill's value set: {extra_vals}")
    out = {
        "row_count": len(rows),
        "missing_columns": missing,
        "unexpected_columns": extra,
        "hygiene_flags": hygiene,
        "rows": [as_item(r) for r in rows],
    }
    print(json.dumps(out, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- dupes
def cmd_dupes(args):
    _, rows = load_log(args.log) if args.log else ([], [])
    existing = [as_item(r) for r in rows]
    cands = read_json(args.candidates)
    for c in cands:
        c.setdefault("module", "")
        c["short"] = c.get("short", "") or ""
        c["description"] = c.get("description", "") or ""
    report = []
    for i, c in enumerate(cands):
        hits = []
        for e in existing:
            s = similarity(c, e)
            if s >= args.threshold:
                hits.append({"against": "existing", "short": e["short"], "date_identified": e["date_identified"],
                             "score": s, "status": e["status"], "type": e["type"]})
        for j, o in enumerate(cands):
            if j == i:
                continue
            s = similarity(c, o)
            if s >= args.threshold:
                hits.append({"against": "candidate", "short": o["short"], "score": s})
        hits.sort(key=lambda h: -h["score"])
        report.append({"candidate": c.get("key", i), "short": c["short"], "matches": hits[: args.top]})
    print(json.dumps(report, indent=1, ensure_ascii=False))


# ---------------------------------------------------------------- build
def split_names(v):
    return [] if blank(v) else [n.strip() for n in re.split(r"[;,]", str(v)) if n.strip()]


def canonical_hackett(cfg):
    names = {}
    for full, aliases in cfg["hackett_team"].items():
        names[full.lower()] = full
        for a in aliases:
            names[a.lower()] = full
    return names


def validate(spec, cfg, log_rows):
    errors, warnings = [], []
    cols = set(cfg["columns"])
    date_cols = set(cfg["date_columns"])
    hackett = canonical_hackett(cfg)
    hackett_full = set(cfg["hackett_team"].keys())
    DEFAULT_BASIS = "Default owner by workstream"

    def org_of(nm):
        # Hackett if on the Hackett team list; everyone else is recorded as ePlus
        if nm in hackett_full or nm.lower() in hackett:
            return cfg["hackett_org"]
        return cfg["client_org"]

    existing_by_title = {}
    for r in log_rows:
        if text(r.get(TITLE())):
            existing_by_title.setdefault(norm_title(r.get(TITLE())), []).append(r)
    new_titles = {norm_title(i.get(TITLE())) for i in spec.get("new_items", []) if text(i.get(TITLE()))}
    seen = set()
    formula_used = set()
    closed = set(cfg["closed_statuses"])

    for n, item in enumerate(spec.get("new_items", []), 1):
        rid = text(item.get(TITLE())) or f"(item {n})"
        tag = f"'{rid}'"
        for k in item:
            if k not in cols:
                errors.append(f"{tag}: unknown column '{k}'")
        for c in cfg["required"]:
            if blank(item.get(c)):
                errors.append(f"{tag}: required column '{c}' is blank")
        for c in cfg["always_blank"]:
            if not blank(item.get(c)):
                errors.append(f"{tag}: '{c}' must be left blank")
        for c, allowed in cfg["picklists"].items():
            v = item.get(c)
            if blank(v):
                continue
            if not allowed:
                errors.append(f"{tag}: '{c}' has no confirmed values yet, so it must stay blank (ask the user)")
            elif v not in allowed:
                errors.append(f"{tag}: '{c}' value '{v}' is not in the picklist")
        for c in cfg.get("formula_columns", []):
            if not blank(item.get(c)):
                formula_used.add(c)
        for c in cfg["checkbox_columns"]:
            v = item.get(c)
            if not blank(v) and v is not True:
                errors.append(f"{tag}: checkbox '{c}' must be true or omitted (got {v!r})")
        for c in cfg["date_columns"]:
            v = item.get(c)
            if not blank(v) and not is_iso(v):
                errors.append(f"{tag}: '{c}' must be YYYY-MM-DD (got {v!r})")
        key = norm_title(rid)
        if key in seen:
            errors.append(f"{tag}: Title used twice in this batch (it identifies the item, so make each unique)")
        seen.add(key)
        if key in existing_by_title:
            errors.append(f"{tag}: an existing row has the same Title (ignoring case and spacing); "
                          "check for a duplicate or make it distinct")

        typ, st = item.get("RAID Type"), item.get("Status")
        tname = typ or "item"
        if typ == "Decision":
            if st in closed and st not in cfg["decision_closed_statuses"]:
                errors.append(f"{tag}: an agreed Decision's Status must be one of {cfg['decision_closed_statuses']}")
            if st in closed and blank(item.get("Resolution")):
                errors.append(f"{tag}: agreed Decision needs a Resolution stating what was decided")
            if st in closed and blank(item.get("Date Closed")):
                errors.append(f"{tag}: agreed Decision needs a Date Closed (the date of the session that agreed it)")
        else:
            if st in closed and not (typ == "Risk" and st == "Accepted"):
                warnings.append(f"{tag}: {tname} is '{st}'. Only agreed decisions and accepted risks should be closed on a new row")
            if st in closed and blank(item.get("Date Closed")):
                warnings.append(f"{tag}: Status '{st}' but no Date Closed")
        if st in cfg.get("existing_rows_only_statuses", []):
            errors.append(f"{tag}: '{st}' is only for updating existing rows, not new items")
        if st == "Accepted" and typ != "Risk":
            errors.append(f"{tag}: 'Accepted' is for Risks the session agreed to accept; an agreed Decision is 'Closed / Resolved'")
        if st not in closed and not blank(item.get("Date Closed")):
            errors.append(f"{tag}: Date Closed is filled but Status '{st}' is not a closed status")
        if not blank(item.get("SR Status")) and blank(item.get("Oracle SR/Note Number")):
            warnings.append(f"{tag}: SR Status filled but no Oracle SR/Note Number")
        if st not in closed and not blank(item.get("Resolution")):
            warnings.append(f"{tag}: open item has a Resolution")
        # type-specific rating columns
        if not blank(item.get("Severity (Issue Only)")) and typ != "Issue":
            errors.append(f"{tag}: Severity is for Issues only")
        if not blank(item.get("Probability (Risk Only)")) and typ != "Risk":
            errors.append(f"{tag}: Probability is for Risks only")
        if typ == "Risk":
            for c in ("Impact", "Probability (Risk Only)"):
                if blank(item.get(c)):
                    warnings.append(f"{tag}: Risk has no {c} (flag it)")
        if typ == "Issue":
            for c in ("Impact", "Severity (Issue Only)"):
                if blank(item.get(c)):
                    warnings.append(f"{tag}: Issue has no {c} (flag it)")
        if blank(item.get("Criticality")):
            warnings.append(f"{tag}: Criticality is blank (rate it, or flag why it can't be rated)")
        if typ in ("Action", "Decision", "Assumption") and not blank(item.get("Impact")):
            warnings.append(f"{tag}: Impact is filled on a {typ}; it's normally used on Risks and Issues")
        if typ not in ("Risk", "Issue") and not blank(item.get("Mitigation Plan")):
            warnings.append(f"{tag}: Mitigation Plan is filled on a {tname}; it's normally used on Risks and Issues")

        if cfg.get("current_phase") and not blank(item.get("Project Phase")) and item.get("Project Phase") != cfg["current_phase"]:
            warnings.append(f"{tag}: Project Phase is '{item.get('Project Phase')}' but the program is in '{cfg['current_phase']}'")
        kdd_opts = [c for c in cols if c.startswith("KDD_Option") and not blank(item.get(c))]
        if kdd_opts and item.get("KDD") is not True:
            warnings.append(f"{tag}: KDD options filled but KDD box not ticked")

        ho, at, org = item.get("Hackett Owner"), item.get("Assigned To"), item.get("Assigned Org")
        for nm in split_names(ho):
            if nm not in hackett_full:
                errors.append(f"{tag}: Hackett Owner '{nm}' is not on the Hackett team list")
        at_names = split_names(at)
        if at_names:
            orgs = {org_of(nm) for nm in at_names}
            if len(orgs) > 1:
                errors.append(f"{tag}: Assigned To mixes people from {sorted(orgs)}; use one org and put others in Notes as co-owners")
            want = next(iter(orgs))
            if not blank(org) and len(orgs) == 1 and org != want:
                errors.append(f"{tag}: Assigned Org '{org}' does not match Assigned To '{at}' ({want})")
            for nm in at_names:
                if nm.lower() in hackett and nm not in hackett_full:
                    warnings.append(f"{tag}: Assigned To '{nm}' should use the full name '{hackett[nm.lower()]}'")
        elif typ == "Action":
            warnings.append(f"{tag}: Action has no Assigned To (flag it for the user)")

        short = text(item.get(TITLE()))
        if len(short.split()) > cfg["short_description_max_words"]:
            warnings.append(f"{tag}: Title is {len(short.split())} words")
        desc = text(item.get(DESC()))
        sentences = [s for s in re.split(r"(?<=[.!?])\s+", desc) if s]
        if len(sentences) > cfg["description_max_sentences"]:
            warnings.append(f"{tag}: Description is {len(sentences)} sentences")

    # people traceability. A person may be listed more than once, with a different Basis each time
    # (e.g. stated in the session for one item, default owner on another).
    PERSON_FIELDS = cfg["person_columns"]
    BASIS = {"Stated in session", "Completed from past material",
             "Proposed owner – confirmed by user", DEFAULT_BASIS, "Needs confirmation"}
    people = {}
    for x in spec.get("people", []):
        name = text(x.get("Resolved Name"))
        people.setdefault(name, set()).add(x.get("Basis"))
        if x.get("Basis") not in BASIS:
            errors.append(f"people: '{name}' has Basis '{x.get('Basis')}', expected one of {sorted(BASIS)}")
        if x.get("Org") not in (cfg["hackett_org"], cfg["client_org"]):
            errors.append(f"people: '{name}' has Org '{x.get('Org')}', expected Hackett or ePlus (everyone who isn't Hackett is ePlus)")
        if name in hackett_full and x.get("Org") != cfg["hackett_org"]:
            errors.append(f"people: '{name}' is on the Hackett team list but Org is '{x.get('Org')}'")
        if name not in hackett_full and x.get("Org") == cfg["hackett_org"]:
            errors.append(f"people: '{name}' is marked Hackett but isn't on the Hackett team list")
        if blank(x.get("Source")):
            errors.append(f"people: '{name}' has no Source")
    contact_rows = cfg.get("contacts", {}).get("people", [])
    contacts = {x["Name"] for x in contact_rows}
    for x in contact_rows:
        if (x.get("Organization") or x.get("Org")) == cfg["hackett_org"] and x["Name"] not in hackett_full:
            warnings.append(f"config: '{x['Name']}' is Hackett in RAID_Contacts but not in hackett_team, so the build "
                            "records them as ePlus while the sheet shows Hackett; add them to hackett_team")
    for item in spec.get("new_items", []):
        rid = text(item.get(TITLE()))
        for f in PERSON_FIELDS:
            for nm in split_names(item.get(f)):
                if nm.upper() == "TBD":
                    continue
                if nm not in people:
                    errors.append(f"'{rid}': '{f}' name '{nm}' is not on the people list (Names & Owners tab)")
                elif "Needs confirmation" in people[nm]:
                    warnings.append(f"'{rid}': '{f}' uses '{nm}', whose name still needs confirmation")
                if contacts and nm not in contacts:
                    warnings.append(f"'{rid}': '{f}' name '{nm}' is not in RAID_Contacts, "
                                    "so the sheet's lookups will show 'Not in Contacts' (flag it)")
    for u in spec.get("updates", []):
        if u.get("Field") in PERSON_FIELDS:
            for nm in split_names(u.get("Proposed Value")):
                if nm.upper() != "TBD" and nm not in people:
                    errors.append(f"update '{text(u.get('Existing Item'))}': name '{nm}' is not on the people list")

    # default owners: only where the item carries a "Default Owner" note, and only per the rules
    d = cfg.get("default_owners", {})
    defaulted = {norm_title(n.get("Item")) for n in spec.get("review_notes", []) if n.get("Note Type") == "Default Owner"}
    default_names = set()
    for item in spec.get("new_items", []):
        rid = text(item.get(TITLE()))
        if norm_title(rid) not in defaulted:
            continue
        mod, ws = item.get("Module"), item.get("Workstream")
        allowed = []
        if mod in d.get("by_module", {}):
            allowed.append(sorted(d["by_module"][mod]))
        if mod in d.get("technical_modules", []):
            allowed += [sorted(x) for x in d.get("functional_owner_sets", [])]
        if ws in d.get("by_workstream", {}):
            allowed.append(sorted(d["by_workstream"][ws]))
        got = sorted(split_names(item.get("Assigned To")))
        default_names.update(got)
        if not allowed:
            errors.append(f"'{rid}': neither Module '{mod or ''}' nor Workstream '{ws or ''}' has a default owner, "
                          "so the owner must come from a source or the user")
        elif got not in allowed:
            errors.append(f"'{rid}': default owner {got} doesn't match the rules for Module '{mod or ''}' / "
                          f"Workstream '{ws or ''}' (allowed: {allowed})")
        elif sorted(split_names(item.get("Hackett Owner"))) != got:
            errors.append(f"'{rid}': Hackett Owner must match the default Assigned To {got}")
        for nm in got:
            if nm in people and DEFAULT_BASIS not in people[nm]:
                warnings.append(f"'{rid}': '{nm}' is a default owner here but has no people entry with Basis '{DEFAULT_BASIS}'")
    for name, bases in people.items():
        if DEFAULT_BASIS in bases and name not in default_names:
            warnings.append(f"people: '{name}' has Basis '{DEFAULT_BASIS}' but isn't Assigned To on any item with a Default Owner note")

    if formula_used:
        warnings.append("Populated columns that are column formulas in Smartsheet (values won't take on paste): "
                        + ", ".join(sorted(formula_used)))

    # sessions, sources and review notes
    sessions = {text(x.get("Session")) for x in spec.get("sessions", [])}
    if not sessions:
        errors.append("No sessions listed: every run must record the sessions reviewed")
    notes = spec.get("review_notes", [])
    sourced = {norm_title(n.get("Item")) for n in notes if n.get("Note Type") == "Source"}
    for item in spec.get("new_items", []):
        rid = text(item.get(TITLE()))
        if norm_title(rid) not in sourced:
            errors.append(f"'{rid}': no Source note tracing it to a session")
    update_titles = {norm_title(u.get("Existing Item")) for u in spec.get("updates", [])}
    for t in sorted({text(u.get("Existing Item")) for u in spec.get("updates", [])}):
        if norm_title(t) not in sourced:
            warnings.append(f"update '{t}': no Source note for this update")
    known_items = new_titles | update_titles | {norm_title(x.get("Candidate")) for x in spec.get("duplicates", [])}
    for n in notes:
        if sessions and text(n.get("Session")) not in sessions:
            errors.append(f"review note for '{text(n.get('Item'))}': session '{n.get('Session')}' is not in the sessions list")
        if text(n.get("Item")) and norm_title(n.get("Item")) not in known_items:
            warnings.append(f"review note Item '{text(n.get('Item'))}' doesn't match any new item, update or duplicate "
                            "(check the Title is spelled the same)")
    for s in spec.get("sessions", []):
        name = text(s.get("Session"))
        got = len({norm_title(n.get("Item")) for n in notes if n.get("Note Type") == "Source"
                   and text(n.get("Session")) == name and norm_title(n.get("Item")) in new_titles})
        stated = s.get("New Items")
        if not blank(stated) and str(stated).strip() != str(got):
            warnings.append(f"session '{name}': New Items is {stated} but {got} new item(s) have a Source note from it")
    for t in spec.get("transcripts", []):
        if not Path(str(t.get("path", ""))).exists():
            errors.append(f"transcript file not found: {t.get('path')}")
        if sessions and text(t.get("Session")) not in sessions:
            errors.append(f"transcript '{t.get('path')}': session '{t.get('Session')}' is not in the sessions list")

    # no RAID numbers anywhere (a verbatim quote in a Source note only warns)
    for section in ("new_items", "updates", "duplicates", "review_notes", "people", "sessions", "reconciliation"):
        for row in spec.get(section, []):
            for k, v in row.items():
                if isinstance(v, str) and ID_PAT.search(v):
                    msg = (f"{section}: '{k}' refers to a RAID number ('{ID_PAT.search(v).group(0)}'). "
                           "RAID IDs are reassigned in Smartsheet; refer to items by Title")
                    quote = section == "review_notes" and row.get("Note Type") == "Source" and k == "Detail"
                    (warnings if quote else errors).append(msg + (" (allowed only inside a verbatim quote)" if quote else ""))

    # updates must point at exactly one existing row
    for u in spec.get("updates", []):
        rid, field = text(u.get("Existing Item")), u.get("Field")
        v = u.get("Proposed Value")
        di = u.get("Date Identified")
        if not blank(di) and not is_iso(di):
            errors.append(f"update '{rid}': Date Identified must be YYYY-MM-DD (got {di!r})")
        if field not in cols:
            errors.append(f"update '{rid}': unknown field '{field}'")
            continue
        if field in cfg["always_blank"]:
            errors.append(f"update '{rid}': '{field}' is a formula/blank column and cannot be updated")
        if field in cfg["picklists"] and not blank(v) and v not in cfg["picklists"][field]:
            errors.append(f"update '{rid}': proposed '{field}' value '{v}' is not in the picklist")
        if field in date_cols and not blank(v) and not is_iso(v):
            errors.append(f"update '{rid}': proposed '{field}' must be YYYY-MM-DD (got {v!r})")
        if not log_rows:
            continue
        matches = existing_by_title.get(norm_title(rid), [])
        if not matches:
            errors.append(f"update '{rid}': no existing row has this Title")
            continue
        if len(matches) > 1:
            matches = [r for r in matches if iso_date(r.get(DATE_ID())) == iso_date(di)]
            if len(matches) != 1:
                errors.append(f"update '{rid}': more than one existing row has this Title; give the Date Identified "
                              f"of the one meant (got {di!r}, which matches {len(matches)})")
                continue

        def cmp(x, is_date=field in date_cols):
            t = iso_date(x) if is_date else text(x)
            t = " ".join(t.split()).casefold()
            return "" if t in ("false", "0") else t

        if cmp(matches[0].get(field)) != cmp(u.get("Current Value")):
            warnings.append(f"update '{rid}': Current Value for '{field}' is {text(u.get('Current Value'))!r} "
                            f"but the log has {text(matches[0].get(field))!r}")

    # reconciliation (bringing in another log)
    recon = spec.get("reconciliation", [])
    if recon:
        for row in recon:
            ref = f"reconciliation {text(row.get('Source'))} / {text(row.get('Source Ref'))}"
            disp, maps = row.get("Disposition"), norm_title(row.get("Maps To"))
            if disp not in DISPOSITIONS:
                errors.append(f"{ref}: Disposition '{disp}' is not one of {DISPOSITIONS}")
            elif disp in DISPOSITIONS[:2] and maps not in new_titles:
                errors.append(f"{ref}: Maps To '{text(row.get('Maps To'))}' is not the Title of a new item")
            elif disp == DISPOSITIONS[2] and log_rows and maps not in existing_by_title:
                errors.append(f"{ref}: Maps To '{text(row.get('Maps To'))}' is not the Title of an existing row")
            elif disp == DISPOSITIONS[5]:
                warnings.append(f"{ref}: still 'Pending your decision'")
        per_source = Counter(text(row.get("Source")) for row in recon)
        stated = {text(s.get("Source")): s.get("Rows") for s in spec.get("reconciliation_sources", [])}
        if not stated:
            warnings.append("reconciliation: no reconciliation_sources given, so row counts per source were not checked")
        for src in sorted(set(per_source) | set(stated)):
            if src in stated and per_source.get(src, 0) != stated[src]:
                errors.append(f"reconciliation: source '{src}' has {stated[src]} rows but {per_source.get(src, 0)} "
                              "are accounted for")
            elif stated and src not in stated:
                errors.append(f"reconciliation: source '{src}' is not listed in reconciliation_sources")
    return errors, warnings


def write_workbook(spec, cfg, out):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    head_font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    head_fill = PatternFill("solid", fgColor="1F3864")
    body_font = Font(name="Arial", size=10)
    wrap = Alignment(wrap_text=True, vertical="top")
    wide = {"Description": 60, "Mitigation Plan": 45, "Resolution": 45, "Notes": 45, "Title": 38,
            "Detail": 70, "Current Value": 40, "Proposed Value": 40, "Reason": 50,
            "Candidate Description": 55, "Existing Description": 55,
            "Source Title": 50, "Maps To": 50, "Disposition": 28}

    def sheet(ws, headers, rows):
        ws.append(headers)
        for c in ws[1]:
            c.font, c.fill, c.alignment = head_font, head_fill, Alignment(wrap_text=True, vertical="center")
        for r in rows:
            vals = []
            for h in headers:
                v = r.get(h)
                if h in cfg["date_columns"] and not blank(v) and is_iso(v):
                    v = dt.date.fromisoformat(str(v))
                vals.append(None if blank(v) else v)
            ws.append(vals)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font, c.alignment = body_font, wrap
                if isinstance(c.value, dt.date):
                    c.number_format = "mm/dd/yyyy"
        for i, h in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = wide.get(h, max(12, min(24, len(h) + 2)))
        ws.freeze_panes = "A2"

    def log_sheet(ws, headers, rows):
        """Main tab: same layout and formatting as the Integrated RAID Log export."""
        of = cfg.get("output_format", {})
        hf = of.get("header_font", ["Arial", 12, True])
        bf = of.get("body_font", ["Arial", 10])
        ws.append(headers)
        for c in ws[1]:
            c.font = Font(name=hf[0], size=hf[1], bold=hf[2])
        for r in rows:
            vals = []
            for h in headers:
                v = r.get(h)
                if h in cfg["date_columns"] and not blank(v):
                    v = dt.datetime.fromisoformat(str(v))
                vals.append(None if blank(v) else v)
            ws.append(vals)
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name=bf[0], size=bf[1])
                c.alignment = Alignment(horizontal="left", vertical=of.get("vertical", "center"), wrap_text=of.get("wrap", True))
                if isinstance(c.value, dt.datetime):
                    c.number_format = of.get("date_format", "MM/dd/yy")
        widths = cfg.get("column_widths", {})
        for i, h in enumerate(headers, 1):
            ws.column_dimensions[get_column_letter(i)].width = widths.get(h, 13)

    wb = Workbook()
    ws = wb.active
    ws.title = cfg.get("output_format", {}).get("sheet_name", "New RAIDs")
    log_sheet(ws, cfg["columns"], spec.get("new_items", []))
    sheet(wb.create_sheet("Updates to Existing"),
          ["Existing Item", "Date Identified", "Field", "Current Value", "Proposed Value", "Reason"], spec.get("updates", []))
    sheet(wb.create_sheet("Duplicate Review"),
          ["Candidate", "Candidate Description", "Existing Item", "Existing Description", "Outcome", "Reason"],
          spec.get("duplicates", []))
    sheet(wb.create_sheet("Review Notes"),
          ["Item", "Session", "Note Type", "Detail"], spec.get("review_notes", []))
    sheet(wb.create_sheet("Names & Owners"),
          ["Name as Heard", "Resolved Name", "Org", "Role", "Source", "Basis"], spec.get("people", []))
    if spec.get("reconciliation"):
        sheet(wb.create_sheet("Source Reconciliation"),
              ["Source", "Source Ref", "Source Title", "Disposition", "Maps To", "Where", "Notes"],
              spec["reconciliation"])
    sheet(wb.create_sheet("Sessions Reviewed"),
          ["Session", "Date", "Sources Reviewed", "Location", "New Items", "Updates", "Skipped"],
          spec.get("sessions", []))
    trows = []
    for t in spec.get("transcripts", []):
        for i, ln in enumerate(read_source_text(t["path"]), 1):
            trows.append({"Session": t.get("Session"), "File": t.get("_name") or Path(t["path"]).name,
                          "Line": i, "Text": ln[:32000]})
    ws_t = wb.create_sheet("Transcripts")
    sheet(ws_t, ["Session", "File", "Line", "Text"], trows)
    ws_t.column_dimensions["D"].width = 110
    wb.save(out)


def cmd_build(args):
    cfg = cfgv()
    spec = read_json(args.spec)
    log_cols, log_rows = load_log(args.log) if args.log else ([], [])
    if log_cols:
        missing = [c for c in cfg["columns"] if c not in log_cols]
        extra = [c for c in log_cols if c not in cfg["columns"]]
        if missing or extra:
            print(f"{'WARNING' if args.allow_column_mismatch else 'ERROR'}: the log export's columns differ from "
                  f"config: missing {missing}, extra {extra}. Rows built in config's order would not line up "
                  "when pasted into the sheet.")
            if not args.allow_column_mismatch:
                print("Update 'columns' in assets/config.json to match the sheet (tell the user), or rerun with "
                      "--allow-column-mismatch if the user confirms the difference doesn't matter. Workbook not written.")
                sys.exit(1)
        elif list(log_cols) != cfg["columns"]:
            cfg["columns"] = list(log_cols)
            print("NOTE: the log export's column order differs from config; using the export's order.")
    errors, warnings = validate(spec, cfg, log_rows)
    for w in warnings:
        print("WARNING:", w)
    if errors:
        for e in errors:
            print("ERROR:", e)
        print(f"\n{len(errors)} error(s). Workbook not written.")
        sys.exit(1)
    # two sessions can have transcripts with the same file name; keep both
    used = set()
    for t in spec.get("transcripts", []):
        name = Path(t["path"]).name
        if name.lower() in used:
            name = re.sub(r"[^\w.-]+", "_", text(t.get("Session"))) + "_" + name
        used.add(name.lower())
        t["_name"] = name
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    write_workbook(spec, cfg, args.out)
    if spec.get("transcripts"):
        folder = Path(args.out).with_name(Path(args.out).stem + "_transcripts")
        folder.mkdir(parents=True, exist_ok=True)
        for t in spec["transcripts"]:
            dest = folder / t["_name"]
            shutil.copy2(t["path"], dest)
            print("Attached:", dest)
    print(f"Wrote {args.out}: {len(spec.get('new_items', []))} new, {len(spec.get('updates', []))} updates, "
          f"{len(spec.get('duplicates', []))} duplicate-review rows, {len(warnings)} warning(s).")


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("read"); r.add_argument("--log", required=True); r.set_defaults(f=cmd_read)
    d = sub.add_parser("dupes"); d.add_argument("--log"); d.add_argument("--candidates", required=True)
    d.add_argument("--threshold", type=float, default=0.25); d.add_argument("--top", type=int, default=5)
    d.set_defaults(f=cmd_dupes)
    t = sub.add_parser("text"); t.add_argument("--file", required=True); t.set_defaults(f=cmd_text)
    b = sub.add_parser("build"); b.add_argument("--spec", required=True); b.add_argument("--out", required=True)
    b.add_argument("--log"); b.add_argument("--allow-column-mismatch", action="store_true")
    b.set_defaults(f=cmd_build)
    args = ap.parse_args()
    args.f(args)


if __name__ == "__main__":
    main()
```
