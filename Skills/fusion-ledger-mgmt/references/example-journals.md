# Worked example — GL_INTERFACE FBDI Journal Import (January-2023 detail conversion)

A client provides a GL_INTERFACE FBDI template (.xlsm) — the "Journals Import" sheet, header
on row 3, ~5,089 data rows beginning row 4, 223 columns. Profiling yields:

- **Detection** — Fusion FBDI Journal Import (the 223-column GL_INTERFACE layout is the
  fingerprint). Single ledger (**Corporate Ledger**, `*Ledger ID` blank but Ledger Name
  populated — name-resolution pattern), single period (**Jan-23**), Status `NEW`, Actual
  Flag `A`, Journal Source and Category both **`Conversion`** — a textbook conversion
  fingerprint.
- **Balance proof (the headline)** — entered debits **2,158,377,086.43** = entered credits
  **2,158,377,086.43**, difference **0.00**. Balanced **by currency**: USD
  2,148,938,780.53 / 2,148,938,780.53, GBP 5,403,360.90 / 5,403,360.90, BRL 4,034,945.00 /
  4,034,945.00 — each nets to zero. **Zero** rows with both Dr and Cr, **zero** with
  neither. This journal balances perfectly — the strongest signal of a clean conversion. 🟢
- **COA reverse-engineered** — six populated segments. Segment1 = 16 distinct low-cardinality
  values (`10001`…) → **company / balancing segment**; Segment2 = 345 distinct, leading-zero
  values (`0774802`, `0259100`) → **natural account**; Segment3 = 25 distinct (`000`,`090`,
  `900`…) → **cost center**; Segments 4–6 = single value `00000` → **placeholder/future
  segments**. The leading-zero account values are a real COA pattern that **must be preserved
  as strings** — an integer cast (e.g. by Excel or a careless ETL step) would drop the
  leading zero and break every combination. 🟡 (preserve-as-string cleanup gate.)
- **Currency posture** — predominantly USD with 86 foreign-currency lines (GBP, BRL). Every
  FX line correctly carries a **Currency Conversion Type** and a **rate** (User-type
  conversion), and USD lines correctly carry none — the conditional FX set is satisfied. 🟢
- **Control posture** — `Conversion` source/category, `NEW` status, Actual Flag `A`,
  Jan-23 period. These resolve to load gates: the **`Conversion` source and category must be
  defined** in Fusion, and **Jan-23 must be open or future-enterable** in the Corporate
  Ledger's calendar — both unverifiable from the file alone (request confirmation). ⬜
- **Naming/grouping** — REFERENCE1 carries the batch name, REFERENCE4 the journal-entry name,
  REFERENCE5 the description — a clean batch/journal-naming strategy.
- **Load-readiness verdict** — the file itself is **clean and balanced** (🟢 on structure and
  balance); the open items are configuration-side (🟡/⬜): confirm `Conversion` source/category
  exist, confirm Jan-23 is open, confirm the six-segment combinations resolve to postable
  detail values against the configured COA and pass cross-validation, and preserve leading-
  zero segments through ETL.
- **Gaps / next-data requests** — the **COA segment value-set export** (to confirm the 345
  accounts and 16 companies are enabled, postable detail values); the **Jan-23 trial balance**
  (to reconcile the 2.16 B load); the **daily/User rate set** behind the FX lines; and
  confirmation of the **open conversion period** and the defined **`Conversion`** source and
  category.

This is the depth bar — for a *data* artifact, match it on the balance proof, the COA
reverse-engineering, the load-readiness checklist, and the control-value gates; for a
*transcript*, mine ledger/COA/calendar/currency decisions and the conversion approach.
