# Worker load validation rules

Run after profiling (`conversion-profiling.md`). Rules marked **Oracle** come from the HCM Data Loading
Business Objects guide; the rest are field-tested from conversions.

## Step 2.5 — Required-element validation (the worker-specific checklist — always run it)

Worker conversion fails on missing required attributes more than on anything else. For
**every** worker data artifact, validate the population against the Fusion required-
element set and **report completeness (% populated, count of gaps) per element**, not
just presence/absence. Treat this as a non-negotiable step, and state which required
elements are *absent from the extract entirely* (a missing-data request) versus
*present but incomplete* (a data-cleanup item).

**Person (PersonName / Person and sub-entities)**
- Last name *(required)*; first name (legislation-dependent expectations)
- Date of birth — required in practice for most legislations; drives benefits/absence
- Gender / sex — legislative-required in many countries
- Marital status — legislation/benefits-dependent
- Ethnicity, disability, veteran status — legislative/regulatory (e.g. US EEO/AAP);
  sensitive data, often a separate secured load
- Citizenship / nationality — required for some legislations and for visa/right-to-work

**National identifier**
- National ID type + number + country *(SSN/SIN/NINO etc.)* — required for payroll and
  many legislations; must be unique and format-valid; sensitive data

**Contact**
- Work email — effectively required (login, notifications, SSO); must be unique
- Personal email / phone — process-dependent
- Address (home/mailing) — required for payroll, tax, benefits in most legislations;
  validate country-specific structure

**Work relationship (period of service)**
- Legal employer *(required)*
- Worker type *(required)* — employee / contingent / pending
- **Hire date / start date** *(required)*
- **Original hire date** — required for seniority, benefits/absence accrual, and rehire
  handling; commonly missing from a single-system extract and must be sourced
- Termination date (for terminated population), rehire indicators

**Assignment (the densest required set)**
- Assignment status *(required)* — active/inactive/suspended mapping
- Business unit *(required)*; legal employer *(required)*
- Job *(required for job-based)* / position *(required for position management)*
- Department / organization *(required)*
- Location *(required)*
- Grade (required where grades are used / position-driven)
- Line manager (required for hierarchy/security/approvals in practice)
- FTE / working hours / assignment category (full-time/part-time) — required for
  payroll, absence, and FTE-driven processes

**Service & seniority dates** (where applicable)
- Adjusted service date, seniority date, benefits service date — required for accrual
  and seniority calculations; frequently held outside the HRIS

For each element, report: present in extract? (Y/N), % populated, distinct/blank
counts, and any invalid/placeholder values. Roll the result into a **conversion-
readiness verdict** per object (Person / National ID / Contact / Work Relationship /
Assignment): green (loadable), amber (loadable with cleanup), red (blocked — missing
required data or unresolved FK).

---

## Step 2.6 — HDL structural validation rules (run alongside the checklist — these are what actually fail the load)

Completeness (Step 2.5) tells you whether the *fields* are populated. This step tells
you whether the *records hold together* — the cross-entity, effective-dating, and
action-sequencing rules the HDL loader enforces and that cause the overwhelming
majority of real-world worker-load failures. These are field-tested rules from
production HCM conversions; run them as automated checks against the extracts and
report a pass/fail count + offending person keys for each. Group them by entity, in
load order.

**A defining truth of the worker load:** the three core entities — **Worker**,
**PersonName**, and **Assignment** — must be *mutually consistent*. A person must exist
in Worker before they can appear in PersonName or Assignment, and the effective dates
must chain across all three. Most failures are not bad fields; they are a person who
exists in one entity but not another, or whose dates don't line up across entities.

### Worker entity rules
1. **DOB must not be later than the worker start date.** Date of birth after the hire/
   start date is a guaranteed reject — flag every person where `DOB > StartDate`.
2. **All dates in `YYYY/MM/DD` format.** Mixed or locale-specific date formats (e.g.
   `MM/DD/YYYY`, `DD-MON-YY`, Excel serial dates) silently corrupt the load. Validate
   the format on every date column, not just presence.

### PersonName entity rules
3. **Every person in PersonName must exist in Worker.** A PersonName row with no
   matching Worker row will fail — reconcile the person-key set across the two entities
   and report orphans.
4. **For a new hire, the first PersonName `EffectiveStartDate` must equal the Worker
   `EffectiveStartDate`** (**Oracle**), as must PersonLegislativeData's. Later rows for a
   name change may start later.
5. **PersonName `EffectiveStartDate` must never be earlier than the Worker
   `EffectiveStartDate`** for the same person (the stricter directional case of the
   above — a name effective before the person exists is invalid).
6. **`NameType` is normally `GLOBAL`**, and never blank. **Oracle:** the local name is derived
   from it. A legislation code (`FR`) is also valid and derives the global name instead; use it
   only when a name must be held in two character sets.
7. **`LastName` must not be blank.** The single most common PersonName failure.
8. **`LegislationCode` must not be blank** — it anchors name style and validation.
9. **All mandatory template fields populated**, and **all lookup-coded values must be
   configured and present in the target system/UI** (a value not yet defined as a
   lookup/reference value will reject even if the field is "populated").

### Assignment entity rules — the densest and most failure-prone

*Cross-entity & first-record integrity*
10. **Every person in Assignment must exist in Worker** (and the `PersonNumber` in
    Assignment must be present in Worker). Assignment rows for a person not in Worker
    will fail.
11. **The first row for every person must be the HIRE row** — `ActionCode` = `HIRE`
    (employees) or `ADD_CWK` (contingent workers) — and that first row's
    `EffectiveStartDate` must **equal** the person's Worker `EffectiveStartDate`. Flag
    any person whose first assignment record is not a hire, or whose first-record date
    doesn't match Worker.
12. **No multiple HIRE records** for one employee (a second HIRE instead of a REHIRE/
    transfer action is a classic error).
13. **No blank rows or columns interspersed** in the data; **all date columns in
    `YYYY/MM/DD`**.

*Action / status / worker-type consistency*
14. **`ActionCode` and `ActionReasonCode` must be tagged correctly** per the client's
    action mapping/configuration — validate against the configured action set, not just
    non-blankness.
15. **`AssignmentStatusType` must be `INACTIVE` on a TERMINATION record and on the
    first record of a Global Transfer** (see the global-transfer block below).
16. **WorkerType ↔ AssignmentType ↔ SystemPersonType must form a valid triad:**
    - `E` (Employee) → AssignmentType `E`, SystemPersonType `EMP`
    - `C` (Contingent) → AssignmentType `C`, SystemPersonType `CWK`
    - `N` (Non-worker) → AssignmentType `N`, SystemPersonType `NWK`
    - `P` (Pending) → AssignmentType `P`, SystemPersonType `PWK`
    `WorkerType` and `AssignmentType` must each be one of `E`/`C`/`N`/`P`, and the
    `PersonTypeCode`/`UserPersonType` provided must be configured and mapped to the
    correct `SystemPersonType`.

*Workforce-structure (foundation FK) validation*
17. **`BusinessUnit` must not be blank.**
18. **Every referenced workforce structure must already exist and be loaded in the
    target** — `BusinessUnitShortCode`, `DepartmentName`, `LocationCode`, `GradeCode`,
    `JobCode`, `PositionCode` in Assignment must each be present in the workforce-
    structure source templates *and* loaded in the system (the hard FK/sequencing
    dependency).
19. **The person's assignment `EffectiveStartDate` must not be earlier than the
    `EffectiveStartDate` of the workforce-structure records it references** — you cannot
    tag a worker to a department/location/grade/job/position before that structure
    exists.
20. **Referenced workforce structures must not be INACTIVE.**
21. **Position combination must match:** the `BusinessUnit / Location / Department /
    Grade / Job` combination tagged to a Position on the assignment must equal the
    combination defined for that Position in the Position source template (a Position
    carries its own structure combination; the assignment cannot contradict it).

*Working hours*
22. **`Frequency` must not be blank when `NormalHours` is provided, and vice versa** —
    the pair is all-or-nothing.

*Rehire rules*
23. **A REHIRE must be preceded by a TERMINATION** — there must be a termination record
    before any rehire record; and **no rehire record may appear after a termination
    without** the proper sequence (no dangling rehire, no rehire that isn't preceded by
    a termination).
24. **On rehire, `DateStart` changes to the rehire `EffectiveStartDate`** (it must *not*
    remain the original hire date — flag rehired/globally-transferred persons whose
    `DateStart` is unchanged).
25. **Same-day multiple transactions:** when a person has more than one transaction on
    the same day, `EffectiveSequence` must increment by 1 up to the latest transaction,
    `EffectiveLatestChange` must be `Y` on the most recent same-day transaction and `N`
    on all earlier ones.

*Global Transfer rules — the most intricate, and a frequent silent failure*

**First decide which case this is.**
- **A new transfer for a worker already in Fusion (Oracle's method):** load only the *new* Work
  Relationship and its children, with `GlobalTransferFlag` = `Y` and an action code of type
  `EMPL_GLB_TRANSFER`. Leave out the old one: it is terminated automatically, one day before the
  new start date. Rules 26–34 don't apply. See `hdl-guide.md`.
- **Date-effective history that contains a past transfer:** Oracle says the indicator flags aren't
  supported when supplying full history, so both sides are loaded explicitly. Rules 26–34 are the
  field-tested pattern for this case; prove it with one worker in a test pod first.

In loaded history, a global transfer is modeled as **exactly two assignment records in a continuous,
unbroken sequence**: the worker is terminated/inactivated on the current legal employer
and hired/activated on the new legal employer **on the same effective date**. Validate
the full pattern:
26. **Two GT records, contiguous** — no other transaction between the first and second
    GT record.
27. **Same `EffectiveStartDate` on both GT records** (logically: terminated in the old
    LE and hired in the new LE on the same date). It must **not** differ between the two.
28. **First GT record = INACTIVE**, end date `4712/12/31`, on the *current/first* legal
    employer; `AssignmentStatusTypeCode` = `INACTIVE`.
29. **Second GT record = ACTIVE**, on a *new* legal employer; `AssignmentStatusTypeCode`
    = `ACTIVE`. End date `4712/12/31` if no later transactions, else next record's
    `EffectiveStartDate − 1`.
30. **Identity fields that stay the same on the first GT record:** `LegalEmployerName`,
    `Assignment Number`, `SourceSystemId`, `WorkTermsNumber`,
    `WorkTermsAssignmentId (SourceSystemId)`, `PeriodOfServiceId (SourceSystemId)`
    carry over unchanged from before.
31. **Identity fields that must change from the second GT record:** `Assignment Number`,
    `SourceSystemId`, `WorkTermsNumber`, `WorkTermsAssignmentId (SourceSystemId)`,
    `PeriodOfServiceId (SourceSystemId)` all change; **Assignment Sequence increments by
    1** and holds until the next rehire or next GT. `DateStart` on the second GT record
    becomes that record's `EffectiveStartDate` and holds until the next rehire/GT.
32. **Cross-record difference assertions** (the second GT record must differ from the
    first on): `Assignment Number`, `DateStart`, `SourceSystemId`, `LegalEmployerName`,
    `AssignmentStatus`. And must **not** differ on `EffectiveStartDate`.
33. **No TERMINATION before or between the two GT records** — the first GT record *is*
    the logical termination in the current LE; a separate termination corrupts it.
34. **No REHIRE after the first GT record or between the two GT records;** a rehire is
    only valid after the second GT assignment if that second assignment has itself been
    terminated.

Report this step as a **structural-validation scorecard**: rule → entity → pass count /
fail count → offending person keys (sample) → severity (hard reject vs. cleanup). Pair
it with the Step 2.5 completeness scorecard for a complete conversion-readiness picture
— a person can be 100% complete on fields and still be a hard reject on a sequencing
rule (e.g. a rehire with no preceding termination, or a one-record global transfer).

---

## Step 2.7 — Person & Assignment sub-entity validation rules (run when the sub-entities are present)

A full worker conversion is not just Worker + PersonName + Assignment — it carries a fan
of **child sub-entities** that each load as their own HDL business object and reject on
their own rules. They divide into **person-child** objects (keyed to `PersonNumber`, which
must exist in Worker, with an effective/from date that must not predate the person's Worker
`EffectiveStartDate`) and **assignment-child** objects (keyed to `AssignmentNumber`/
`PersonNumber`, which must exist in Assignment). Three rules apply to **every** sub-entity —
dates in `YYYY/MM/DD` (except `ExternalIdentifiers`, which is `YYYY/MM/DD HH:MM:SS`), all
lookup values configured/present in the target, and no required/mandatory field blank — so
check them per entity. Validate each present sub-entity and roll up to a per-entity verdict
(🟢 / 🟡 / 🔴 / ⬜).

**Shared person-child contract** (applies to PersonLegislativeData, PersonAddress,
PersonEmail, Person NID, PersonPhone, PersonEthnicity, PersonCitizenship, PersonVisa):
- `PersonNumber` present and **exists in the Worker entity** (or the parent is given by
  `PersonId(SourceSystemId)`, which is mandatory when Fusion generates person numbers).
- The sub-entity's effective/from date (`EffectiveStartDate`, or `DateFrom` where that is the
  key) is **not earlier/less than** the same person's `EffectiveStartDate` in Worker.
- Required fields not blank; lookups configured.

**`PersonLegislativeData`**
- `EffectiveStartDate`, `PersonNumber`, `LegislationCode` not blank (plus the shared contract).

**`PersonAddress`**
- `PersonNumber`, `EffectiveStartDate`, `AddressLine1`, `AddressType`, `Country` not blank.
- If `Country` = US, `PostalCode` is 5 digits.
- The combination of `Region1`, `Region2`, `PostalCode`, `TownorCity` matches the configured
  Fusion geographies (plus the shared contract).

**`PersonEmail`**
- `PersonNumber` not blank; `EmailType`, `PrimaryFlag`, `EmailAddress` not blank (plus the
  shared contract).

**`Person NID` (National Identifier)**
- If `NationalIdentifierType` = SSN, the number has 9 digits **and keeps its hyphens**
  (`987-65-4322`). **Oracle:** always load the country's formatting characters; without them
  duplicate-person checks on national ID find nothing.
- `PersonNumber` exists in Worker; required not blank; lookups configured. *(Treat the NID as
  sensitive — never echo full values back; validate format/length only.)*

**`PersonPhone`**
- `PersonNumber` exists in Worker; `DateFrom` not earlier than the Worker `EffectiveStartDate`;
  lookups configured; required not blank.

**`PersonEthnicity`**
- `PersonNumber`, `Ethnicity` not blank; `LegislationCode` not null (plus the shared contract).
  *(Sensitive demographic data — handle securely.)*

**`PersonCitizenship`**
- `PersonNumber`, `LegislationCode`, `CitizenshipStatus` not blank; `DateFrom` not null (plus
  the shared contract).

**`PersonVisa`**
- `EffectiveStartDate`, `PersonNumber` not blank; `LegislationCode` not blank (plus the shared
  contract).

**`ExternalIdentifiers`**
- Date in `YYYY/MM/DD HH:MM:SS` format (note the time component — different from every other
  entity); lookups configured; required not blank.

**Assignment-child objects** (keyed to Assignment, not just Worker):
- **`AssignmentSupervisor`** — dates `YYYY/MM/DD`; lookups configured; `AssignmentNumber` and
  `ManagerPersonNumber` present in the Assignment entity; the person's `EffectiveStartDate`
  equals the same person/assignment's `EffectiveStartDate` in Assignment **or** the
  transaction date has a matching same-date transaction for that person (not the manager) in
  Assignment; and the **manager is Active as of that `EffectiveStartDate`** in Assignment.
- **`AssignmentWorkMeasure`** — dates `YYYY/MM/DD`; lookups configured; `PersonNumber` and
  `AssignmentNumber` present in the Assignment entity; the person's `EffectiveStartDate` not
  earlier/less than the same person's `EffectiveStartDate` in Assignment.

These load **after** their parent (Worker for person-child, Assignment for assignment-child),
so a sub-entity row whose person isn't in Worker, whose assignment isn't in Assignment, or
whose date predates the parent is a hard reject regardless of its own internal completeness.
Fold the results into the structural-validation scorecard alongside Steps 2.5–2.6.

## More rules from Oracle's guide

- **Every Assignment needs a WorkTerms row** for the same date, with matching `EffectiveStartDate` and
  `EffectiveEndDate`. Missing it gives "WorkTerms records required".
- **One primary each:** one primary work relationship per person at a time, one primary assignment per
  work relationship, and one primary when several addresses, phones or emails are loaded together.
- **Person legislative data starts on the person's earliest start date**, even for a legislation joined
  years later. At least one record must always remain.
- **Address geography is not checked by HDL or REST.** After loading, run *Validate Geographies of
  Addresses Against Master Geographies* (`PER_ADDRESSES_F`, run type `ALL`, country code).
- **Managers load before their reports.** Split large files so both don't land in one load.
- **FTE:** either load AssignmentWorkMeasure or use `SET CALCULATE_FTE Y`, never both for one
  assignment. The second needs working hours and standard hours on the assignment, and sets no headcount.
- **V3 seniority dates can be updated, not created.** Run *Calculate Seniority Dates* first.
- **`LastWorkingDate`** must be on or before the termination date.
