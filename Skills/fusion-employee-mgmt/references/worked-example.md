## Worked example — multi-source worker conversion (mid-market US employer)

A client provides four extracts they describe as "the employee data": a worker master
(one row per active employee), a contacts file (email/phone/address), an SSN file, and
an assignment export with a manager column. Profiling yields:

- **Detection & join.** Four data extracts that form **one logical population** but only
  join on a legacy `EMPLID`. First move: confirm `EMPLID` is unique at the person grain
  in the master, then left-join the other three to it and report **join coverage** —
  e.g. the SSN file covers only 92% of active workers (an 8% payroll blocker), the
  contacts file is missing home addresses for hourly staff. The master is a snapshot
  (one row per person), not date-effective history — so the assignment load is
  as-of-go-live, and history is a separate scope question.
- **Population.** Headcount stated at the **person** grain (not the assignment row
  count, which is higher because ~40 people carry a second concurrent assignment).
  Composition: active vs. LOA vs. (excluded) terminated; employee vs. a block of
  contingent workers mixed into the same file under a different status code; single
  US legal employer, single legislation — so one LDG, but the contingent population is
  a worker-type-mapping and load-path decision.
- **Required-element scorecard (Step 2.5) — the headline.** Person: last/first name
  100%, DOB 99%, but **gender and ethnicity ~70%** (US EEO/AAP gap → secured demographic
  cleanup). National ID: **SSN present for 92%**, with ~30 placeholder `999-99-9999`
  values and 6 duplicate SSNs across distinct EMPLIDs → **duplicate-person risk + 8%
  missing → payroll-blocking red.** Contact: **work email 100% and unique** (good — it
  can anchor identity), home address missing for part of the hourly population (payroll/
  tax amber). Work relationship: hire date 100%, but **original hire date is entirely
  absent** from every extract → seniority/benefits-accrual gap and a hard data request
  (likely sourced from a legacy payroll or a service-date spreadsheet). Assignment:
  status/BU/dept/location/job populated; **grade missing on ~15%**; **FTE/working hours
  blank for salaried-exempt staff** (defaulting decision); manager key present but see
  below.
- **Foundation-FK & hierarchy integrity.** The assignment extract references
  departments, jobs, and locations that **must exist in Fusion before load** — several
  legacy department codes have no obvious Fusion equivalent yet (a sequencing blocker
  owned by the enterprise-structures workstream). The manager hierarchy has ~12 orphan
  manager keys (managers not in the active population — likely terminated or in another
  file) and one self-reference; the top-of-house resolves to a single CEO with no
  manager (expected). Orphans break security/approvals on day one and must be resolved.
- **Date integrity.** A handful of assignment start dates precede the work-relationship
  hire date (a classic broken effective-date chain that will fail HDL), and a few
  rehires show an original hire date that *would* be earlier than the current hire date
  — except original hire date is missing entirely, so rehire seniority can't be
  reconstructed from this data at all.
- **Structural-validation failures (Step 2.6) — the silent rejects.** Beyond the field
  gaps, the records don't hold together: ~18 persons appear in the assignment export but
  not in the worker master (orphan assignments → hard reject); several persons' first
  assignment row is a status-change action rather than a `HIRE`/`ADD_CWK`, and a few
  carry two HIRE rows; the contingent block has `WorkerType = C` but inherited
  `AssignmentType = E` / `SystemPersonType = EMP` (invalid triad); date columns arrive
  as Excel serials and `MM/DD/YYYY`, not `YYYY/MM/DD`; and the two genuine global
  transfers in the population are modeled as a single record each (the mandatory
  two-record INACTIVE-then-ACTIVE pair, same EffectiveStartDate, is absent) — each of
  these is a hard load failure independent of how complete the fields are.
- **Operating-model fingerprint** — a single-US-legal-employer workforce with a
  contingent population co-mingled in the employee file, multiple concurrent
  assignments for a small group, work email as a clean identity anchor, and the worker
  record fragmented across an HRIS (master/assignment), a benefits/identity store
  (email), and a payroll system (SSN, and almost certainly the missing original hire
  date) → fingerprints a **mid-market employer with no single source of truth for the
  worker record**, where the conversion's biggest job is *assembling* one clean worker
  from four partial sources.
- **Load order (the deliverable).** Foundation objects (legal employer, BUs, depts,
  locations, jobs, grades, LDG) → Person/PersonName (+DOB, demographics) → national IDs
  / emails / phones / addresses → Work Relationship (hire + sourced original hire date)
  → Assignment (with resolved grade/FTE defaults) → manager hierarchy (after all
  persons exist).
- **Gaps / next-data requests** — the **original-hire-date / service-date file** (hard
  blocker for seniority/benefits); the **missing 8% of SSNs** and resolution of the 6
  duplicate SSNs (payroll/dedupe blocker); the **terminated-worker file** plus the
  history-vs-snapshot decision; the **foundation-object inventory** to validate
  assignment FKs; confirmation of **contingent-worker scope and load path**; and the
  **FTE/working-hours rule** for salaried-exempt staff.

This is the depth bar for any artifact you profile — for a *data* artifact,
match it on the person-key join, the required-element scorecard (Step 2.5), the HDL
structural-validation scorecard (Step 2.6), the foundation-FK and hierarchy integrity,
and the sequenced load strategy; for a *transcript*, match it on the five veins of
Step 1.5.
