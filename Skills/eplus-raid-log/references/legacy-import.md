# Bringing in another RAID log or action register

When the user asks to bring items from another log (a legacy RAID log, an action register, a tracker) into the Integrated RAID Log, every source row is a candidate and every one must be accounted for. The rest of SKILL.md (types, columns, ratings, people, no RAID numbers, the build) still applies.

## Steps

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

## Converting rows from the legacy 49-column RAID Log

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

## Legacy module names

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
