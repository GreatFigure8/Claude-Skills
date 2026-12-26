---
name: fusion-payroll-mgmt
description: Create, change, query and convert payroll data in Oracle Fusion Cloud Global Payroll - element entries, assigned payrolls, calculation and tax cards, personal payment methods, bank accounts, costing, opening balances, balance adjustments, flows and run results - across REST APIs (elementEntries, personalPaymentMethods, calculationEntries, payrollRelationships, flowInstances, payslips), HCM Data Loader files (ElementEntry, CalculationCard, PersonalPaymentMethod, InitializeBalanceBatchLine and more) and the PAY_ tables. Use whenever someone loads or changes an earning, deduction, direct deposit or tax card by API or HDL, submits or checks a payroll flow, writes SQL or BIP on elements, run results, balances or costing, or uploads a payroll register, deduction, bank or year-to-date extract to profile it or judge load-readiness. Triggers include element, input value, LDG, pay run, payslip, W-4, garnishment, YTD balance. Not for base salary, time cards, leave, or benefit elections.
---

# Fusion payroll management

Payroll data in three views: **REST** resources, **HDL** files and the `PAY_*` **tables**.
Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Element entries, payment methods, flows, results by REST | `references/rest-guide.md` |
| Build or debug a payroll load file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on payroll | `references/sql-guide.md` |
| Profile a payroll extract, check load-readiness, reconcile | `references/profiling-payroll.md` |
| Lessons from past projects (very little so far) | `references/learnings.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find garnishment                     # search all three layers
python scripts/fusion.py rest elementEntries --writable       # methods, finders, fields you may send
python scripts/fusion.py hdl ElementEntry                     # attributes in Oracle's examples
python scripts/fusion.py table PAY_RUN_RESULTS                # key, or columns matching a word
python scripts/fusion.py check POST elementEntries body.json  # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"elementEntries`, `references/tables/*.jsonl` by `"t":"PAY_`,
`references/hdl/components.jsonl` by `"c":"Element`.

## REST or HDL?

| Situation | Use |
|---|---|
| One worker's entry, payment method, payroll or costing | REST |
| Submit a flow, follow it, read results or payslips | REST `flowPatterns`, `flowInstances`, `personProcessResults` |
| Conversion or mass change of entries, cards, bank accounts | HDL |
| Opening balances | HDL batch, then the *Load Initial Balances* process |
| Elements, balances, payroll definitions | HDL or the setup pages. An element load also runs a process you must check |

## Rules that hold in every layer

1. **Payroll hangs off the payroll relationship,** not the person: person, relationship, assignment, assigned payroll.
   Tax cards and payment methods sit on the relationship.
2. **Everything is inside a legislative data group (LDG).** The same element name can exist in two.
3. **An element has input values.** An entry with no value on the right input value pays nothing, without an error.
4. **Recurring entries run until ended.** Leave the end open on a one-time payment and it pays every period.
5. **Processed periods are history.** A change dated into one triggers retro pay, or needs a rollback or adjustment.
6. **Opening balances go in before the first run.** Afterwards, only balance adjustments work.
7. **Local rules decide tax.** Card names, components and codes differ by country. Follow Oracle's document for the
   country, and leave tax treatment to the payroll team.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`
   (REST) or *View Business Objects* (HDL). A name marked † comes from general Fusion knowledge, not those docs: check it.

## Safety

- **Never move money.** Don't submit or act on a flow that makes payments, sends bank files or posts to the ledger,
  and don't roll back or void one. Prepare it, then hand it to the payroll user.
- **Never ask for, echo or type a full bank account, routing or tax ID number.** Mask to the last four digits. Load
  files that hold them are built from the source by script, kept off shared drives, and deleted after the load.
- Before anything else that writes to a pod, show the request, name the pod and the pay period it affects, and get a yes.
- Pay is sensitive: prefer counts and totals, and put only invented people and amounts in examples.
- Never write credentials into a command or file. SQL here is read-only.
