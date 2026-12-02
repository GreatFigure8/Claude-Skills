---
name: eplus-raid-log
description: Build RAID log entries (Risks, Assumptions, Issues, Actions, Decisions, KDDs) for the ePlus Zenith Oracle Fusion program from meeting and workshop transcripts, with notes, recaps, decks and chats used to add to or clarify them. Outputs rows in the 61-column Smartsheet Integrated RAID Log format, de-duplicates by content against the existing log, proposes updates to existing rows, resolves names and owners from rosters and earlier materials, asks instead of assuming, attaches the transcripts and lists the sessions reviewed. Use whenever the user shares or points to a transcript, recording, workshop or call notes, minutes or a meeting summary, or asks for RAIDs, a RAID log, action items, risks, issues, assumptions, decisions or KDDs, even if they just say "log this meeting", "RAID this" or "what came out of this call". Also use to bring a legacy RAID log or action register into the Integrated RAID Log.
---

# ePlus RAID log from meetings and workshops

Turn meeting and workshop sessions into RAID log rows that can be pasted into the ePlus Zenith Smartsheet Integrated RAID Log (61 columns, in the sheet's own order), without duplicating what's already there.

The user wants the log concise but complete: no excess RAIDs, nothing important missed, and every field precise. Do not assume anything. When a field would need a guess, ask; if the session simply didn't cover it, leave it blank. Prefer one well-written item that captures a whole topic over several thin ones.

Before starting, read:

- `references/eplus.md`: system names, and how to choose Module and Workstream
- `references/people.md`: resolving names and owners, and default owners
- `references/roster.md`: RAID_Contacts, the program roster and the Business Process & Data Owners
- `assets/config.json`: columns, value sets, the Hackett team list, and which value sets are still provisional
- `references/legacy-import.md`: only when bringing in another RAID log or action register

The helper script is `scripts/raid_tool.py`.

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
python scripts/raid_tool.py text --file <path>
```

Read every source in full before extracting anything. Topics raised early are often settled later, and the ending decides what the item is.

**How notes and workshop objects are used.** The transcript is the record of what was said. Use notes and other objects to clarify a RAID (an owner, a date, the exact option names, correct spellings) or to add one that's specific in the notes but not in the transcript (for example, an action in the recap email). Cite whichever source you used. If the notes and the transcript disagree (say the recap lists something as decided, but the transcript shows it wasn't agreed), don't pick one; ask the user. Notes written after the meeting may record later events, so check their date.

You also need:

- **The session date.** Take it from the transcript, invite or file name. If you can't determine it, ask.
- **The current Integrated RAID Log export** (.xlsx or .csv from Smartsheet). It drives the duplicate check. If it wasn't provided, ask for it once. If the user says to go ahead without it, state plainly that no duplicate check against the log was run.

```bash
python scripts/raid_tool.py read --log <log.xlsx>
```

This returns every existing row, any columns that differ from config, and hygiene flags (including column values that aren't in the skill's value sets yet). Read every existing row yourself so you know what's already logged. If `missing_columns` or `unexpected_columns` is not empty, the sheet has changed since config was written: tell the user now, because the build will refuse to write rows that wouldn't line up on paste.

## Step 1b: Resolve names and owners from earlier materials

Before filling any person field, follow `references/people.md`. Search the materials uploaded before: the project knowledge base, past chats (via `conversation_search`), the RAID log export, a roster or stakeholder list, connected apps, and memory.

Use what you find to complete names the session gave only partly, resolve roles ("the BSA lead") to names, confirm whether each person is Hackett or ePlus, and find documented owners for each process or area.

The rules in brief:

- The session always wins.
- A partial name is completed only when exactly one person in a strong source matches.
- An owner found in earlier materials is proposed as a question, never filled silently.
- Conflicts get asked about.

Write every name exactly as it appears in RAID_Contacts (`references/roster.md`); the sheet's formulas look people up there. Record every person on the Names & Owners list.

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
- A shared action goes to one person in Assigned To, with the others in Notes as "Co-owners: <names>" (the log's existing convention; default co-leads are the one exception, see `references/people.md`, rule 8). If the session doesn't make clear who leads, ask.
- If a Risk or Issue has a follow-up that's just mitigating or carrying it out, put that in its Mitigation Plan. For other types, put a follow-up that's just carrying it out in Notes as "Next steps: …". Log a separate Action only when it's distinct work with its own owner.
- If a new item is related to but distinct from an existing one, add it and write "Related: <Title of the related item>" in Notes.

### Writing the Title and Description

These are the most-read fields, so be exact.

- **Title**: about 10 words. A noun phrase that leads with the subject and names the specific thing, e.g. "Tax vendor selection: Avalara vs. Vertex", not "Tax decision".
- **Description**: 1 to 3 sentences. It must make sense to someone who wasn't there: no "as discussed", no unexplained pronouns or shorthand. Use the system names in `references/eplus.md`.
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
| Workstream | One value from the confirmed 65-value set, chosen by what the item is about (`references/eplus.md`). If two could fit, ask. |
| RAID Type | Risk, Issue, Action, Decision or Assumption (rules above). |
| KDD | Checkbox: a key design decision, open or made. |
| Title / Description | Rules above. |
| Status | See Status rules. |
| Module | Exact value from the 63-value dropdown, chosen with `references/eplus.md`. If nothing fits, leave blank and flag it. |
| Project Phase | The program's current phase (`current_phase` in config, Blueprint at the time of writing) on every new item. Allowed values: Planning, Mobilize, Blueprint, Build, Test, Deploy, Hypercare. |
| Impact | Risks and Issues: High, Medium or Low (rubric below). Leave blank on other types. |
| Severity (Issue Only) | Issues only: Low, Medium, High or Critical (rubric below). |
| Probability (Risk Only) | Risks only: High, Medium or Low (rubric below). |
| Criticality | Every new item, all RAID types: Low, Medium, High or Critical (rubric below). |
| Raised By | The person who raised the topic. Blank if unclear. |
| Assigned To | The person responsible for the next step. If no source names one, use the default owner by workstream as the last resort (`references/people.md`, rule 8). |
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
python scripts/raid_tool.py dupes --log <log.xlsx> --candidates candidates.json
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

Don't ask about fields the session simply didn't cover; leave those blank and list them as flags. A default owner applied under `references/people.md` rule 8 is not a question either: apply it, note it, and list it in the summary. If there are no questions, say so and build.

## Step 6: Build the workbook

Write a spec JSON:

```json
{
  "new_items": [ { "RAID Type": "Action", "Title": "Körber WMS to Oracle on-hand sync options", "...": "column names exactly as in config; checkboxes as true; dates as YYYY-MM-DD" } ],
  "updates":   [ { "Existing Item": "Tax engine (Vertex vs. Avalara) to be evaluated in parallel; migration sequenced to ERP", "Date Identified": "2026-07-14", "Field": "Status", "Current Value": "Open", "Proposed Value": "Closed / Resolved", "Reason": "..." } ],
  "duplicates":[ { "Candidate": "...", "Candidate Description": "...", "Existing Item": "Move from Average cost in GP to actual cost in Oracle", "Existing Description": "...", "Outcome": "...", "Reason": "..." } ],
  "review_notes": [ { "Item": "Körber WMS to Oracle on-hand sync options", "Session": "Costing Workshop 2", "Note Type": "Source", "Detail": "Transcript [00:14:32] Jay: \"...\"" },
                    { "Item": "Körber WMS to Oracle on-hand sync options", "Session": "Costing Workshop 2", "Note Type": "Flag", "Detail": "Owner not stated" } ],
  "people": [ { "Name as Heard": "Kristen", "Resolved Name": "Kristin Drozdowski", "Org": "ePlus", "Role": "IT Business Solution Architect – R2R", "Source": "roster.md (ERP Program Org Chart, Oct 2026)", "Basis": "Completed from past material" } ],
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
python scripts/raid_tool.py build --spec spec.json --log <log.xlsx> --out /mnt/user-data/outputs/RAID_Update_<YYYY-MM-DD>.xlsx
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

When the user asks to bring items from another log (a legacy RAID log, an action register, a tracker) into the Integrated RAID Log, follow `references/legacy-import.md`. Every source row is a candidate and every one must be accounted for.
