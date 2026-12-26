# Worked example — multi-company construction trial balance

A client provides a set of TB PDFs, one per company (08, 10, 12, 23, 28, 30, 32,
74, 76, 77, plus references to 01/04). Profiling yields:

- **Detection** — Trial balance, PDF, `GL2000`/`V12-020-2` footers → Sage/Timberline
  -family construction ERP (inferred). The set is *one enterprise*, not ten clients.
- **Segment model — corrected by the COA master.** From the trial balances alone,
  the `NNNN.SS` mask looked like *account.company* (suffix = entity). The COA
  dictionary overturns this: the suffix is a **sub-account/child qualifier** (805
  natural-account roots × 68 suffixes = ~2,312 accounts, hierarchical via control
  accounts, three levels), and **company is a separate dimension** — 34 companies
  all sharing one chart (`01CHART`), with a consolidation grouping code. The true
  model is Company (balancing) + Natural Account/Sub-account (hierarchical) +
  Department/Division (~421 depts with parent rollups and a business-unit field).
  This is the canonical lesson: balances *suggest* structure, the COA master
  *defines* it, and the second artifact corrected the first.
- **Account-type ranges are a conversion gift** — the master publishes sequence
  ranges per type (CA 1000–1599, COS 5000–5999, OE 6000–7999, etc.) with base
  type and a year-end clear flag, mapping almost directly to Fusion account types
  and close config.
- **Scope decision** — many companies and accounts are flagged CLOSED/inactive in
  the master; converting them is a decision, not a default.
- **Operating model** — JV-heavy construction enterprise (Moss & Associates + JVs:
  Moss/Anderson, J Benton/Moss, Moss/Kiewit, Hunt-Moss, Hunt Pendleton, Hunt Yuma),
  each with own bank accounts and branding → multiple legal entities, multi-LE
  ledger strategy, intercompany via `Due To-From Moss` / `Due From Hunt Yuma`.
- **Industry fingerprint** — POC construction accounting (Contr Income, Over/Under
  Adj, over/underbillings, retainage AR/AP, stored materials, `1450.00 Stored
  Materials YE Reclass`) → PPM/Projects interplay, retainage handling,
  project-driven revenue, and year-end reclass behavior at period close.
- **Period-scope trap** — the client delivered two sets of the *same* entities at
  different windows (Period 3→3 single-period vs. Period 1→4 / 1→12 YTD, different
  run dates). Same opening balances and COA; activity totals differ purely by
  window (e.g. company 76 grand-total debit ~16.5M single-period vs. ~75.5M YTD).
  These are two views of one ledger — deduplicate by company number, never union,
  and never read the larger total as real growth.
- **COA completeness** — the wider YTD window exposes accounts the single-period
  pull never showed (`2590.00 Other Accruals`, `8120.01 Other Income`, `7080.00
  Audit And Tax`, and a fuller overhead chart on company 74). Derive the COA from
  the widest window; treat any single-period extract as a lower bound and request
  a full-year pull.
- **Conversion flags** — entities with `Profit/Loss From Unclosed Years` plugs
  (08, 10, 23, 28) carry unclosed prior years that must not convert as opening
  balances; `9998.00 Suspense - AP AR Clearing` and `1005.00 Held Checks` need
  resolution pre-cutover; year-end reclass entries (stored materials) risk
  double-counting in conversion; mixed self-balancing vs. non-zeroing entities.

This is the depth bar for any artifact you profile.
