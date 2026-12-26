# Worked example — HDL Job.dat (workforce-structure foundation conversion)

A client provides an HDL `Job.dat` file (pipe-delimited, `METADATA|Job|...` then
`MERGE|Job|...` rows, with a companion `JobLegislativeInfo`). Profiling yields:

- **Detection** — HDL Job load (the `Job` + `JobLegislativeInfo` business objects are the
  fingerprint). Parse the METADATA line to map attributes, read the MERGE rows. A single US
  legislation, a `SourceSystemId`/`SourceSystemOwner` crosswalk pair, and a single set — a
  standard foundation conversion fingerprint.
- **Catalog-integrity proof (the headline)** — confirm job codes are unique within the set,
  every set value resolves, every job family resolves (or is intentionally blank), and
  effective dates are sane; then, if the worker extract is present, confirm **every job the
  workers reference exists in this catalog**. A clean file has unique codes, full resolution,
  and complete demand coverage — the strongest signal of a clean conversion and the
  prerequisite that unblocks the worker load. 🟢 / 🔴 driven by the checks.
- **Catalog & family model** — distinct jobs and families, jobs-per-family distribution, FLSA
  exempt/non-exempt split. If the code is an intelligent key embedding level/location, decode
  it (a naming-standard decision). If the catalog is very large and granular (approaching one
  job per person), flag the **job-vs-position fork** — the client may need positions with
  jobs as the broader classification. 🟡 on the intelligent-key and granularity gates.
- **Control posture** — `SourceSystemId` unique, set populated, families and legislation
  present. These resolve to load gates: the **set must be configured**, **families must
  resolve**, the **legislation must be valid**, and **jobs must load before workers/positions/
  assignments** — the foundation-object sequence. ⬜ where target config can't be confirmed
  from the file.
- **Load-readiness verdict** — catalog clean (🟢) if codes are unique and references resolve;
  open items are configuration/sequence-side (🟡/⬜): confirm sets and families exist, decode
  the intelligent key if present, pick a go-live effective date if dates are flattened,
  preserve leading-zero codes, and load jobs ahead of the worker/position loads.
- **Gaps / next-data requests** — the **job-family list** (to confirm families resolve); the
  **set definitions**; the **worker/position extract** (to confirm the catalog covers
  downstream demand); the **grade list** if valid-grade mappings are included; and
  confirmation of the **legislations in scope**.

This is the depth bar — for a *data* artifact, match it on the catalog-integrity proof, the
catalog/family reverse-engineering, the load-readiness checklist, and the foundation-object
sequence; for a *transcript*, mine the set strategy and the job-vs-position decision.
