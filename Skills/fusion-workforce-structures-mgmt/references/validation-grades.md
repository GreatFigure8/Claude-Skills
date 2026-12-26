# Step 2.5 — Grade HDL sub-entity load-readiness checklist (always run it)

The grade conversion loads through HDL as a **set of related business objects**, not one
flat file, and each rejects on its own missing/invalid attributes or unresolved cross-
references. Validate the file against the sub-entity set below and report completeness (%
populated, blanks, invalid values) per element, rolling up to a per-entity readiness
verdict (🟢 loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable). Three rules
apply to **every** sub-entity — dates in `YYYY/MM/DD`, all lookup values configured/present
in the target, and no required/mandatory field blank — so check them per entity rather than
once globally.

**`GradeLadder`**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.

**`Grade`**
- Required fields not blank; lookups configured.
- `GradeCode` unique within its grade set. The same code may repeat in another set.
- `GradeName` unique within its set.

**`GradesInLadder`**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- (The grades placed in a ladder must resolve to real grades — see GradeStep's cross-
  reference rule, which applies to ladder membership too.)

**`GradeStep`**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- **Every grade referenced in `GradeStep` exists in the `Grade` entity** (the cross-entity
  integrity rule — the most common grade-load reject).

**`GradeRate` + `GradeRateValue`**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- (Rate keyed to its LDG/legislative context; min/mid/max consistent with the value-grade
  model surfaced in Step 2.)

**`StepRate` + `StepRateValue`**
- Dates in `YYYY/MM/DD`; lookups configured; required fields not blank.
- (Step-rate values consistent with the step model; one rate value per grade and step in the ladder. The ceiling step belongs
  to the grade, not the ladder: `PER_GRADES_F.CEILING_STEP_ID`.)

For each element report present? (Y/N), % populated, invalid/placeholder values, and a
verdict. The grade objects load in dependency order: grade sets and legislative data groups, then `Grade.dat` (each grade with its
steps), then `GradeLadder.dat` (the ladder, its grades and its step rates), then `GradeRate.dat`. Progression ladders use their
own objects; see `references/hdl-guide.md`. So a structurally
clean file can still be blocked if a `GradeStep` references a grade absent from the `Grade`
entity, a lookup isn't configured, or a date is malformed. Surface those as blockers.
