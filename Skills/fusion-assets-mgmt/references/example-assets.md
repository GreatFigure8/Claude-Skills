# Worked example — Mass Additions FBDI (mid-life asset conversion)

A client provides a Mass Additions FBDI workbook — `FA_MASS_ADDITIONS`, header band above a
couple of title rows, data below. Profiling yields:

- **Detection** — Fusion FBDI Mass Additions (the `FA_MASS_ADDITIONS` layout is the
  fingerprint). A single corporate book, assets staged to `POST`, **populated accumulated
  depreciation** and **past in-service dates** — a textbook mid-life conversion fingerprint
  (not a new-asset load). Functional-currency cost; assignments by cost center and location.
- **Cost/reserve/NBV proof (the headline)** — for every asset, cost − accumulated
  depreciation = NBV: report the count that ties to the penny vs. not, the assets with reserve
  > cost (over-depreciated) or blank/negative NBV, and YTD depreciation > accumulated
  depreciation. Then reconcile **total cost** to the GL asset-cost account and **total
  reserve** to the GL accumulated-depreciation account. A clean file ties 100% and reconciles
  on both lines — the strongest signal of a clean conversion. 🟢 / 🔴 driven by the arithmetic.
- **Category/depreciation/assignment model** — distinct categories with a few carrying most of
  the cost; predominantly straight-line with category-defaulted lives and prorate conventions;
  a population of fully-depreciated assets still on the books (a scope decision); assignments
  by cost center/location, with a handful of assets split across multiple distributions that
  must sum to 100% of units/cost. Leading-zero account and category segments that **must be
  preserved as strings**. 🟡 on the preserve-as-string, fully-depreciated-scope, and category-
  resolution gates.
- **Control posture** — corporate book, `POST` queue, accumulated depreciation and in-service
  dates populated, asset/reserve/expense accounts present. These resolve to load gates: the
  **asset categories must be configured** with depreciation defaults, the **book period must
  be open**, **every category/account/assignment must resolve**, and the **conversion approach
  (explicit reserve vs. recompute) must match the book's depreciation setup** — unverifiable
  from the file alone (request the category list and book config). ⬜
- **Load-readiness verdict** — structure and cost/reserve/NBV consistency clean (🟢) if the
  arithmetic ties and reconciles; open items are configuration/resolution-side (🟡/⬜): confirm
  categories, methods, lives, prorate, book, and accounts exist and resolve; confirm no
  duplicate asset/tag numbers; confirm multi-distribution assets sum correctly; decide fully-
  depreciated and CIP handling; preserve leading-zero segments through ETL.
- **Gaps / next-data requests** — the **fixed-asset register** (cost/reserve/NBV, in-service
  dates) to reconcile and validate consistency; the **asset-category list** (methods, lives,
  prorate, default accounts) to confirm categories resolve; the **depreciation/reserve report**
  to tie the GL accumulated-depreciation account; the **tax-book basis** if tax books are in
  scope; confirmation of the **open book period**; and the **location/assignment structure**.

This is the depth bar — for a *data* artifact, match it on the cost/reserve/NBV proof and GL
reconciliation, the category/depreciation/assignment reverse-engineering, the load-readiness
checklist, and the control-value/resolution gates; for a *transcript*, mine the asset-
lifecycle operating model, book structure, and conversion-approach decisions.
