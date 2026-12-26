# Worked example — HDL Salary.dat (compensation conversion)

A client provides an HDL `Salary.dat` file (pipe-delimited, `METADATA|Salary|...` then
`MERGE|Salary|...` rows), alongside the assignment extract. Profiling yields:

- **Detection** — HDL Salary load (the `Salary` business object is the fingerprint). Parse METADATA
  to map attributes, read the MERGE rows. A person/assignment crosswalk key and a single salary
  basis — a standard compensation conversion fingerprint, salary sitting after the worker/assignment
  loads.
- **Assignment-alignment & lifecycle proof (the headline)** — for every salary row confirm the
  `PersonNumber` exists in the Assignment data, its `EffectiveStartDate` lands on a date that **has a
  transaction in Assignment** for that person, and **no salary is dated after a termination or in a
  termination→rehire gap**. Report persons missing from Assignment, salary dates with no assignment
  event, and any after-termination/in-gap salary. A clean file has full person coverage, every salary
  aligned to an assignment transaction, and no lifecycle violations — the strongest signal of a clean
  conversion. 🟢 / 🔴 driven by the checks (unaligned dates and after-termination salary are the most
  common reds).
- **Salary-basis & rate model** — the distinct bases (hourly/monthly/annual) and their distribution;
  the amount distribution per basis with unit sanity (annual vs. hourly) and outliers flagged; whether
  salary is a single amount or components. 🟡 on unit-inconsistency and missing-basis gates.
- **Control posture** — required fields, basis, amount, and dates populated; person/assignment keys
  present. These resolve to load gates: the **salary bases must be configured**, **worker and
  assignment must be loaded first**, every salary must **align to an assignment transaction**, and
  the **lifecycle must be respected** — the late-load dependency. ⬜ where the assignment extract isn't
  provided to confirm alignment.
- **Load-readiness verdict** — file clean (🟢) if every salary aligns and the lifecycle holds; open
  items are alignment/dependency-side (🟡/⬜): confirm persons exist in Assignment, align salary dates
  to assignment events, resolve bases, fix amounts inconsistent with their basis, preserve leading-
  zero keys, and load salary after worker/assignment.
- **Gaps / next-data requests** — the **assignment extract** (to confirm timeline alignment and
  lifecycle — the single most important request); the **salary-basis definitions** (to confirm bases
  resolve); confirmation of the **component model**; and the **grade-rate data** if salary validates
  against ranges.

This is the depth bar — for a *data* artifact, match it on the assignment-alignment & lifecycle proof,
the salary-basis/rate reverse-engineering, the load-readiness checklist, and the late-load dependency;
for a *transcript*, mine the salary-basis design and the component/grade-rate alignment.
