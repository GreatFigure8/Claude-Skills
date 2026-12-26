---
name: fusion-ledger-mgmt
description: Load, post, reverse, query and convert general-ledger data in Oracle Fusion Cloud Financials - journals, balances, budgets, daily rates, account combinations, chart-of-accounts values and hierarchies - across REST APIs (journalBatches, ledgerBalances, currencyRates, erpintegrations, account lookups), FBDI load files (GL_INTERFACE, GL_BUDGET_INTERFACE, segment values, cross-validation rules) and the GL_, XLA_ and FND value set tables. Use whenever someone builds or debugs one of those calls or files, clears Journal Import errors, writes SQL or BIP on balances, journals or subledger accounting, asks which table, column or resource holds a ledger field, or uploads a trial balance, journal, chart of accounts or any finance master, balance or configuration extract to profile it. Triggers include opening balances, COA mapping, drilldown, period status, suspense, intercompany. Not for designing a new chart of accounts, or loading supplier or customer invoices or fixed assets.
---

# Fusion ledger management

Journals and balances in three views: **REST** resources, **FBDI** load files, and **tables**. Work out which one the task needs,
then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / load file / REST resource holds X | `references/crosswalk.md` |
| Read balances, rates and journals; reverse or change a batch by REST | `references/rest-guide.md` |
| Build or debug a journal, budget, rate, account or segment value load | `references/fbdi-guide.md` |
| Write SQL or a BIP data model; go from journal to subledger | `references/sql-guide.md` |
| Profile a client's trial balance or journal extract | `references/profiling-journals.md` |
| Check journals for load-readiness | `references/validation-journals.md` |
| Profile any other finance extract: chart of accounts, master data, setup, mixed bundles | `references/profiling-finance-data.md` |
| Lessons from past projects: opening balances, mappings, Dynamics AX, Great Plains | `references/learnings.md` |
| See the depth expected | `references/example-journals.md`, `references/example-finance-data.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find reversal                  # search REST, tables and load files
python scripts/fusion.py rest journalBatches --writable # methods, finders, fields you may send
python scripts/fusion.py fbdi GL_INTERFACE              # CSV columns in file order, template, process
python scripts/fusion.py table GL_BALANCES beq          # key, or columns matching a word
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"`, `references/fbdi/files.jsonl` by `"t":"GL_`,
`references/tables/*.jsonl` by `"t":"GL_`.

## REST or FBDI?

| Situation | Use |
|---|---|
| Creating journals, from one to a million lines | FBDI `GL_INTERFACE`, which REST can submit |
| Balances for an account or account group | REST `ledgerBalances`, or SQL for volume |
| Reverse a posted batch, or change its approval or completion | REST `journalBatches` |
| Daily rates | FBDI to load, REST `currencyRates` to read |
| Account combinations, segment values, hierarchies, cross-validation rules | FBDI |

## Rules that hold in every layer

1. **Debits equal credits,** by ledger, period, currency **and balancing segment**. Prove it before anything else.
2. **There's no balance import.** Opening balances are journals.
3. **Imported isn't posted.** Balances move only at posting.
4. **The account must exist or be allowed to be created,** be enabled, be postable and pass cross-validation.
5. **The period must be open** in that ledger, and the accounting date must fall inside it.
6. **Source and category must exist in the pod,** spelled the same.
7. **Fusion's own subledgers post their own journals.** Converting an open item and its ledger balance counts it twice unless one
   side is planned out.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`.

## Safety

- Before anything that writes to a pod, show the file or request, name the pod **and ledger**, show the control totals, and get a yes.
- Posting, and opening or closing periods, is the user's act. A posted journal is never deleted, only reversed.
- `DELETE journalBatches` removes an unposted batch with all its journals. Export it first.
- Never write credentials into a command or file. SQL here is read-only.
