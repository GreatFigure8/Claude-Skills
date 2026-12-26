# Worked example — AutoInvoice FBDI (open-receivables conversion)

A client provides an AutoInvoice FBDI workbook — `RA_INTERFACE_LINES_ALL` lines with an
optional `RA_INTERFACE_DISTRIBUTIONS_ALL` rowset, header band above a couple of title
rows, data below. Profiling yields:

- **Detection** — Fusion AutoInvoice FBDI (the `RA_INTERFACE_LINES_ALL` layout is the
  fingerprint). Lines group into transactions on the batch source + transaction type +
  `TRX_NUMBER`; a conversion batch source; predominantly Invoice-type transactions with
  the offset to a conversion revenue/clearing account — a textbook open-receivables
  conversion fingerprint. Single primary BU, currency-dominant with a minority of FX.
- **Balance / grouping proof (the headline)** — if explicit distributions are present,
  each line's Rec/Rev/Tax/Freight balance to the line and the Receivable equals the
  transaction total: report the count that ties to the penny vs. not, plus lines that fail
  to group (missing source/type/trx number) and transactions with inconsistent header
  attributes across their lines. If distributions are derived, state that balancing
  depends on **AutoAccounting** existing and prove line totals roll up correctly. A clean
  file ties 100% and groups cleanly. 🟢 / 🔴 driven by the actual arithmetic.
- **Customer/type/distribution model** — distinct customers and bill-to/ship-to sites
  referenced; a small share of customers typically carrying most of the open receivable
  (the segmentation that informs billing/collections design later); the distinct
  transaction types and batch source (each must exist with the right grouping options);
  and the distribution coding — for a pure open-receivables conversion usually a single
  conversion revenue account, with leading-zero segments that **must be preserved as
  strings**. 🟡 on the preserve-as-string and resolve-customer-site gates.
- **Control posture** — conversion batch source, Invoice transaction type, BU and
  distribution accounts populated. These resolve to load gates: the **batch source and
  transaction types must be defined** with grouping/derivation options matching the data,
  the **BU must be Receivables-enabled with an open period**, **every customer/bill-to must
  resolve**, and (if distributions are omitted) **AutoAccounting must exist** — unverifiable
  from the file alone (request the customer master and the source/type config). ⬜
- **Load-readiness verdict** — structure and balance/grouping clean (🟢) if the arithmetic
  ties and lines group; open items are configuration/resolution-side (🟡/⬜): confirm the
  batch source, types, terms, and BU exist; confirm customers/sites resolve; confirm no
  duplicate transaction numbers within the source; confirm distribution combinations are
  postable; preserve leading-zero segments through ETL.
- **Gaps / next-data requests** — the **customer master** (sites, uses, terms, profile
  classes) to confirm every line's customer/bill-to resolves and to size dedupe; the **AR
  open-item/aging extract** to reconcile the converted open receivable; the **payment-terms
  list**; the **batch-source/transaction-type configuration** (and AutoAccounting rules if
  distributions are derived); the **FX rate set**; and confirmation of the **open period**.

This is the depth bar — for a *data* artifact, match it on the balance/grouping proof, the
customer/transaction-type/distribution reverse-engineering, the load-readiness checklist,
and the control-value/resolution gates; for a *transcript*, mine the O2C operating model and
scope decisions.
