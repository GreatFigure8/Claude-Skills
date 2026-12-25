# Oracle playbook

Starting points, not facts about the client. Check names and capabilities against current Oracle documentation: Oracle releases quarterly and renames things.

## Cycles, and where each usually hurts

| Cycle | Backbone | Usual trouble |
|---|---|---|
| Invoice to pay | Supplier → Intelligent Document Recognition or supplier portal → Payables (validate, match, hold, approve) → Payments → bank → Cash Management | Holds nobody owns, duplicate suppliers, approval rules copied from the old system |
| Requisition to receipt | Self Service Procurement → Purchasing → Receiving → Receipt Accounting | Accrual never reconciled, price tolerance undecided |
| Order to cash | Order Management → Shipping → Receivables (AutoInvoice) → receipts → Collections | Pricing master, partial shipments, unapplied cash |
| Usage or recurring billing | Usage source → rating → Subscription Management → Receivables → Revenue Management | Who rates, corrections after billing, statement design |
| Cash application | Bank file or lockbox → Receivables receipts → match → apply | One payment for many invoices, missing remittance |
| Asset lifecycle | Payables or Projects → mass additions → Assets → depreciation → GL | Capitalisation threshold, clearing account left open |
| Record to report | Subledgers → Subledger Accounting → General Ledger → consolidation and reconciliation in EPM | Late subledger close, manual journals, account mapping |
| Project to cash | Project Costing → contracts → invoice and revenue → Receivables | Bill and revenue methods, cost arriving late |

## How data should move

| Need | First choice | Watch for |
|---|---|---|
| High-volume load into Fusion | File-based data import (FBDI), run through OIC and the ERP integration service | It is a batch: load, import job, then read the error report back |
| One record, answer now | Fusion REST service | Paging and limits; not for bulk |
| React when something happens in Fusion | Business events to OIC | Not every object raises an event; have a scheduled fallback |
| Bulk extract | BI Cloud Connector (BICC) to Object Storage | Incremental, and deletes need separate handling |
| Small or shaped extract | BI Publisher report through OIC | Size and time limits; not a data pipeline |
| Data already in a lakehouse | Share or query in place | Agree who owns corrections |
| Bank files | Payments and Cash Management formats, by SFTP or bank connection | Bank certification takes weeks; start early |

Integrations need four things on the page or in a decision: a restart point, a duplicate check, a control total, and a named person who sees failures.

Put logic in Fusion configuration first, then OIC for orchestration, then an OCI extension (APEX, database) only for what Fusion does not do. Keep one system of record for each piece of data, and say which.

## Accounting to put on scenes

Defaults. Actual accounts come from the client's Subledger Accounting rules.

| Event | Dr | Cr |
|---|---|---|
| PO receipt, inventory (after inspection or delivery) | Inventory | Receipt accrual |
| Supplier invoice, matched to an accrued receipt | Receipt accrual | Supplier liability |
| Supplier invoice, unmatched | Expense | Supplier liability |
| Supplier payment issued | Supplier liability | Cash clearing |
| Payment clears the bank | Cash clearing | Cash |
| Customer invoice | Receivable | Revenue, or contract liability if not yet earned; tax payable |
| Revenue earned later | Contract liability | Revenue |
| Customer receipt, applied | Cash or remittance | Receivable |
| Customer receipt, no invoice yet | Cash or remittance | Unapplied receipts |
| Credit memo | Revenue | Receivable |
| Returned payment | Receivable | Cash |
| Asset addition | Asset cost | Asset clearing |
| Depreciation | Depreciation expense | Accumulated depreciation |
| Intercompany | Intercompany receivable | Intercompany payable, in the other entity |

Subledger entries reach the ledger through Create Accounting. A sales submission, a match or an approval posts nothing: do not add accounting to a scene just to fill it.

## Decisions that come up nearly every time

1. Which system calculates (rate, price, tax, allocation), and which only records?
2. Where does each master live: customer, supplier, item, account, hierarchy?
3. How are corrections handled after posting or billing?
4. Which manual steps are automated at go-live, and which wait?
5. Which downstream systems are re-pointed at go-live?
6. How much history and which open balances convert?
7. How long is the parallel run, and what is the go/no-go test?
8. What may AI do without a person?
9. Which countries, entities or business units go first?

## Questions a good client will ask

- What happens at month-end, when a file fails, and when the bank rejects something?
- Who approves, and is it a different person from the one who entered it?
- What do we switch off, and when can we stop paying for it?
- What happens to the reports people use today?

If the page cannot answer one of these, it is a decision or an assumption. Write it down.
