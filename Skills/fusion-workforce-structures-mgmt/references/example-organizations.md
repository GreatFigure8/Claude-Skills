# Worked example — HDL Organization.dat departments (workforce-structure foundation conversion)

A client provides an HDL `Organization.dat` file (pipe-delimited, `METADATA|Organization|...`
with `OrgUnitClassification` = Department and a `DepartmentTree`). Profiling yields:

- **Detection** — HDL Department load (the `Organization` + Department classification +
  `DepartmentTree` objects are the fingerprint). Parse METADATA, read the MERGE rows. A
  `SourceSystemId`/`SourceSystemOwner` crosswalk pair, a single set/legal-employer context,
  and a parent-child tree — a standard foundation conversion fingerprint.
- **Hierarchy-integrity proof (the headline)** — walk the parent links: confirm every child
  resolves to a real parent (no orphans), no department is its own ancestor (no cycles), there
  is a single intended root, and codes are unique; then, if the worker extract is present,
  confirm **every department the workers reference exists in this structure**. A clean file
  has zero orphans, zero cycles, one root, unique codes, and full demand coverage — the
  strongest signal of a clean conversion and the prerequisite that unblocks the worker load.
  🟢 / 🔴 driven by the checks.
- **Structure & cost-center model** — tree depth and span; whether the structure is functional
  or divisional; the Department classification coverage; and how departments map to GL cost-
  center values (1:1, many:1, or unmapped), with leading-zero cost-center values that **must be
  preserved as strings** and resolve against the COA cost-center value set. If the code is an
  intelligent key embedding division/location, decode it. 🟡 on the preserve-as-string, cost-
  center-resolution, and intelligent-key gates.
- **Control posture** — `SourceSystemId` unique, Department classification present, set and
  cost-center populated. These resolve to load gates: the **classification and set must be
  configured**, the **cost-center value set must resolve**, the **tree must be well-formed**,
  and **departments (with the tree) must load before workers/positions/assignments** — the
  foundation-object sequence. ⬜ where target config can't be confirmed from the file.
- **Load-readiness verdict** — structure clean (🟢) if the tree is well-formed and references
  resolve; open items are configuration/sequence-side (🟡/⬜): confirm the classification, set,
  and cost-center value set exist and resolve; decode the intelligent key if present; pick a
  go-live effective date if dates are flattened; preserve leading-zero codes/cost-centers; and
  load departments and the tree ahead of the worker/position loads.
- **Gaps / next-data requests** — the **department-hierarchy/edge list** (to validate the
  tree); the **cost-center mapping** (to confirm GL links resolve); the **worker/position
  extract** (to confirm the structure covers downstream demand); confirmation of **sets/legal
  employers**; and the **location and manager references**.

This is the depth bar — for a *data* artifact, match it on the hierarchy-integrity proof, the
structure/classification/cost-center reverse-engineering, the load-readiness checklist, and
the foundation-object sequence; for a *transcript*, mine the tree design and the dept-vs-cost-
center alignment.
