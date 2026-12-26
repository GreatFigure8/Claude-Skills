# Worked example — FBDI on-hand inventory-balance conversion (cutover opening balance)

A client provides an FBDI on-hand quantity load and a companion cost load — header band above a couple
of title rows, data below, the two joining on item × organization. Profiling yields:

- **Detection** — Fusion FBDI on-hand + cost conversion (the on-hand quantity interface plus the cost
  interface is the fingerprint). The quantity load carries item/org/subinventory/locator/lot/serial/UOM/
  quantity at a single cutover snapshot date; the cost load carries item × cost-org unit cost — a
  textbook opening-balance inventory conversion fingerprint. Multiple inventory orgs, a standard-cost
  method.
- **Quantity×cost → GL reconciliation proof (the headline)** — for every balance compute extended value
  = quantity × unit cost, sum by organization, and tie to the GL inventory-valuation account; confirm
  every quantity line has a matching cost and vice versa. Report the total quantity and extended value
  per org, lines where quantity has no cost (unvalued on-hand) or cost has no quantity (orphan), and any
  org whose value doesn't tie to the GL. A clean file reconciles to the penny by org with full quantity↔
  cost agreement — the strongest signal of a clean conversion. 🟢 / 🔴 driven by the arithmetic.
- **Reference-resolution & control proof** — every item, org, subinventory, locator (where locator-
  controlled), and UOM resolves to configured data, and the control detail matches the item: lot-
  controlled items carry a lot, serial-controlled items carry one unique serial per unit (serial count =
  quantity), locator-controlled subinventories carry a locator. Report unresolved references per type and
  control mismatches (a serial item with no serials, a non-lot item carrying a lot) — the top reject
  sources. Leading-zero item/lot codes **must be preserved as strings**. 🟡/🔴 on mismatches and
  resolution gaps.
- **Item/org/cost model** — distinct orgs and subinventories (asset vs. expense), locator usage; the
  item control mix (lot/serial/locator/revision); item/value concentration (a few items carrying most of
  the valuation); standard-cost unit-cost distribution with zero-cost and high-value outliers flagged. If
  item/subinventory codes are intelligent keys, decode them. 🟡 on the preserve-as-string and structure-
  granularity gates.
- **Control posture** — single cutover snapshot date, a standard-cost method, references and control
  detail populated. These resolve to load gates: **items (with control and UOMs), orgs, subinventories,
  locators, and cost setup must be configured**, the **on-hand value must reconcile to the GL valuation
  account**, and the **snapshot must be a clean cutover** with in-transit/WIP/consigned scope decided —
  unverifiable from the file alone (request the item/structure master, the valuation report, and the
  cutover plan). ⬜
- **Load-readiness verdict** — structure and reconciliation clean (🟢) if quantity×cost ties to the GL,
  the loads agree, references resolve, and control matches; open items are reference/control/config-side
  (🟡/⬜): confirm items/orgs/subinventories/locators/UOMs and cost setup exist and resolve; fix control
  mismatches and missing UOM conversions; preserve leading-zero codes; decide in-transit/WIP/consigned
  scope and the cutover snapshot; and load on-hand as a miscellaneous-receipt opening balance after the
  structures and item master.
- **Gaps / next-data requests** — the **item master** (control attributes, UOMs/conversions) to confirm
  resolution and control consistency; the **subinventory/locator/org structure** to confirm references
  resolve; the **cost file** if only quantity is present (to value and reconcile); the **stock-status/
  valuation report** to reconcile to the GL; confirmation of the **cost method and cutover scope**; and
  the **GL valuation account mapping**.

This is the depth bar — for a *data* artifact, match it on the quantity×cost → GL reconciliation proof,
the reference-resolution & control proof, the item/org/cost reverse-engineering, the load-readiness
checklist, and the structure prerequisites; for a *transcript*, mine the org/cost-method design and the
cutover strategy.
