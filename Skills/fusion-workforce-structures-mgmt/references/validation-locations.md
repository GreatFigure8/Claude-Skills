# Step 2.5 — Location HDL load-readiness checklist (always run it)

The HDL Location load rejects on missing/invalid attributes or geography that doesn't resolve.
Validate the file against the required-and-conditional set and report completeness (% populated,
blanks, invalid values) per element, rolling up to a per-area readiness verdict (🟢 loadable /
🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Required set (`Location`)**
- SourceSystemId + SourceSystemOwner — present, unique (the crosswalk key).
- Location code — present, unique within the set.
- Name — present.
- Location set (`SetCode`) — present, resolves to a configured set.
- Country — present, a valid territory.
- Effective start date — present, valid; single go-live date if history is flattened.
- Active status — valid; active scope decided.

**Address / geography set**
- Address line 1 — present.
- City / region / state-province — present and country-correct.
- Postal code — present where the country requires it, correct format, preserved as a string.
- Geography resolves against the configured geography hierarchy for the country (or the
  geography must be loaded/extended first — a prerequisite).

**Conditional set**
- Legal-address / legislation flag — valid where set; ties to legal-entity setup.
- Timezone / other attributes — valid where populated.

**Common-gotcha set**
- Duplicate location code within a set — none.
- Dropped leading zeros on postal codes (Excel float artifact) — none.
- Duplicate name+address across codes — flagged for dedupe.
- Referenced-but-absent locations — every location a worker/department/position extract
  references exists here.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a verdict.
A location list can be internally clean and still be blocked if the set isn't configured, the
geography doesn't resolve, or a postal code lost its leading zero — say so.
