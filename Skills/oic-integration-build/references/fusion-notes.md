# Fusion notes

What Fusion does that its documentation doesn't make obvious. For whole subject areas use the matching `fusion-*-mgmt` skill.

## Contents
REST calls · standardReceipts · receivablesInvoices · createApplyReceipt · BI Publisher runReport · Cash-application response contract

## REST calls

- Path: `/fscmRestApi/resources/{version}/...` with `11.13.18.05` as the path value. HCM uses `/hcmRestApi/resources/...`.
- Set `REST-Framework-Version` to `'4'`. It decides the grammar of `q`. Version 4 takes SQL-style filters:
  `Number IN ('1','2') AND ReceiptDate BETWEEN '2026-02-17' AND '2026-02-21'`. Older versions separate conditions with `;`. A 400 on a
  filter that looks right is usually this header.
- When you build `q` with `concat()`, keep the space before `AND`, and double the quotes in values that come from outside.
- Always send `onlyData` and a `limit`, and `fields` when you need few. Check `hasMore`: the list may be cut off.
- Field names in `q`, `fields` and `orderBy` are case-sensitive. Copy them from a real answer.

## standardReceipts

- `Status` is returned but can't be used in `q`; the service answers 500. To find open receipts compare `UnappliedAmount`.
- The currency field is `Currency`, not `CurrencyCode`.
- `remittanceReferences` stays empty without `expand=remittanceReferences`.

## receivablesInvoices

- Search by `TransactionNumber`. `IN (...)` fetches many invoices in one call instead of one call per loop.
- `InvoiceBalanceAmount` of 0 means paid. No `items` means the number doesn't exist.
- The same value has different names: `TransactionNumber` here, `TrxNumber` in the SOAP service; `BillToCustomerNumber` here,
  `CustomerAccountNumber` on receipts.

## createApplyReceipt (StandardReceiptService, SOAP)

The step library has no SOAP adapter, so this needs a hand-made call.

- Required: `ReceiptNumber`, `TrxNumber`, `AmountApplied`, `ApplyDate`, `ApplicationGlDate` (use today, not the payment date).
- Refused: `processControl` and `BusinessUnit`.
- Business errors come back **inside a successful answer**, so a scope's fault handler never sees them. It failed when `Message` has a code, text or
  severity **and** there is no `Value`, or its `AmountApplied` adds up to 0 or less. Messages with an applied amount are warnings.

## BI Publisher runReport (SOAP)

- `reportAbsolutePath` has no `/Shared Folders` in front and ends in `.xdo`.
- `reportBytes` is Base64. Read it with a Stage File (see `manual-components.md`).

## Cash-application response contract (rollup, status vocabulary, exceptions[])

This contract was written for an integration with its logic in JavaScript, so it speaks of JS functions and a skeleton. The codes, matching rule and
`exceptions[]` shape hold however it is built. The step library can't build it as it stands: it needs a request body, SOAP and lists in variables.

### Payment-level rollup precedence

The finalize function computes each payment's `statusCode` from its allocation outcomes. When **at least one** allocation applied, the code is the financial comparison of applied total vs total due: `payment-success` (equal), `payment-less-than-total-due-success` (under), or `payment-more-than-total-due-success` (over). When **no** allocation applied, the payment takes a true failure code with this precedence — never a `*-success`:

```
customer-not-found  >  receipt-not-found  >  payment-apply-failed
```

`customer-not-found` wins if any allocation is `allocation-customer-not-found`; else `receipt-not-found` if any is `allocation-no-receipt-match`; else `payment-apply-failed` (apply faults, invoice-not-found, no-balance, or pending safety-net). Every non-applied allocation is **cleared**: `applied_amount = 0` and `receipt_number = ""`.

- **`totalDue` = sum of resolved invoice balances**, captured at skeleton-build time — NOT the applied sum. A $200 line that applies cleanly against an $847 invoice still yields `payment-less-than-total-due-success` because 200 < 847.
- **`infoFlags` (`payment-header-line-mismatch`)** is computed from the **requested** line amounts captured BEFORE clearing, so it survives the zeroing and still reflects what the remittance asked for. It is independent of the apply outcome and co-occurs with any `statusCode`.

### Allocation status vocabulary the library actually emits

`allocation-applied`, `allocation-no-receipt-match`, `allocation-customer-not-found`, `allocation-invoice-not-found`, `allocation-no-remaining-balance`, `allocation-apply-failed`. Note: **`allocation-skipped` is NOT emitted** — earlier docs referenced it, but the implemented library does not produce it. Don't expect or assert it.

### Matching rule

Match a receipt to a payment on the receipt's **`UnappliedAmount`** (not gross `Amount`) within **±0.005**, same currency, anchor-customer match, and a **±2-day** window around `payment_date`. First (oldest) qualifying receipt wins.

### The uniform exceptions[] contract + scope-per-REST-call fault model

The response carries a single top-level `exceptions[]` array, separate from per-payment/per-allocation status. Wire it from a **scope-per-call fault model**: one outer process scope wrapping the whole flow, plus one scope wrapping **each REST invoke**. Every scope's fault handler emits one entry. The `createApplyReceipt` SOAP invoke is **not** scope-wrapped — its business errors ride inside a 200-level envelope, so the JS library detects them and appends the entry itself.

Every entry shares ONE uniform object shape — all seven keys always present, unused ones empty `""` or `[]`, so the caller never needs a presence check:

```
{ type, errorCode, reason, severity, title, detail, errorDetails[] }
```

`errorDetails[]` elements are likewise uniform: `{ type, instance, title, errorPath, errorCode }`.

Field population by `type`:

- **`GENERIC`** (outer process scope handler): `errorCode`, `reason` filled; `severity`/`title`/`detail` empty; `errorDetails: []`. The catch-all of last resort for anything not caught by a REST scope.
- **`REST`** (per-REST-call scope handler): `errorCode`, `reason`, `title`, `detail`, `errorDetails[]` filled from the Fusion REST error body; `severity` empty.
- **`createApplyReceipt`** (emitted in JS, not a scope handler): `errorCode` = SOAP code, `reason` = SOAP message (+ payment/invoice/receipt context), `severity` = the SOAP `<severity>` element; `title`/`detail` empty; `errorDetails: []`.

**SOAP faults are single-sourced into exceptions[].** The allocation row still reports `statusCode = allocation-apply-failed` so the caller knows the line didn't apply, but its `faultDetail` is left `""` — the diagnostic lives only in the matching `createApplyReceipt` entry, correlated by payment reference + invoice number. Don't keep a second copy on the row.

Accumulate REST/GENERIC entries in a scope string variable (a JSON-stringified array mutated like the skeleton state), then merge into `skeleton.exceptions[]` at finalize before mapping the trigger response. `exceptions[]` is always present — empty `[]` on a clean run.
