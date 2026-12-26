# REST guide: receivables

Base: `https://<pod>/fscmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest`.
Payloads follow Oracle's published examples unless noted; the values are samples.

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

`POST receivablesInvoices`

```json
{
  "BusinessUnit": "Example US BU",
  "TransactionSource": "Manual",
  "TransactionType": "Invoice",
  "TransactionDate": "2027-01-15",
  "BillingDate": "2027-01-15",
  "BillToCustomerNumber": "1008",
  "InvoiceCurrencyCode": "USD",
  "PaymentTerms": "30 Net",
  "receivablesInvoiceLines": [{
    "LineNumber": 1,
    "Description": "Consulting",
    "Quantity": 10,
    "UnitSellingPrice": 100
  }]
}
```

- Tax is calculated unless you send `receivablesInvoiceLineTaxLines` under the line.
- For accounting that follows a memo line, send `MemoLine` on the line.
- Read back the invoice status: an incomplete invoice has no balance.

Actions on `receivablesInvoices/{CustomerTransactionId}/action/`: `approve`, `rework`, `createAdjustment`, `splitInstallments`,
`resendInvoiceCopy`.

## Create a credit memo

Oracle publishes no example; this follows the schema, so prove it in a test pod. `POST receivablesCreditMemos`

```json
{
  "BusinessUnit": "Example US BU",
  "TransactionNumber": "CM-1001",
  "TransactionDate": "2027-01-20",
  "TransactionType": "Credit Memo",
  "TransactionSource": "Manual",
  "BillToCustomerNumber": "1008",
  "CreditMemoCurrency": "USD",
  "receivablesCreditMemoLines": [{
    "LineNumber": 1,
    "LineDescription": "Price correction",
    "LineQuantityCredit": -1,
    "UnitSellingPrice": 50
  }]
}
```

Check the sign the pod expects before sending more than one. This makes an on-account credit memo; applying it is a separate step.

## Receipts

`POST standardReceipts`

```json
{
  "ReceiptNumber": "RCPT-1001",
  "ReceiptMethod": "Manual",
  "ReceiptDate": "2027-01-31",
  "BusinessUnit": "Example US BU",
  "CustomerAccountNumber": "1004",
  "Amount": 451.23,
  "Currency": "USD"
}
```

Add `remittanceReferences` (`ReceiptMatchBy`, `ReferenceNumber`, `ReferenceAmount`) to say what it pays; automatic matching uses them.

Actions on `standardReceipts/{StandardReceiptId}/action/`:

| Action | Main fields |
|---|---|
| `applyReceipt` | `appliedPaymentScheduleId`, `amountApplied` |
| `bulkApplyReceipt` | `appliedPaymentScheduleIds` |
| `unapplyReceipt` | `appliedPaymentScheduleId`, `receivableApplicationId` |
| `reverseReceipt` | `reversalCategoryCode`, `reversalReasonCode` |
| `refundReceipt` | `amount`, `paymentMethodCode` |

Some of these also want `calledFrom`. They're recent, so check the pod has them with `/describe`. Older pods apply receipts
through the SOAP receipt service.

## AutoInvoice errors by REST

`GET autoInvoiceInterfaceLines?finder=interfaceLineSearch;BusinessUnit=Example US BU,TransactionBatchSource=Conversion` lists
waiting lines, and `PATCH autoInvoiceInterfaceLines/{InterfaceLineGUID}` corrects one. For the error text use SQL on `RA_INTERFACE_ERRORS_ALL`.

## Customers

Look up only: `customerAccountSitesLOV` for sites, `receivablesCustomerAccountActivities` for balances and history. To create or
change customers use Customer Import (`references/fbdi-guide.md`).
