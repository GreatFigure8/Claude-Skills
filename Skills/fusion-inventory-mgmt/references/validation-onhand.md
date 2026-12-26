# Step 2.5 — On-hand load-readiness checklist (always run it)

The on-hand and cost loads reject on missing/invalid references, control mismatches, or balances that
don't reconcile. Validate the file against the required-and-conditional set and report completeness
(% populated, blanks, invalid values) per element, rolling up to a per-area readiness verdict (🟢
loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Required set (on-hand quantity)**
- Organization — present, resolves to a configured inventory org.
- Item — present, resolves to a configured item enabled in that org.
- Subinventory — present, resolves; asset/expense consistent with the load intent.
- Locator — present where the subinventory is locator-controlled; resolves.
- UOM — present; item primary UOM or a defined conversion.
- Quantity — present, numeric; sign/zero policy honored.
- Snapshot/transaction date — present, valid; within the open period for accounting.

**Control set (must match item control attributes)**
- Lot number — present for lot-controlled items; lot attributes valid where required.
- Serial numbers — present for serial-controlled items, one per unit, unique; quantity = serial
  count.
- Revision — present for revision-controlled items.

**Cost / valuation set**
- Unit cost — present (cost load) and consistent with the cost method; zero-cost only where intended.
- Cost org / book — resolves; quantity↔cost agreement holds.
- Extended value reconciles to the GL valuation account by org.

**Common-gotcha set**
- Duplicate balance keys (item × org × subinv × locator × lot × serial) — none.
- Leading-zero item/lot/locator codes preserved as strings.
- Negative or zero quantities — only per documented policy.
- Referenced-but-absent items/orgs/subinventories/locators — none.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a verdict. A
file can reconcile in total and still be blocked if a serial-controlled item has no serials, a UOM
conversion is missing, or a subinventory doesn't resolve — say so.
