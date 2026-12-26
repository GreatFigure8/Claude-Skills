# Step 2.5 — Payables Invoice Import load-readiness checklist (always run it)

The import rejects or workbenches invoices on missing/invalid control data. Validate the
file against the required-and-conditional set and report completeness (% populated,
blanks, invalid values) per element, rolling up to a per-area readiness verdict
(🟢 loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Header required set (`AP_INVOICES_INTERFACE`)**
- Invoice identifier (`INVOICE_ID`) — present, unique, and referenced by the lines.
- `INVOICE_NUM` — present and unique per supplier (duplicate invoice numbers reject).
- Business unit — present, resolves to a Payables-enabled BU.
- Supplier + supplier site — both present and resolvable.
- `INVOICE_AMOUNT` — present; equals the sum of its lines (Step 2A).
- `INVOICE_DATE` — present, valid; in an open/future period for accounting.
- Currency — present, valid; FX invoices carry a rate/type or date.
- Source — present and **configured** (e.g. `Conversion`).
- Invoice type — present and valid (Standard / Credit Memo / Prepayment / Debit Memo).
- Payment terms — present and **configured**; terms date as needed.
- Liability account / liability combination — resolves to a postable combination.

**Line required set (`AP_INVOICE_LINES_INTERFACE`)**
- `INVOICE_ID` — matches a header (no orphans).
- `LINE_NUMBER` — present, unique within the invoice.
- Line type (`LINE_TYPE_LOOKUP_CODE`) — Item / Tax / Freight / Misc, valid.
- `AMOUNT` — present; lines sum to the header.
- Distribution combination — resolves to a postable detail COA combination, passes cross-
  validation; leading-zero segments preserved.
- For matched lines — `PO_NUMBER` (+ line/shipment/distribution) resolves to an existing,
  open PO; match basis valid.

**Conditional / common-gotcha set**
- Duplicate invoice (same supplier + invoice number) — none.
- Tax: tax lines/classification consistent with the BU's tax configuration (or tax left
  for the system to calculate) — flag inconsistency.
- 1099/withholding: income-tax type/region present where the supplier is reportable.
- Prepayment application and credit-memo references resolve where used.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a
verdict. A file can tie header-to-line perfectly and still be blocked if `Conversion` is
not a configured source, the payment term doesn't exist, the supplier site won't resolve,
or invoice numbers duplicate — say so.
