---
name: fusion-receivables-mgmt
description: Create, apply, credit, query and convert customer invoices, credit memos, receipts and customers in Oracle Fusion Cloud Receivables, across REST APIs (receivablesInvoices, receivablesCreditMemos, standardReceipts, autoInvoiceInterfaceLines), FBDI load files (AutoInvoice RA_INTERFACE_LINES_ALL, lockbox receipts, Customer Import HZ_IMP and RA_CUSTOMER_PROFILES) and the RA_, AR_ and HZ_ tables. Use whenever someone builds or debugs one of those calls or files, clears AutoInvoice errors, writes SQL or BIP on invoices, open balances, receipts, aging or customers, asks which table, interface column or resource holds a field, or uploads an open-AR, invoice, receipt or customer-master extract to profile it, tie it out or judge load-readiness. Triggers include customer import, bill-to site, transaction type, batch source, memo line, unapplied cash. Not for supplier invoices, sales orders, revenue contracts, or general-ledger journals.
---

# Fusion receivables management

Customers, what they owe, and what they paid, in three views: **REST** resources, **FBDI** load files, and **tables**. Work out
which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / load file / REST resource holds X | `references/crosswalk.md` |
| Create an invoice, credit memo or receipt; apply or reverse a receipt | `references/rest-guide.md` |
| Build or debug AutoInvoice, lockbox or Customer Import | `references/fbdi-guide.md` |
| Write SQL or a BIP data model; tie out a load | `references/sql-guide.md` |
| Profile a client's open-AR or invoice extract | `references/profiling-transactions.md` |
| Check transactions for load-readiness | `references/validation-transactions.md` |
| Lessons from past projects: customer import, Dynamics AX, SQL traps | `references/learnings.md` |
| See the depth expected of a profile | `references/example-transactions.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find memo line                          # search REST, tables and load files
python scripts/fusion.py rest receivablesInvoices --writable     # methods, finders, fields you may send
python scripts/fusion.py fbdi RA_INTERFACE_LINES_ALL             # CSV columns in file order, template, process
python scripts/fusion.py table AR_PAYMENT_SCHEDULES_ALL amount   # key, or columns matching a word
python scripts/fusion.py check POST standardReceipts body.json   # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"receivables`, `references/fbdi/files.jsonl` by `"t":"RA_`,
`references/tables/*.jsonl` by `"t":"RA_`.

## REST or FBDI?

| Situation | Use |
|---|---|
| One invoice, credit memo or receipt that needs an answer now | REST |
| Billing feeds and conversion of open invoices | AutoInvoice FBDI |
| Bank files, or many receipts | Lockbox FBDI |
| Creating or updating customers | Customer Import FBDI. **The Financials REST set has no customer-create resource** |
| Apply, unapply, reverse a receipt | REST actions on `standardReceipts` |

## Rules that hold in every layer

1. **Party, account, account site, site use, profile, then transactions.** An invoice needs an active bill-to.
2. **Setup is matched by name:** transaction type, batch source, terms, memo line, receipt method. Copy the exact text
   from the pod.
3. **Open balance is on the payment schedule,** not on the invoice header or lines.
4. **An incomplete transaction has no payment schedule** and shows in no balance.
5. **Lines and distributions link through the line transaction flexfield.** Its context and attributes must match exactly.
6. **Original amount or open amount?** Settle that before converting partly paid invoices.
7. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`.

## Safety

- Before anything that writes to a pod, show the request, name the pod, and get a yes. **Refunds and receipt reversals move
  money or undo it: leave sending those to the user.**
- Customer contacts, tax IDs and bank details are personal or sensitive. Mask them, and use invented ones in examples.
- Never write credentials into a command or file. SQL here is read-only.
