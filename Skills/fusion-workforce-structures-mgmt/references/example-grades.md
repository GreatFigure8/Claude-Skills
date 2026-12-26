# Worked example — US industrial/manufacturing grade master (union-driven)

A client provides one XLSX grade extract (~12,200 rows, 21 columns: GradeCode,
GradeName, effective dates, SetCode, ActiveStatus, GradeRateName, LDG, Minimum/Mid/
Maximum/Value amounts, GradeLadderName, GradeStepName, GradeStepSequence,
CeilingStepFlag, StepRateValueAmount). Profiling yields:

- **Detection** — Single XLSX data extract; grain is one row per grade (each grade
  code is unique across all rows). Grade names are mostly unique but several recur
  (the same classification repeated per plant). It is a point-in-time snapshot, **not**
  a date-effective history despite the date columns.
- **Date-effectivity is flattened.** Every row carries the same effective start
  (`1951-01-01`) and the same effective end (`4712-12-31`, Oracle's high-date). This
  is an export artifact: there is no real 1951 history to convert — pick a single
  go-live effective date and load on that.
- **The headline finding — grades used as steps.** ~12,200 grade codes resolve to only
  ~289 grade ladders, and the large majority of ladders carry a **single step**
  (StepRateValueAmount populated on every row; GradeStepSequence is `STEP1` / `1` for
  most). The client has modeled each pay point as its own grade. The Fusion-correct
  model is *far fewer classification grades, each carrying a grade ladder with its
  steps* — the conversion strategy fork (faithful lift-and-shift of ~12K grades vs.
  collapse-and-refactor) is the single biggest decision.
- **Intelligent grade keys.** Grade codes and ladder names embed country/state (`USVA`,
  `USNC`), a plant code (`0384`, `71B2`), and a **union local** (`USW 694`, `GCIU
  388M`, `Non-Union`). Roughly 7,450 rows are union and ~4,730 are non-union. The true
  grade is the wage classification; plant/state/union are organization and bargaining-
  unit dimensions that should live on the assignment, the ladder, or a job — not
  inside the grade code. Decoding this key is a major naming-standard decision and
  drives a legacy→Fusion crosswalk.
- **Missing Legislative Data Group — hard blocker.** Every rate-bearing row has a
  **null LDG**, and the only set code is `COMMON`. Grade rates in Fusion must be keyed
  to an LDG; the missing LDG must be resolved (one US LDG at minimum, possibly a
  union/non-union or multi-state partition) before any grade-rate load. The single
  common set is a partitioning decision to confirm.
- **Rate model — step rates, no salary ranges.** Min/Mid/Max/Value amounts are
  **entirely empty**; only StepRateValueAmount is populated. So this is a pure
  step-rate world with **no salary ranges** — Compensation has nothing to anchor
  compa-ratio or range-spread against today. Rates look hourly (nonzero median ≈ 26.8,
  max ≈ 58.6). ~341 rows carry a zero rate — placeholder vs. data error to confirm.
- **Referential-integrity defects.** Every grade maps to exactly one ladder (good),
  but **288 of 289 ladders have multiple rows flagged as the ceiling step** —
  CeilingStepFlag is unreliable and must be reconstructed (exactly one ceiling per
  ladder). Step sequences are inconsistent (numeric `1`–`90+` alongside alpha codes
  `BC`, `P5`, `L1`, `STEP1`) and need a normalized step-naming convention. ~31 grade
  names are blank/placeholder (start with a delimiter) — a data-quality gate.
- **Operating-model fingerprint** — plant-level union wage classifications with
  per-local step schedules, maintained as a flat grade list, fingerprint a
  **multi-site unionized US manufacturing compensation structure** → multi-LDG / multi-
  bargaining-unit rate strategy, grade-ladder-per-classification design, a heavy
  Payroll-element and costing seam, and an automatic-step-progression question driven
  by CBA seniority rules.
- **Gaps / next-data requests** — to convert findings into design, request: the union
  CBA pay scales to validate ladders and step rates and to confirm progression rules;
  confirmation of legislations/currencies and the intended LDG partition; the
  job/position-to-grade mapping for valid-grade defaulting; and the Compensation
  salary-basis design to confirm whether any value/range grades are wanted at all or
  the world stays pure step-rate.

This is the depth bar for any artifact you profile — for a *data* artifact,
match it on grade/set/LDG/ladder/step/rate structure and conversion; for a
*transcript*, match it on the five veins of Step 1.5.
