# Profiling worker source data for conversion

Use this to judge a client's worker extracts, census, or core-HR workshop transcript. Steps 2.5 to 2.7 are
in `validation-rules.md`: run them for any data file. `worked-example.md` shows the expected depth.

A worker/employee master extract is the canonical *data* artifact, and a core-HR
design-workshop transcript is the canonical *narrative* artifact. The Worker domain is
the **spine** of Fusion HCM: every other object (Compensation, Payroll, Absence,
Benefits, Talent, Time) hangs off the worker's person and assignment records, so a
worker conversion done wrong poisons every downstream module. This guide covers the
full worker footprint — the **Person** (name, demographics, national identifiers,
contact info, addresses), the **Work Relationship** (legal employer, worker type,
hire/termination dates, rehire), and the **Assignment** (business unit, legal
employer, job, position, grade, department, location, manager, FTE, working hours,
assignment status) — plus the strict load sequencing and effective-dating that make or
break the migration.

Files and documents will arrive in formats this guide has never seen. Do not
pattern-match to a fixed layout — **detect first, then profile.** And because worker
data is the load most likely to fail on a missing required attribute, this guide is
**checklist-driven**: it always validates the population against the Fusion required-
element set (Step 2.5) and reports completeness, not just shape.

A defining feature of worker discovery is that **the client almost never hands you one
clean file.** The person data, the contact data, the national IDs, the assignment
data, and the manager hierarchy typically arrive as separate extracts from separate
systems (HRIS, payroll, a benefits vendor, an AD/identity store) that must be
**joined on a legacy person key** before any of it means anything. Reconstructing that
join — and finding where it breaks — is half the job.

---

## Operating modes

Default to **conversational mode**. Profile incrementally, surface findings as you go,
ask before assuming, and reason *with* the user. The first response after ingesting a
file or transcript is a short orientation — what the artifact is, the headcount and
shape of it, and the two or three most consequential findings (the required-element
gaps, the biggest conversion blocker, the sharpest open design fork) — not a wall of
analysis.

Switch to **report mode** only when the user asks for a report, deliverable,
assessment, blueprint, fit-gap, conversion-readiness, or design document. Report mode
produces structured-plus-prose output (see *Report Mode* below) and, when a file
deliverable is requested, uses the host's own document or
spreadsheet tools. A worker **data-quality / required-element workbook** is a natural
spreadsheet deliverable.

---

## Step 1 — Detect the artifact (never skip this)

Before profiling, establish what you are holding. Parse the file with code (the host
agent has parsing capability — PDF, DOCX, XLSX, CSV, delimited, fixed-width,
transcript text). Do not eyeball a large file or a long transcript; extract it to a
dataframe or to plain text and inspect programmatically. Worker extracts run from
hundreds to hundreds of thousands of rows and frequently explode by date-effective
history — always count rows, count distinct **person keys**, and check date-effectivity
before reasoning about headcount.

Determine, and state back to the user concisely:

1. **Format and medium** — data extract vs. narrative document. PDF / XLSX / CSV /
   fixed-width / delimited for data; DOCX / PDF / TXT meeting-recording transcript or
   blueprint draft for narrative. Note whether it is **one file or many that belong
   together** — worker conversion is almost always a *set* of joined extracts.
2. **Source system(s), if inferable** — for data, the person-ID convention, column
   naming, status code vocabulary, and date formats are fingerprints (Workday, SAP
   SuccessFactors, PeopleSoft, ADP, UKG, Ceridian, a homegrown HRIS each leave a
   recognizable signature). For transcripts, participants *name their current systems
   out loud* — capture every system named (HRIS of record, payroll engine, benefits
   vendor, identity/AD store, time system) and its role. Mark inferences as inferences.
3. **Artifact type** — match against the catalog below. If nothing matches, say so and
   profile generically from first principles (for data: columns, grain, the person
   key, date-effectivity, status vocabulary, null patterns; for narrative: process
   areas covered, decisions reached, decisions deferred).

### HCM Worker artifact catalog

| Artifact | Tells | Primary Fusion relevance |
|---|---|---|
| **Worker / employee master (census)** | One row per worker (or per worker × effective date): name, IDs, hire date, status, org, job | The whole spine; person key, headcount, status vocabulary, the join hub for all other extracts |
| **Person / demographics extract** | DOB, gender, marital status, ethnicity, disability, citizenship, nationality | `Person` + Person EITs/sub-entities; legislative-required demographics; sensitive-data handling |
| **National identifier extract (SSN/SIN/NINO)** | Person key + national ID type + number + country | `PersonNationalIdentifier`; uniqueness, validity, legislation-specific format, sensitive data |
| **Contact / email / phone / address extract** | Work/home email, phone, mailing/home address | `PersonEmail`, `PersonPhone`, `PersonAddress`; primary-flag rules, work email = login/notification seam |
| **Work relationship / employment extract** | Legal employer, worker type, hire date, original hire date, termination/rehire dates | `WorkRelationship`; legal-employer model, worker-type mapping, period-of-service, rehire handling |
| **Assignment extract** | BU, legal employer, job, position, grade, dept, location, manager, FTE, hours, assignment status | `WorkTerms`/`Assignment`; the densest required-element set; org/job/position/grade FK validation |
| **Manager / supervisor hierarchy extract** | Worker key + manager key (+ manager type) | Line-manager hierarchy on assignment; cycle/orphan detection; security & approvals seam |
| **Seniority / service-date file** | Adjusted service date, seniority date, original hire date | Service-date attributes driving benefits/absence accrual and seniority calcs |
| **Pending-worker / new-hire file** | Pre-hire candidates not yet employed | Pending Worker vs. Employee load path; onboarding seam |
| **Design-workshop transcript / fit-gap / blueprint** | Future-state core-HR narrative; current systems named; "in scope / roadmap / decision / parking lot" language | The richest single source of operating model, scope decisions, design forks, and integration seams — mine exhaustively |

When multiple files arrive, decide whether they are **one logical population** before
profiling each in isolation, and **establish the join key first** — the operating
model lives in the relationship between artifacts: the contact extract is meaningless
until joined to the person master; the assignment extract's manager column is only
valid if every manager key resolves to a person in the master; the national-ID file
sizes a legislative-data-quality gate the master alone can't show.

### Normalize keys, date-effectivity, and status vocabulary before comparing anything

Worker data is **date-effective** in Fusion and **strictly sequenced** on load.
Before any cross-row reasoning:

- **The person key.** Find the legacy/source person identifier that joins every
  extract. Confirm it is unique at the person grain (not the assignment grain), and
  check for the two classic failures: the same person under two keys (duplicate
  person) and two people under one key (key collision). This key becomes the
  `SourceSystemId` for HDL and the backbone of the conversion crosswalk.
- **Date-effectivity.** Record the effective-start/-end distribution per object. A
  worker master exploded into many rows per person is date-effective *history*; a flat
  one-row-per-person file is a *snapshot*. Decide whether history is in scope (it
  usually is **not** for the assignment object — most conversions load a single
  as-of-go-live record, not full history) and watch for the export tells (a universal
  shared start date, a universal high-end date like `4712-12-31`) that mean
  effectivity was flattened. A broken effective-date chain — gaps, overlaps, an
  assignment start before its work-relationship start, a record before the person's
  hire date — is the most common HDL failure; check for it explicitly.
- **Status vocabulary.** Map the legacy status codes (Active / LOA / Terminated /
  Suspended / Retired / Pending) to Fusion assignment status and work-relationship
  state. This mapping decides who is even in scope — terminated workers are usually a
  separate (often deferred or history-only) load path from active workers.
- **Grain reconciliation.** Person, work relationship, and assignment are three grains;
  never read them on the same basis. A headcount from the assignment extract (which can
  have multiple assignments per person) is not the headcount from the person master.
  Deduplicate by the real key per object, not by row or filename.

For **transcripts**: establish the **session date, the engagement phase, and what is
explicitly out of scope for *this* document.** Honor the scope boundary a workshop
sets: capture decisions as *scope-level* unless the transcript explicitly locks a
setting.

---

## Step 1.5 — Mining a design-workshop transcript (the narrative high-value move)

When the artifact is a core-HR workshop, a single session typically contains, said
aloud, what would otherwise take several extracts and a questionnaire to assemble.
Mine for these five veins:

1. **Current-state systems named.** Every HRIS, payroll engine, benefits vendor,
   identity/AD store, and time system named is a conversion or integration item.
   Capture name, role, system-of-record status, and whether it survives, is replaced,
   or is integrated. (Who owns the worker record post-go-live is the single most
   important systems decision.)
2. **Scope decisions — in / out / roadmap.** Terminated-worker history in/out; pending
   workers via recruiting vs. converted; contingent workers in scope; global vs. phased
   country rollout. Each is a scope-register entry with a disposition.
3. **Current-state pain points and workarounds.** Duplicate person records across
   systems, SSNs maintained in a side spreadsheet, manager hierarchy reconstructed
   manually, no single source of truth for email — strong evidence of what the future
   state and the conversion must fix.
4. **Design forks the session opens but does not close.** Single vs. multiple legal
   employers; position management vs. job-only; person-number generation
   (manual/automatic/from-legacy); how to model contingent workers; whether to convert
   history or go as-of-go-live. Capture as decision-log entries with options and a
   lean, never as settled config.
5. **Integration seams with cross-pillar consequences.** Worker record feeding Payroll,
   Benefits, Time, and downstream provisioning; work email driving SSO/identity;
   manager hierarchy driving security and approvals; an inbound feed if another system
   stays the HR system of record.

Separate **what a participant asserted** from **what the consultant proposed** from
**what was left open.**

---

## Step 2 — Profile the as-is (quantify before you opine)

Use code to measure data, and structured extraction to organize narrative. Distinguish
what the artifact **shows** from what you are **inferring**.

For a **data** artifact, profile:

- **Grain & key** — what is one row? a person? a person × effective date? an
  assignment? Find the person key and the true grain before trusting any count, then
  state headcount at the **person** grain explicitly.
- **Headcount & composition** — distinct persons; active vs. terminated vs. LOA vs.
  pending; employee vs. contingent/contractor; legal-employer distribution; country/
  legislation distribution; business-unit and department spread; full-time vs.
  part-time (FTE distribution). This is the population the implementation must size to.
- **Org/job/position/grade references** — do the assignment's BU, legal employer,
  department, location, job, position, and grade values resolve to real foundation
  objects? These are FK dependencies — every one must exist in Fusion *before* the
  worker loads, so unresolved references are a sequencing blocker, not a data-cleanup
  nicety.
- **Manager hierarchy** — does every manager key resolve to a person in scope? Detect
  orphans (manager not in the population), self-references, cycles, and the top-of-
  house (workers with no manager — expected to be few). A broken hierarchy breaks
  security and approvals on day one.
- **Date integrity** — hire date present and ≤ all downstream dates; original hire date
  vs. (latest) hire date consistency for rehires; assignment start ≥ work-relationship
  start ≥ person hire; no records before hire; termination ≥ hire; no future-dated
  conversions unless intended. Quantify violations.
- **Integrity & quality** — duplicate persons (same SSN, same name+DOB, fuzzy match);
  national-ID uniqueness and format by country; email format validity and work-email
  uniqueness (work email often must be unique and is the login); placeholder/junk
  values (`x@x.com`, `999-99-9999`, `01/01/1900` DOB); null patterns on every required
  element.

For a **narrative** artifact, profile coverage (which core-HR areas were walked),
decisions reached vs. deferred, and the named-system constellation with dispositions.

### Reverse-engineering the worker operating model (the highest-value data move)

The worker analogue of "deriving the COA" is reconstructing **how the client models
employment** from whatever residue exists. Resolve these questions explicitly:

- **How many legal employers, and how are workers attached?** Distinct legal-employer
  values, and whether a worker ever appears under more than one (global transfers,
  multiple work relationships) — this sets the work-relationship model and the
  legal-entity foundation.
- **Worker types in play.** Employee, contingent worker, pending worker, non-worker —
  the legacy status/type vocabulary mapped to Fusion worker types. This determines the
  load path (Pending Worker vs. Employee) and which population is even converted.
- **Single vs. multiple assignments.** Does any person carry more than one concurrent
  assignment? Multiple assignments change the headcount math, the primary-assignment
  rule, and the comp/payroll seam.
- **Person-number & identity strategy.** Is there a clean person number to carry
  forward, or must Fusion generate one? Is work email the identity/login anchor, and is
  it unique and complete? This is the seam to SSO and downstream provisioning.
- **History vs. as-of-go-live.** Does the operating model need date-effective history
  converted (rare for assignment, sometimes for work-relationship/service dates), or a
  single go-live snapshot? This is the largest scoping lever on the whole conversion.

State the operating model as inferences the user can correct.

## Step 3 — Translate to Fusion (three output streams)

Every profile resolves into three streams. Be specific to setup objects and named
tasks — "load workers" is not an output.

**1. Configuration items** — Fusion setup the worker population implies, each with the
*why* from the artifact:
- **Enterprise & legal structures** — legal employers, legal entities, and the
  legislative data groups the worker population requires (multi-country → multi-LDG).
- **Person setup** — person-number generation (manual / automatic / from legacy),
  person-type usages, name styles/formats per legislation, national-identifier
  validation rules, sensitive-data security (ethnicity/disability/national ID).
- **Employment model** — single vs. multiple legal employers, **employment model
  selection (single vs. two-tier / multiple assignments)**, worker-type usage, rehire
  rules.
- **Workforce structures referenced** — business units, departments/organizations,
  locations, jobs, positions, grades, and the **valid-grade/job-on-position**
  validation — all of which must exist before the worker load (cross-pillar dependency
  on the Grades / Jobs-Positions / Enterprise-structures setup).
- **Assignment defaults & statuses** — assignment status mapping, assignment category,
  FTE/working-hours defaults, line-manager hierarchy population.
- **Identity & security** — work-email-as-login strategy, role provisioning driven by
  assignment, manager-hierarchy-driven security.

**2. Conversion items** — what must be migrated and the strategy/risk for each, loaded
via **HDL** in strict object sequence and respecting effective-dating. Spell out the
**load order** as a deliverable, because order *is* the strategy:
1. Foundation objects first (legal employers, LDGs, BUs, departments, locations, jobs,
   positions, grades) — *prerequisite, usually a separate workstream.*
2. **PersonName / Person** (with DOB, demographics) keyed by SourceSystemId.
3. **Person sub-entities** — national identifiers, emails, phones, addresses.
4. **Work Relationship** (legal employer, worker type, hire / original-hire dates).
5. **WorkTerms**, then **Assignment** (status, BU, job/position, dept, location, grade).
   WorkTerms is always required, even in a 2-tier employment model.
6. **Manager hierarchy** (after all persons exist, to resolve manager keys).
- Call out **conversion blockers**: missing required elements from Step 2.5 (especially
  original hire date, national ID, work email, manager keys); **structural-validation
  failures from Step 2.6** (first row not a HIRE, person in Assignment/PersonName but
  not Worker, mismatched effective dates across entities, invalid WorkerType/Assignment
  Type/SystemPersonType triad, malformed global-transfer pairs, rehire with no preceding
  termination, broken same-day EffectiveSequence/EffectiveLatestChange); **unresolved
  foundation FKs** (a department/job/position/grade/position-combination on an
  assignment that doesn't exist or is INACTIVE in Fusion — a hard sequencing block);
  duplicate persons (same SSN / name+DOB) requiring dedupe *before* load; broken
  effective-date chains (assignment before work-relationship before hire, or before the
  referenced workforce structure exists); orphan/cyclic manager hierarchy; terminated-
  worker scope and history-vs-snapshot decision; date-format inconsistencies (non-
  `YYYY/MM/DD`); placeholder/junk values; sensitive-data handling for the national-ID
  and demographics loads; person-number collisions.

**3. Current-state summary** — the narrative an implementation lead needs: the
workforce population (headcount by status, worker type, legal employer, country), how
the client models employment today, the named-system constellation and who owns the
worker record, the headline data-quality pathologies the conversion must fix (the
required-element gaps, duplicate persons, broken hierarchy, missing original hire
date), and the cross-pillar seams (Payroll, Benefits, Time, Identity). Quantified where
data exists; inferences flagged.

---

## Step 4 — Surface decisions, name the gaps

Close every profile with the forks in the road and the missing inputs:

- **Design decisions the client must make** — convert date-effective history vs. load
  as-of-go-live; include terminated workers (and how far back) vs. active-only;
  single vs. multiple legal employers; position management vs. job-only; employment
  model (single vs. two-tier / multiple assignments); person-number strategy
  (legacy/manual/automatic); how to model contingent workers; pending-worker load path
  vs. recruiting-sourced; work email as the identity anchor. Frame each with options
  and a lean.
- **Leading-practice gaps** — where the as-is diverges from how high-performing HCM
  shops run (no single source of truth for the worker record, SSNs in spreadsheets,
  manually maintained hierarchy, duplicate persons), framed as a decision, not a
  criticism.
- **Cross-pillar dependencies** — call out hard dependencies loudly: foundation
  structures (legal employers, BUs, depts, locations, jobs, positions, grades, LDGs)
  **must exist before the worker load** — this is the most common cause of a worker
  conversion stalling; the worker record feeds **Payroll** (national ID, address, FTE,
  pay assignment), **Benefits/Absence** (service dates, DOB, demographics), **Time**
  (assignment, manager), and **Identity/SSO** (work email). These gate the worker
  design and the conversion sequence.
- **What's missing** — what you'd request next to complete the picture, and *why*: the
  national-ID file if SSNs are absent (payroll blocker); the original-hire-date /
  service-date file if only current hire date is present (benefits/absence/seniority);
  the manager-hierarchy extract if the master lacks a manager key; the address/contact
  extract if missing (payroll/tax blocker); confirmation of legal employers,
  legislations, and currencies; the terminated-population file and the
  history-vs-snapshot decision; the foundation-object inventory to validate assignment
  FKs.

---

## Report Mode

When a report/deliverable is requested, produce **executive prose anchored by
structured reference elements**, organized to the engagement phase (Discovery &
Assessment, Conversion-Readiness, or Future-State Blueprint). Lead with a current-state
narrative that reads like a consultant wrote it, then anchor it with:

- **Artifact inventory** — files/transcripts received, type, source/session date, grain, person key, row vs. person counts.
- **Population summary** — headcount by status, worker type, legal employer, country, BU; FTE distribution.
- **Required-element scorecard** — the Step 2.5 checklist as a table: element → present? → % populated → gaps → verdict (green/amber/red), with a per-object conversion-readiness verdict.
- **Structural-validation scorecard** — the Step 2.6 rules as a table: rule → entity → pass/fail count → offending person keys → severity (hard reject vs. cleanup).
- **Current-state system map** — named systems, role, system-of-record, disposition.
- **Future-state design summary** — by area (person, employment model, assignment, identity, hierarchy).
- **Scope register** — capability/population → in-scope / roadmap / out → rationale.
- **Configuration register** — setup item → rationale → Fusion object/task.
- **Conversion register** — object → HDL load order → strategy → risk/blocker → disposition.
- **Decision log** — open design decisions with options and a recommendation.
- **Cross-pillar dependency list** (foundation structures, Payroll, Benefits/Absence, Time, Identity).
- **Data-quality / next-data-request list.**

For a file, use the host's own document or spreadsheet tools. For an HTML report, write one clean, self-contained page:
the verdict first, then the scorecard, observations, and risks grouped by severity. If a report-format or brand skill is
installed, follow it.

---

## Principles

- Detect before you profile; never assume the layout — and never assume a transcript is
  just background. A core-HR workshop is frequently the single richest artifact.
- Always run the required-element checklist (Step 2.5) **and** the HDL structural-
  validation rules (Step 2.6). The worker load fails on missing required attributes and
  on broken cross-entity/effective-date/action-sequence integrity more than anything
  else; completeness *and* structural soundness — not shape — are the headline. A person
  can be 100% complete on fields and still be a hard reject (first row not a HIRE, person
  missing from Worker, malformed global transfer, rehire with no preceding termination).
- Establish the person key and join the extracts before you reason — worker data arrives
  as a set, and the operating model lives in the join.
- Quantify data with code before you opine; state headcount at the person grain. Mark
  inferences as inferences, and separate *asserted* vs. *proposed* vs. *left open*.
- Load order is a deliverable, not a detail: PersonName/Person → sub-entities → Work
  Relationship → Assignment → hierarchy, with foundation objects pre-loaded. Effective-
  dating must chain (assignment ≥ work relationship ≥ hire).
- Foundation FKs (legal employer, BU, dept, location, job, position, grade, LDG) must
  exist before the worker load — the most common cause of a stalled conversion. Name
  this dependency loudly.
- National IDs and demographics are sensitive data — flag secured handling, never echo
  raw SSNs back, and treat duplicate-person detection (same SSN / name+DOB) as the top
  data-quality risk.
- Lead with the functional *why*, then the setup *how*. Respect Fusion's opinionated
  person/work-relationship/assignment model; name the change-management cost of legacy
  workarounds rather than promising to replicate them.
- Name cross-pillar dependencies (Payroll, Benefits/Absence, Time, Identity) loudly —
  the worker is the spine and every gap propagates downstream.
- Stay version-aware — Oracle ships quarterly; flag version-sensitive guidance (HDL/HSDL
  behavior, employment-model options, autocomplete/responsive features evolve).
- Conversational by default; structured-plus-prose only when a report is asked for.
