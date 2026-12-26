---
name: fusion-assets-mgmt
description: Load, change, query and convert fixed assets in Oracle Fusion Cloud Assets - additions, books, categories, depreciation, transfers, adjustments, retirements and physical inventory - across FBDI load files (FA_MASS_ADDITIONS, FA_MASSADD_DISTRIBUTIONS, mass adjustments, retirements, transfers), the REST resources that exist (book and category lookups, leaseAssets, erpintegrations to submit loads) and the FA_ tables. Use whenever someone builds or debugs a Mass Additions file, clears posting errors, writes SQL or BIP on cost, net book value, depreciation or asset assignments, asks which table or interface column holds an asset field, or uploads an asset register or depreciation schedule to profile it, prove cost less reserve equals net book value, or judge load-readiness. Triggers include asset conversion, tax book, date placed in service, life in months, CIP, asset category. Not for lease accounting, maintenance assets, project costing, or supplier invoices.
---

# Fusion assets management

An asset has one identity and a separate financial life in each **book**. Loading is by **FBDI**; reading is by **SQL**. REST has
lookups and lease assets, and it can submit the load, but **no resource creates a fixed asset**.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / load file / REST resource holds X | `references/crosswalk.md` |
| Build or debug additions, adjustments, retirements, transfers | `references/fbdi-guide.md` |
| Look up books and categories, or submit a load by REST | `references/rest-guide.md` |
| Write SQL or a BIP data model; tie out a load | `references/sql-guide.md` |
| Profile a client's asset register | `references/profiling-assets.md` |
| Check asset data for load-readiness | `references/validation-assets.md` |
| Lessons from past projects: registers, books, CIP | `references/learnings.md` |
| See the depth expected of a profile | `references/example-assets.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find reserve                   # search REST, tables and load files
python scripts/fusion.py fbdi FA_MASS_ADDITIONS         # CSV columns in file order, template, process
python scripts/fusion.py table FA_BOOKS life            # key, or columns matching a word
python scripts/fusion.py rest fixedAssetBooksLOV        # fields and finders
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/fbdi/files.jsonl` by `"t":"FA_`, `references/tables/*.jsonl` by `"t":"FA_`.

## Rules that hold in every layer

1. **One row per asset per book.** Corporate and tax books differ in cost, life and reserve.
2. **Cost less reserve equals net book value,** per asset, before you load. Reserve never exceeds cost less salvage.
3. **Category drives the defaults:** accounts, method, life, convention. It must be set up in that book first.
4. **Life is in months.** Five years is 60.
5. **A mid-life conversion needs the reserve,** and year-to-date depreciation if it lands inside a fiscal year.
6. **Assignments add up:** the units across an asset's distributions equal its units.
7. **Construction in progress isn't depreciated.** Keep it apart from assets in service.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them.

## Safety

- Before anything that writes to a pod, show the file or request, name the pod and **book**, and get a yes. Rehearse in a test pod:
  posted additions are corrected with adjustments and retirements, not by deleting a file.
- Running depreciation or closing a period is the user's act. Closing can't be undone.
- Never write credentials into a command or file. SQL here is read-only.
