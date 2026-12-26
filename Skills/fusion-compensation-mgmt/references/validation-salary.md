# Step 2.5 — Salary HDL load-readiness checklist (always run it)

The HDL Salary load rejects on missing/invalid attributes, unresolved bases, or salary that
doesn't align to the assignment timeline. Validate the file against the required-and-conditional
set and report completeness (% populated, blanks, invalid values) per element, rolling up to a
per-area readiness verdict (🟢 loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Required set (`Salary`)**
- All required/mandatory fields not blank.
- All lookup values configured/present in the target.
- Dates in `YYYY/MM/DD`.
- `PersonNumber` — present and **present in the Assignment template/data**.
- Salary basis — present, resolves to a configured basis.
- Amount/rate — present, numeric, consistent with the basis.

**Timeline / lifecycle set (the salary-specific gates)**
- **The salary `EffectiveStartDate` has a matching transaction in Assignment** for that person.
- **No salary is provided after the employee's termination, nor between a termination and a
  rehire.**

**Common-gotcha set**
- Person in Salary but not in Assignment — none.
- Salary `EffectiveStartDate` with no assignment event — none.
- Salary dated into a terminated/ineligible window — none.
- Leading-zero person/assignment codes preserved as strings; amounts not float-mangled.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a verdict. A
salary file can be internally complete and still be blocked if a person isn't in Assignment, a
salary date has no assignment transaction, the basis doesn't resolve, or a salary falls after a
termination — say so.
