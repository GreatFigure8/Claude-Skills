# Step 2.5 — Position HDL load-readiness checklist (always run it)

The HDL Position load rejects on missing/invalid attributes or unresolved references. Validate
the file against the required-and-conditional set and report completeness (% populated, blanks,
invalid values) per element, rolling up to a per-area readiness verdict (🟢 loadable / 🟡
loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Required set (`Position`)**
- SourceSystemId + SourceSystemOwner — present, unique (the crosswalk key).
- Position code — present, unique within the BU/set.
- Name — present.
- Business unit — present, resolves to a configured BU.
- Department — present, resolves to a configured department.
- Job — present, resolves to a configured job.
- Location — present, resolves to a configured location.
- Position type — present, valid (single / shared / pooled).
- Effective start date — present, valid; single go-live date if history is flattened; not
  before the effective dates of referenced objects.
- Active/status — valid; active scope decided.

**Headcount / FTE set**
- FTE — present, positive, plausible; ≤ headcount.
- Headcount / budget — present where position control is used; ≥ 1 for active positions.
- `EntryGradeCode` — present where required; not missing.

**Reference / hierarchy set (`Position`)**
- Job — resolves; **the job is part of the Job file provided** (not just a configured value).
- GradeLadder — valid and part of the GradeLadder data provided; `EntryStep` present and valid.
- Valid grade(s) (`PositionValidGrade`) — each resolves to a configured grade where populated.
- Parent position (`PositionHierarchy`) — every parent provided is valid and part of the
  position data; resolves to a real position; no orphan; no cycle.
- Business unit — present (not missing); the **correct BU is tagged to the Department**, and
  BU assignments are consistent between the Departments and the GradeLadders (flag BU
  discrepancies).
- Union — valid; and the **union's legislation matches the legislation of the employees at the
  top of the stack** (flag a union configured to a different legislation than the population).
- `WorkersCompCode` — valid.

**`PositionGrade` sub-entity**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- The given Step is present and valid (not missing/invalid).

**Common-gotcha set**
- Duplicate position code within the BU/set — none.
- Leading-zero codes (position/job/department/location/grade) preserved as strings.
- Missing Step, missing BusinessUnit, missing `EntryGradeCode` — none.
- Invalid Union / WorkersCompCode / GradeLadder / Parent Position — none.
- Referenced-but-absent foundation objects — every job/department/location/grade a position
  references exists in its catalog (and the job specifically in the provided Job file).
- Referenced-but-absent positions — every position a worker/assignment extract references
  exists here.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a verdict.
A position catalog can be internally clean and still be blocked if a referenced department/job/
location/grade doesn't exist, the job isn't in the provided Job file, the GradeLadder/Step/Union/
WorkersCompCode is invalid, a parent position is missing, a BU is missing or mis-tagged to its
department, the union legislation conflicts with the population, the hierarchy has orphans, or
FTE exceeds headcount — say so.
