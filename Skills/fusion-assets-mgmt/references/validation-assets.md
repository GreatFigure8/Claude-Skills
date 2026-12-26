# Step 2.5 — Mass Additions load-readiness checklist (always run it)

The Mass Additions load and Post reject or mis-depreciate assets on missing/invalid control
data. Validate the file against the required-and-conditional set and report completeness
(% populated, blanks, invalid values) per element, rolling up to a per-area readiness
verdict (🟢 loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Required set (`FA_MASS_ADDITIONS`)**
- Book — present, resolves to a configured corporate (or tax) book.
- Asset number / description — present; asset number unique (or system-generated per the
  client's numbering).
- Asset category — present and resolves to a configured category with depreciation defaults.
- Cost — present, positive; consistent with reserve and NBV (Step 2A).
- Units — present, positive where required; multi-distribution units sum correctly.
- Date placed in service — present, valid; in the past for a mid-life conversion; in an open
  period for accounting.
- Depreciation method & life — present or defaulted from category; valid combination.
- Prorate convention — present or defaulted; valid.
- Asset / accumulated-depreciation / expense **accounts** — resolve to postable detail COA
  combinations, pass cross-validation; leading-zero segments preserved.
- Assignment (cost center / location / employee) — present and resolvable.

**Mid-life conditional set**
- Accumulated depreciation (reserve) — present for a mid-life conversion; ≤ cost; consistent
  with elapsed life.
- YTD depreciation — present where the conversion lands mid-fiscal-year; ≤ accumulated
  depreciation.
- Queue/post status — staged correctly (e.g. `POST`) for the conversion.

**Common-gotcha set**
- Duplicate asset number / tag number — none (unless intentional parent-child).
- CIP assets flagged correctly (CIP carries cost but no depreciation/reserve).
- Fully-depreciated assets — handled per scope decision (load vs. exclude).
- Tax book basis — if a tax book is in scope, its cost/reserve basis is supplied separately,
  not assumed equal to corporate.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a
verdict. An asset file can be internally consistent and still be blocked if the category
isn't configured, the book doesn't resolve, the in-service period is closed, or the account
combination fails cross-validation — say so.
