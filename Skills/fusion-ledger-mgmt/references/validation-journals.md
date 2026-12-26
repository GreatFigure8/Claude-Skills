# Step 2.5 — GL_INTERFACE load-readiness checklist (always run it)

The Journal Import rejects or suspends on missing/invalid control data more than on
anything else. Validate the file against the required-and-conditional set and report
completeness (% populated, blanks, invalid values) per element, rolling up to a per-area
readiness verdict (🟢 loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Required control columns (the `*` columns)**
- `*Status Code` — `NEW` for a fresh import; anything else is a reject for a new load.
- `*Ledger ID` **or** resolvable Ledger Name — one must resolve to a configured ledger.
- `*Effective Date of Transaction` — present, valid date, in an open/future-enterable
  period matching the Period Name.
- `*Journal Source` — present and **configured in Fusion** (e.g. `Conversion`).
- `*Journal Category` — present and **configured in Fusion** (e.g. `Conversion`).
- `*Currency Code` — present, a valid enabled currency.
- `*Journal Entry Creation Date` — present, valid date.
- `*Actual Flag` — `A` / `B` / `E`; `A` for an actuals conversion.

**Account combination**
- The populated Segment1–N combination resolves against the configured COA, passes
  cross-validation, and uses **enabled, postable** detail values (not parent/summary
  values). Leading-zero segments preserved as strings.

**Amounts**
- Exactly one of Entered Debit / Entered Credit per line, positive; the journal balances
  (Step 2A). For foreign currency, Accounted amounts either provided consistently or left
  for the system to derive via the conversion type/rate.

**Foreign-currency conditional set** (only on non-functional-currency lines)
- `Currency Conversion Type` present; and either `Currency Conversion Rate` (User type) or
  a `Currency Conversion Date` for daily-rate lookup. Functional-currency lines must carry
  none of these.

**Period & reconciliation**
- Period Name matches the effective date's period; the file ties to its trial-balance
  target if one was provided.

For each element report: present? (Y/N), % populated, invalid/placeholder values, and a
verdict. A file can be 100% balanced and still be blocked if `Conversion` is not a
configured source/category or the period is closed — say so.
