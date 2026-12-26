# REST guide: payables and suppliers

Base: `https://<pod>/fscmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest`.
Payloads follow Oracle's published examples; the values are samples.

## Conventions

- **Auth.** OAuth or basic auth over TLS, as a user with the right job role **and** data access to the business unit, ledger, book or
  organization involved. An empty `items` list often means missing access, not missing data.
- **Content type** for create and update: `application/vnd.oracle.adf.resourceitem+json`. For `/action/` calls:
  `application/vnd.oracle.adf.action+json`.
- **Dates** are `YYYY-MM-DD`. Load files use `YYYY/MM/DD`.
- **Query:** `q=Field='value';Other>10`, `fields=`, `expand=`, `onlyData=true`, `limit`, `offset`. Page until `hasMore` is false.
- **IDs in the path** named `{...UniqID}` are hash keys: take them from the record's `self` link. Others are plain numbers.
- **Field casing** varies between bodies (`PascalCase`) and some action bodies (`camelCase`). `fusion.py check` tells you.
- **A timeout isn't a failure.** Read before retrying, or you may create a duplicate.

## Create an invoice

`POST invoices`

```json
{
  "InvoiceNumber": "EX-1001",
  "InvoiceCurrency": "USD",
  "InvoiceAmount": 110.00,
  "InvoiceDate": "2027-01-15",
  "BusinessUnit": "Example US BU",
  "Supplier": "Example Supplies Ltd",
  "SupplierSite": "MAIN",
  "InvoiceGroup": "15JAN2027",
  "Description": "Office supplies",
  "invoiceLines": [{
    "LineNumber": 1,
    "LineType": "Item",
    "LineAmount": 110.00,
    "DistributionCombination": "101-10-6100-000-0000-000"
  }]
}
```

- The schema also marks `AccountingDate`, `PaymentCurrency`, `PaymentMethodCode` and `TermsDate` as required, yet Oracle's
  example omits them: they default from the supplier site and the date. Send them if the pod asks.
- To match a purchase order, put `PurchaseOrderNumber`, `PurchaseOrderLineNumber` and
  `PurchaseOrderScheduleLineNumber` on the line, and leave the account out.
- `attachments` and `invoiceInstallments` nest the same way.
- Check first that the number isn't already there: `GET invoices?q=InvoiceNumber='EX-1001'&fields=InvoiceId,Supplier`.

## Act on an invoice

Collection actions identify the invoice by name, not by ID. `POST invoices/action/<name>`:

| Action | Body |
|---|---|
| `validateInvoice` | `{"InvoiceNumber": "EX-1001", "BusinessUnit": "Example US BU", "Supplier": "Example Supplies Ltd", "ProcessAction": "Validate"}` |
| `calculateTax`, `generateDistributions`, `cancelInvoice` | the same without `ProcessAction` |
| `cancelLine`, `reverseDistributions` | plus `LineNumber`, and `DistributionLineNumber` for the second |
| `applyPrepayments`, `unapplyPrepayments` | see `fusion.py rest invoices/action/applyPrepayments` |

The answer is a sentence in `result`. Read the invoice back to see its real status and holds.

- **Hold:** `POST invoiceHolds` with `{"InvoiceNumber": "EX-1001", "HoldName": "Amount"}`. Release by `PATCH`.
- **Change:** `PATCH invoices/{id}`, for example `{"PayGroup": "Netting Invoices"}`. Validated or paid invoices refuse many changes.

## Stage and import

`payablesInterfaceInvoices` writes to the interface tables. Then call its `submitImportInvoices` action, and read problems
with `interfaceRejections` on the header and `interfaceLineRejections` on the line. This is the way to see rejections by REST.

## Payments

`payablesPayments` records a manual or quick payment, `payablesPaymentRuns` starts a run, and `paymentProcessRequests` has
actions to review, remove documents from, resume or terminate one. **Reading is fine. Leave creating and resuming to the user.**

## Suppliers

`POST suppliers`

```json
{
  "Supplier": "Example Supplies Ltd",
  "TaxOrganizationType": "Corporation",
  "SupplierType": "Services",
  "BusinessRelationship": "Prospective",
  "TaxpayerCountry": "United States"
}
```

1. Search by name and tax ID first. Fusion refuses a second supplier with the same name.
2. Then, in order: `suppliers/{SupplierId}/child/addresses`, `.../child/sites`, the site's `assignments`, `.../child/contacts`.
3. `Prospective` suppliers can't be paid. Moving to spend authorized goes through `submitSpendAuthorizationRequest`.
4. A site needs `ProcurementBU`, `SupplierAddressName` and its purposes, such as `SitePurposePayFlag`.

`externalBankAccounts` takes the account, with owners in `accountOwners`. Read the safety note in `SKILL.md` first.
