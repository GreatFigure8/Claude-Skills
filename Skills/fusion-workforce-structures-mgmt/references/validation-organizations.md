# Step 2.5 — Organization HDL load-readiness checklist (always run it)

The HDL Organization load rejects on missing/invalid attributes or unresolved references.
Validate the file against the required-and-conditional set and report completeness (%
populated, blanks, invalid values) per element, rolling up to a per-area readiness verdict
(🟢 loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable). The rule set is seeded
from departments (the common classification); apply the same checks to other org types in
scope.

**Required set (`Organization` + `OrgUnitClassification`)**
- SourceSystemId + SourceSystemOwner — present, unique (the crosswalk key).
- Org code — present, unique within the set.
- **Name (`DepartmentName` / `Name`) — present and unique.**
- **Classification — present; every org appearing in `OrgUnitClassification` (e.g. a
  Department) is also present in the `Organization` entity** (no classification row pointing
  at an org that isn't defined).
- **`EffectiveStartDate` in `OrgUnitClassification` equals the `EffectiveStartDate` of the
  same org in the `Organization` entity** (the base record and its classification must agree
  on the effective date).
- Set / classification context — resolves to a configured set/legal-employer/BU.
- Effective start date — present, valid; single go-live date if history is flattened.
- All required/mandatory fields not blank; all lookup values configured/present in the target.
- Active status — valid; active scope decided.

**Hierarchy set (`DepartmentTree` / org-tree relationships)**
- Parent — resolves to a real org; no orphan.
- No cycles; intended root(s) only.
- Tree code/version — present and valid where a tree is loaded.

**Conditional set**
- Cost-center value — resolves against the COA cost-center value set where the org is
  GL-linked; leading zeros preserved.
- Manager / location — resolve to configured person/location where populated (cross-object
  prerequisites — those objects must exist first).

**Common-gotcha set**
- Duplicate org code or duplicate `Name` within a set — none.
- Classification row referencing an org absent from `Organization`, or with a mismatched
  effective date — none.
- Referenced-but-absent orgs — every org a worker/position extract references exists here.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a
verdict. An org list can be internally clean and still be blocked if the name isn't unique,
the classification is missing or points at an undefined org, the classification effective
date disagrees with the base record, the cost center doesn't resolve, or the tree has
orphans — say so.
