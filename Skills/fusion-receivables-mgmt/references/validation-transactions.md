# Step 2.5 — AutoInvoice load-readiness checklist (always run it)

AutoInvoice rejects lines to the interface-errors workbench on missing/invalid control
data. Validate the file against the required-and-conditional set and report completeness
(% populated, blanks, invalid values) per element, rolling up to a per-area readiness
verdict (🟢 loadable / 🟡 loadable with cleanup / 🔴 blocked / ⬜ unverifiable).

**Line required set (`RA_INTERFACE_LINES_ALL`)**
- Business unit — present, resolves to a Receivables-enabled BU.
- Transaction Batch Source — present and **configured** (e.g. `Conversion`).
- Transaction Type — present and **configured** (Invoice / Credit Memo / etc.).
- `TRX_NUMBER` (and the grouping/reference keys) — present and consistent so lines group
  into the intended transactions.
- `LINE_TYPE` — LINE / TAX / FREIGHT / CHARGES, valid.
- Customer + bill-to site/use — present and resolvable (ship-to where required).
- `AMOUNT` / quantity×unit price — present, consistent, correctly signed.
- Currency — present, valid; FX carries rate/type or date.
- `TRX_DATE` / GL date — present, valid; GL date in an open period.
- Payment terms — present and **configured**.
- `CONVERSION_TYPE` / rate — for foreign-currency lines.

**Distribution set (`RA_INTERFACE_DISTRIBUTIONS_ALL`, if provided)**
- Each distribution ties to its interface line via the link key.
- Account class (REC / REV / TAX / FREIGHT) valid; the combination resolves to a postable
  detail COA combination and passes cross-validation; leading-zero segments preserved.
- Distributions balance to the line; Receivable equals the transaction total.

**Conditional / common-gotcha set**
- Duplicate transaction number within a batch source — none.
- Credit memos reference the original transaction where required (RMA/credit application).
- Tax lines/classification consistent with the BU's tax configuration, or left for the
  system to calculate — flag inconsistency.
- If distributions are omitted, AutoAccounting rules exist to derive them.

For each element report present? (Y/N), % populated, invalid/placeholder values, and a
verdict. A file can balance perfectly and still be blocked if the batch source or
transaction type isn't configured, the customer/bill-to won't resolve, the GL date is in a
closed period, or transaction numbers duplicate — say so.
