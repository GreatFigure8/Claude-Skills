# SQL guide: recruiting tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- `IRC_SUBMISSIONS` is the job application. Leave out rows with `CONFIRMED_FLAG = 'N'`: the applicant never finished.
- `ACTIVE_FLAG`, `DISQUALIFIED_FLAG`, `MERGED_FLAG` and `DISCARDED_FLAG` all remove an application from normal counts.
- Pick the language yourself on `_TL` tables. The `_VL` views do it for you.
- `IRC_SUBMISSIONS` holds only the current phase and state. `IRC_CS_PROGRESS_HISTORY` is for contingent workers, not for
  general movement history: look for the tracking tables in the pod before you promise time-in-phase.
- Requisition team members share `IRC_TEAM_MEMBERS` with other objects. Filter on `OBJECT_TYPE`.
- Most dates here hold a time in UTC (our experience of Fusion tables). Convert before you count by day.

## Open requisitions

```sql
SELECT r.requisition_number, r.title, ph.name AS phase, st.name AS state,
       r.number_to_hire, r.unlimited_hire_flag, r.hired_count, r.open_date, r.filled_date
FROM   irc_requisitions_vl r
LEFT JOIN irc_phases_vl ph
       ON ph.phase_id = r.current_phase_id
LEFT JOIN irc_states_vl st
       ON st.state_id = r.current_state_id
WHERE  r.object_status = :p_active_status
```

Read the `OBJECT_STATUS` values in your pod with a `GROUP BY` first, and pass the active one.

## Applications per requisition and phase

```sql
SELECT r.requisition_number, ph.name AS phase, st.name AS state, COUNT(*) AS applications
FROM   irc_submissions s
JOIN   irc_requisitions_b r
       ON r.requisition_id = s.requisition_id
LEFT JOIN irc_phases_vl ph
       ON ph.phase_id = s.current_phase_id
LEFT JOIN irc_states_vl st
       ON st.state_id = s.current_state_id
WHERE  s.confirmed_flag = 'Y'
AND    s.active_flag = 'Y'
GROUP  BY r.requisition_number, ph.name, st.name
```

## Candidates with more than one record

```sql
SELECT LOWER(e.email_address) AS email, COUNT(DISTINCT e.person_id) AS candidates
FROM   irc_cand_email_address_v e
GROUP  BY LOWER(e.email_address)
HAVING COUNT(DISTINCT e.person_id) > 1
```

## Where applications came from

```sql
SELECT d.source_medium, COUNT(DISTINCT t.submission_id) AS applications
FROM   irc_source_tracking t
JOIN   irc_dimension_def_b d
       ON d.dimension_id = t.dimension_id
WHERE  t.submission_id IS NOT NULL
GROUP  BY d.source_medium
```

One application can have several rows by level (`SOURCE_LEVEL`). Choose one level before you add up percentages.

## After a load

| Check | How |
|---|---|
| Requisitions | counts by phase and state against the source |
| Postings | every open and posted requisition has a row in `IRC_PUBLISHED_JOBS` with the right dates |
| Candidates | `CONFIRMED_FLAG = 'Y'` in `IRC_CANDIDATES`, or recruiters can't find them |
| Duplicates | the email query above, and `POTENTIAL_DUPLICATE_FLAG` |
| Applications | one per candidate and requisition, in the phase you expect |
| Source | not all from one internal source: that means the columns were left out |
