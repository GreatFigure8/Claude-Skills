# Worked example — HDL Location.dat (workforce-structure foundation conversion)

A client provides an HDL `Location.dat` file (pipe-delimited, `METADATA|Location|...` then
`MERGE|Location|...` rows). Profiling yields:

- **Detection** — HDL Location load (the `Location` business object is the fingerprint). Parse
  METADATA to map attributes, read the MERGE rows. A `SourceSystemId`/`SourceSystemOwner`
  crosswalk pair, a single set, and a US-dominant country span — a standard foundation
  conversion fingerprint.
- **Address/geography-validity proof (the headline)** — for every location confirm the country
  is valid, the state/city/postal are country-correct and resolve against the geography
  hierarchy, and postal codes retain their leading zeros (e.g. `02134`, not `2134`); flag any US
  row with a blank/invalid state or malformed ZIP, blank cities, and postal codes that don't
  match the country. Then, if the worker/department extract is present, confirm **every location
  it references exists in this inventory**. A clean file has valid countries, resolving geography,
  intact postal codes, unique codes, and full demand coverage — the strongest signal of a clean
  conversion and the prerequisite that unblocks the worker load. 🟢 / 🔴 driven by the checks.
- **Inventory & geography model** — distinct locations and countries, the geographic spread, and
  whether the Fusion geography hierarchy is populated for the in-scope countries (or must be
  loaded/extended first). Duplicate name+address pairs across codes flag likely duplicate sites
  to dedupe. If the code is an intelligent key embedding country/site/type, decode it. 🟡 on the
  postal-leading-zero, geography-resolution, dedupe, and intelligent-key gates.
- **Control posture** — `SourceSystemId` unique, set populated, country and address present,
  legal-address flags where used. These resolve to load gates: the **set must be configured**,
  the **geography hierarchy for each country must exist**, addresses must **resolve**, and
  **locations must load before workers/departments/positions/assignments** — the foundation-
  object sequence. ⬜ where target config can't be confirmed from the file.
- **Load-readiness verdict** — inventory clean (🟢) if addresses are geography-valid and codes
  unique; open items are configuration/sequence-side (🟡/⬜): confirm the set and the country
  geographies exist, resolve all addresses, dedupe near-duplicate sites, preserve postal leading
  zeros, decode the intelligent key if present, pick a go-live effective date if dates are
  flattened, and load locations ahead of the worker/department loads.
- **Gaps / next-data requests** — the **geography/address reference** (to validate addresses
  resolve); the **set definitions**; the **worker/department/position extract** (to confirm the
  inventory covers downstream demand); confirmation of **countries in scope** and their geography
  coverage; and the **legal-address list**.

This is the depth bar — for a *data* artifact, match it on the address/geography-validity proof,
the inventory/geography reverse-engineering, the load-readiness checklist, and the foundation-
object sequence; for a *transcript*, mine the location strategy and the legal-address alignment.
