# Worked example — HDL Position.dat (workforce-structure foundation conversion)

A client provides an HDL `Position.dat` file (pipe-delimited, `METADATA|Position|...` then
`MERGE|Position|...` rows, with companion `PositionValidGrade` and `PositionHierarchy`).
Profiling yields:

- **Detection** — HDL Position load (the `Position` + `PositionValidGrade` + `PositionHierarchy`
  objects are the fingerprint). Parse METADATA to map attributes, read the MERGE rows. A
  `SourceSystemId`/`SourceSystemOwner` crosswalk pair, a single BU/legal-employer context, and a
  parent-position hierarchy — a standard foundation conversion fingerprint, positions sitting
  between the upstream (jobs/departments/locations/grades) and downstream (workers/assignments)
  loads.
- **Reference-resolution & hierarchy proof (the headline)** — for every position confirm BU,
  department, job, location, and valid grade(s) are populated and that each value **resolves to
  the corresponding foundation catalog** (jobs/departments/locations/grades), then walk the
  parent-position links for orphans/cycles and confirm a single intended root; then, if the
  worker extract is present, confirm **every position the workers reference exists here**. A
  clean file has zero blank references, full reference resolution, a well-formed hierarchy, and
  full demand coverage — the strongest signal of a clean conversion and the hinge that unblocks
  the worker load. 🟢 / 🔴 driven by the checks (unresolved references are the most common red).
- **FTE/headcount consistency** — FTE ≤ headcount, headcount ≥ 1 for active positions, FTE
  plausible against the working-hours model; flag any position with FTE > headcount, zero/blank
  budget under position control, or implausible FTE. This drives how strictly assignments will be
  validated against the position. 🟡 on inconsistencies.
- **Position model** — distinct positions and positions-per-department/job; single vs. pooled
  position types; the position-vs-job alignment (many positions per job is normal; one-per-person
  flags proliferation). If the code is an intelligent key embedding department/job/level, decode
  it. 🟡 on the proliferation and intelligent-key gates.
- **Control posture** — `SourceSystemId` unique, references and position type populated, hierarchy
  present. These resolve to load gates: **every referenced BU/department/job/location/grade must
  be configured**, the **hierarchy must be well-formed**, **FTE/headcount must be consistent**,
  and **positions must load after jobs/departments/locations/grades and before workers/
  assignments** — the two-sided foundation sequence. ⬜ where the upstream catalogs aren't
  provided to confirm resolution.
- **Load-readiness verdict** — catalog clean (🟢) if every reference resolves and the hierarchy is
  well-formed; open items are reference/sequence-side (🟡/⬜): confirm jobs/departments/locations/
  grades exist and resolve; validate the hierarchy; reconcile FTE/headcount; decode the
  intelligent key if present; pick a go-live effective date if dates are flattened; preserve
  leading-zero codes; and load positions after the upstream foundation and before workers.
- **Gaps / next-data requests** — the **job, department, location, and grade extracts** (to
  confirm every position reference resolves — the single most important request); the **position-
  hierarchy file** (to validate the hierarchy); the **headcount/FTE/budget file** (to confirm
  position-control consistency); the **worker extract** (to confirm the catalog covers downstream
  demand); and confirmation of **position-management and position-control scope**.

This is the depth bar — for a *data* artifact, match it on the multi-reference resolution and
hierarchy proof, the FTE/headcount consistency check, the position-model reverse-engineering, the
load-readiness checklist, and the two-sided foundation sequence; for a *transcript*, mine the
position-management strategy, position-control posture, and position-vs-job decisions.
