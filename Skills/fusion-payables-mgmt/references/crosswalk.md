# Crosswalk: business object, load file, table, REST resource

| Object | FBDI interface table | Main tables | REST |
|---|---|---|---|
| Invoice header | `AP_INVOICES_INTERFACE` | `AP_INVOICES_ALL` | `invoices` |
| Invoice line | `AP_INVOICE_LINES_INTERFACE` | `AP_INVOICE_LINES_ALL` | `invoices/invoiceLines` |
| Distribution | on the line: `DIST_CODE_CONCATENATED` or a distribution set | `AP_INVOICE_DISTRIBUTIONS_ALL` | `invoices/invoiceLines/invoiceDistributions` |
| Installment, due date | built from terms | `AP_PAYMENT_SCHEDULES_ALL` | `invoices/invoiceInstallments` |
| Hold | none | `AP_HOLDS_ALL` | `invoiceHolds` |
| Staged invoice and its rejections | the two interface tables | `AP_INTERFACE_REJECTIONS` | `payablesInterfaceInvoices`, action `interfaceRejections` |
| Payment request (refunds and the like) | `AP_PAYMENT_REQUESTS_INT` | `AP_INVOICES_ALL` | none here |
| Payment | none | `AP_CHECKS_ALL`, `AP_INVOICE_PAYMENTS_ALL` | `payablesPayments` |
| Payment run | none | see the pod | `payablesPaymentRuns`, `paymentProcessRequests` |
| Payment terms | none | `AP_TERMS_B`, `AP_TERMS_TL`, `AP_TERMS_LINES` | `payablesPaymentTerms`, read only |
| Supplier | `POZ_SUPPLIERS_INT` | `POZ_SUPPLIERS`; the name is in `HZ_PARTIES` | `suppliers` |
| Supplier address | `POZ_SUP_ADDRESSES_INT` | `HZ_PARTY_SITES`, `HZ_LOCATIONS` | `suppliers/addresses` |
| Supplier site | `POZ_SUPPLIER_SITES_INT` | `POZ_SUPPLIER_SITES_ALL_M` | `suppliers/sites` |
| Site assignment to a business unit | `POZ_SITE_ASSIGNMENTS_INT` | `POZ_SITE_ASSIGNMENTS_ALL_M` | `suppliers/sites/assignments` |
| Supplier contact | `POZ_SUP_CONTACTS_INT` | `POZ_SUPPLIER_CONTACTS` | `suppliers/contacts` |
| Supplier load errors | - | `POZ_SUPPLIER_INT_REJECTIONS` | none |
| Bank account | `IBY_TEMP_EXT_PAYEES`, `IBY_TEMP_EXT_BANK_ACCTS`, `IBY_TEMP_PMT_INSTR_USES` | `IBY_EXTERNAL_PAYEES_ALL`, `IBY_EXT_BANK_ACCOUNTS`, `IBY_PMT_INSTR_USES_ALL` | `externalBankAccounts`, `paymentsExternalPayees` |
| Tax registration | on the supplier file | `ZX_PARTY_TAX_PROFILE` | see `suppliers` |

## Names that differ between layers

| Meaning | Load file | Table | REST |
|---|---|---|---|
| Business unit | `OPERATING_UNIT` (its name) | `ORG_ID` | `BusinessUnit` |
| Supplier | `VENDOR_NAME`, `VENDOR_NUM` | `VENDOR_ID`; number is `POZ_SUPPLIERS.SEGMENT1` | `Supplier`, `SupplierNumber` |
| Site | `VENDOR_SITE_CODE` | `VENDOR_SITE_ID` | `SupplierSite` |
| Accounting date | `GL_DATE` | `GL_DATE` | `AccountingDate` |
| Import batch | `GROUP_ID` | none | `InvoiceGroup` |
| Header to line link | `INVOICE_ID`, a number you make up for the file | the real `INVOICE_ID` | nesting |
| Account | `DIST_CODE_CONCATENATED` | `DIST_CODE_COMBINATION_ID` | `DistributionCombination` |
