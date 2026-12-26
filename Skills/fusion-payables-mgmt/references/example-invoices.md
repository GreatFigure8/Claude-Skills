# Worked example — Payables Invoice Import FBDI (open-liability conversion)

A client provides a Payables Invoice Import FBDI workbook — `AP_INVOICES_INTERFACE`
headers and `AP_INVOICE_LINES_INTERFACE` lines, header band above a couple of title rows,
data below. Profiling yields:

- **Detection** — Fusion FBDI Payables Invoice Import (the two-rowset header+lines layout
  is the fingerprint). Lines join to headers on `INVOICE_ID`; `Source = Conversion`;
  predominantly Standard, unmatched invoices booked to a single conversion clearing
  liability account — a textbook open-liability conversion fingerprint. Single primary BU,
  USD-dominant with a minority of FX invoices.
- **Header-to-line proof (the headline)** — group lines by `INVOICE_ID`, sum
  `AMOUNT`, compare to header `INVOICE_AMOUNT`: the count of invoices that tie to the
  penny vs. those that don't, the number of orphan lines (lines with no matching header),
  and headers with no lines. A clean file ties 100% with zero orphans — the strongest
  signal of a clean conversion. 🟢 / 🔴 driven by the actual arithmetic.
- **Supplier/terms/distribution model** — distinct suppliers and sites referenced; a small
  share of suppliers typically carrying most of the open liability (the segmentation that
  drives intake/portal strategy later); the distinct payment terms referenced (each must
  exist); and the distribution coding — for a pure open-liability conversion usually a
  single clearing account, with leading-zero segments that **must be preserved as
  strings** (an integer cast breaks the combination). 🟡 on the preserve-as-string and
  resolve-supplier-site gates.
- **Control posture** — `Conversion` source, Standard invoice type, unmatched, BU and
  liability account populated. These resolve to load gates: the **`Conversion` source and
  the referenced payment terms must be defined**, the **BU must be Payables-enabled with an
  open period**, and **every supplier/site must resolve** — unverifiable from the file
  alone (request the supplier master). ⬜
- **Load-readiness verdict** — structure and header-to-line clean (🟢) if the arithmetic
  ties; open items are configuration/resolution-side (🟡/⬜): confirm the source, terms,
  and BU exist; confirm suppliers/sites resolve; confirm no duplicate invoice numbers per
  supplier; confirm distribution and liability combinations are postable; preserve leading-
  zero segments through ETL.
- **Gaps / next-data requests** — the **supplier master** (TINs, sites, terms) to confirm
  every invoice's supplier/site resolves and to size dedupe/1099; the **AP open-item/aging
  extract** to reconcile the converted open liability; the **payment-terms list**; the
  **FX rate set**; and confirmation of the **open period** and defined **`Conversion`**
  source.

This is the depth bar — for a *data* artifact, match it on the header-to-line proof, the
supplier/terms/distribution reverse-engineering, the load-readiness checklist, and the
control-value/resolution gates; for a *transcript*, mine the P2P operating model and
scope decisions.
