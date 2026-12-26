# Step 2.5 — Job HDL load-readiness checklist (always run it)

The job conversion loads through HDL as a **set of related business objects**, not one flat
file, and each rejects on its own missing/invalid attributes or unresolved cross-references.
Validate the file against the sub-entity set below and report completeness (% populated,
blanks, invalid values) per element, rolling up to a per-entity readiness verdict (🟢 loadable
/ 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable). Three rules apply to **every** sub-
entity — dates in `YYYY/MM/DD`, all lookup values configured/present in the target, and no
required/mandatory field blank — so check them per entity rather than once globally. The
`SourceSystemId`/`SourceSystemOwner` crosswalk pair should be present and unique on each.

**`JobFamily`**
- Required fields not blank; lookups configured; dates in `YYYY/MM/DD`.
- `JobFamilyCode` unique.
- The combination of `JobFamilyCode` + `JobFamilyName` unique.

**`Job`**
- Required fields not blank; lookups configured; dates in `YYYY/MM/DD`.
- `JobCode` unique.
- The combination of `JobCode` + `JobName` unique.

**`JobGrade`**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- **Every `JobCode` in `JobGrade` exists in the `Job` entity.**
- **Every grade tagged to a job in `JobGrade` is present in the system** (grades must
  already exist — a cross-object prerequisite).

**`JobExtraInfo` (Job Extra Information)**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- **Every job in `JobExtraInfo` exists in the `Job` entity.**

**`JobLegislativeInfo` (Job Legislative Extra Information)**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- **Every job in `JobLegislativeInfo` exists in the `Job` entity.**
- **The `EffectiveStartDate` of a job in `JobLegislativeInfo` equals the `EffectiveStartDate`
  of the same job in the `Job` entity.**

**Common-gotcha set**
- Duplicate job/job-family code — none; leading-zero codes preserved as strings.
- Referenced-but-absent jobs — every job a worker/position extract references exists here.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a
verdict. The objects load in dependency order — `JobFamily` and `Job` before `JobGrade`/
`JobExtraInfo`/`JobLegislativeInfo` — so a structurally clean file can still be blocked if a
`JobGrade`/`JobExtraInfo`/`JobLegislativeInfo` row references a job absent from the `Job`
entity, a tagged grade doesn't exist, a legislative effective date disagrees with the job's,
a lookup isn't configured, or a code collides — say so.
