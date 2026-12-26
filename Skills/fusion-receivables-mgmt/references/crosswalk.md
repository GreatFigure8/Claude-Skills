# Crosswalk: business object, load file, table, REST resource

## Transactions and receipts

| Object | FBDI interface table | Main tables | REST |
|---|---|---|---|
| Invoice, debit memo | `RA_INTERFACE_LINES_ALL` | `RA_CUSTOMER_TRX_ALL` | `receivablesInvoices` |
| Invoice line, tax line | the same, by `LINE_TYPE` | `RA_CUSTOMER_TRX_LINES_ALL` | `receivablesInvoices/receivablesInvoiceLines` |
| Accounting distribution | `RA_INTERFACE_DISTRIBUTIONS_ALL` | `RA_CUST_TRX_LINE_GL_DIST_ALL` | `receivablesInvoices/receivablesInvoiceDistributions` |
| Sales credit | `RA_INTERFACE_SALESCREDITS_ALL` | see the pod | none here |
| Credit memo | `RA_INTERFACE_LINES_ALL` with a credit memo type | `RA_CUSTOMER_TRX_ALL` | `receivablesCreditMemos` |
| Open balance, due date | built by the import | `AR_PAYMENT_SCHEDULES_ALL` | `receivablesInvoices/receivablesInvoiceInstallments` |
| Interface errors | - | `RA_INTERFACE_ERRORS_ALL` | `autoInvoiceInterfaceLines` (read and correct lines) |
| Adjustment | none | `AR_ADJUSTMENTS_ALL` | `receivablesAdjustments` (read); action `createAdjustment` on the invoice |
| Receipt | `AR_PAYMENTS_INTERFACE_ALL` | `AR_CASH_RECEIPTS_ALL`, `AR_CASH_RECEIPT_HISTORY_ALL` | `standardReceipts` |
| Application of a receipt | in the lockbox file | `AR_RECEIVABLE_APPLICATIONS_ALL` | actions on `standardReceipts` |
| Transaction type, source | setup | `RA_CUST_TRX_TYPES_ALL`, `RA_BATCH_SOURCES_ALL` | none here |
| Memo line, terms | setup | `AR_MEMO_LINES_ALL_B`, `RA_TERMS_B`, `RA_TERMS_TL` | `paymentTermsLOV` |

## Customers

| Object | FBDI interface table | Main tables |
|---|---|---|
| Party: organization or person | `HZ_IMP_PARTIES_T` | `HZ_PARTIES`, `HZ_ORGANIZATION_PROFILES` |
| Address | `HZ_IMP_LOCATIONS_T` | `HZ_LOCATIONS` |
| Party site and its use | `HZ_IMP_PARTYSITES_T`, `HZ_IMP_PARTYSITEUSES_T` | `HZ_PARTY_SITES`, `HZ_PARTY_SITE_USES` |
| Customer account | `HZ_IMP_ACCOUNTS_T` | `HZ_CUST_ACCOUNTS` |
| Account site | `HZ_IMP_ACCTSITES_T` | `HZ_CUST_ACCT_SITES_ALL` |
| Bill-to, ship-to | `HZ_IMP_ACCTSITEUSES_T` | `HZ_CUST_SITE_USES_ALL` |
| Profile: terms, credit, collector | `RA_CUSTOMER_PROFILES_INT_ALL` | `HZ_CUSTOMER_PROFILES_F`, `HZ_CUST_PROFILE_AMTS_F` |
| Contact, role | `HZ_IMP_CONTACTS_T`, `HZ_IMP_RELSHIPS_T`, `HZ_IMP_ACCTCONTACTS_T` | `HZ_RELATIONSHIPS`, `HZ_CUST_ACCOUNT_ROLES` |
| Phone, email | `HZ_IMP_CONTACTPTS_T` | `HZ_CONTACT_POINTS` |
| Bank account, receipt method | `RA_CUSTOMER_BANKS_INT_ALL`, `RA_CUST_PAY_METHOD_INT_ALL` | payments tables |
| Legacy key | `ORIG_SYSTEM` and reference columns on each file | `HZ_ORIG_SYS_REFERENCES` |

There's no REST create for these in the Financials set. `receivablesCustomerAccountActivities` and its site twin read balances and
have actions for contacts, collections notes and the profile. `AR_UPD_CUSTOMERS` and its sisters (Upload Customers) are a
simpler, spreadsheet-style update route.

## Names that differ between layers

| Meaning | AutoInvoice file | Table | REST |
|---|---|---|---|
| Business unit | `ORG_ID` (the ID) | `ORG_ID` | `BusinessUnit` (the name) |
| Bill-to customer | `BILL_CUSTOMER_ACCOUNT_NUMBER`, or `ORIG_SYSTEM_BILL_CUSTOMER_REF` | `BILL_TO_CUSTOMER_ID` | `BillToCustomerNumber` |
| Bill-to site | `BILL_CUSTOMER_SITE_NUMBER`, or `ORIG_SYSTEM_BILL_ADDRESS_REF` | `BILL_TO_SITE_USE_ID` | `BillToSite` |
| Transaction type | `CUST_TRX_TYPE_NAME` | `CUST_TRX_TYPE_SEQ_ID` | `TransactionType` |
| Source | `BATCH_SOURCE_NAME` | `BATCH_SOURCE_SEQ_ID` | `TransactionSource` |
| Accounting date | `GL_DATE` | `RA_CUST_TRX_LINE_GL_DIST_ALL.GL_DATE` | `AccountingDate` |
