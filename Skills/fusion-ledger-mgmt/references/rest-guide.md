# REST guide: general ledger

Base: `https://<pod>/fscmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest`.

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

## Read balances (after Oracle's examples)

`ledgerBalances` is read only and **needs a finder**. By account group:

```
GET ledgerBalances?onlyData=true&finder=AccountGroupBalanceFinder;accountGroupName=Example Group,accountName=Building Rent,accountingPeriod=Jan-27,...
```

Oracle's page for the resource lists the finders and every variable each one needs. `ErrorDetail` in the answer explains
an empty balance. For a whole trial balance, use SQL.

## Read rates

```
GET currencyRates?finder=CurrencyRatesFinder;fromCurrency=USD,toCurrency=EUR,userConversionType=Corporate,startDate=2027-01-01,endDate=2027-01-31
```

## Journal batches

```
GET journalBatches?q=BatchName='EX JAN27'&expand=journalHeaders
```

**Reverse a posted batch** (Oracle's example): `PATCH journalBatches/{JeBatchId}`

```json
{
  "ReversalFlag": "Y",
  "ReversalPeriod": "Feb-27",
  "ReversalDate": "2027-02-01",
  "ReversalMethodMeaning": "Change sign"
}
```

`POST journalBatches` exists, but Oracle publishes no example, and its schema asks for internal values (`ChartOfAccountsId`,
`PeriodSetName`, `AccountedPeriodType`, `Status`). To create journals, prefer the load file: it uses names, checks accounts, and
reports errors by line.

`DELETE journalBatches/{JeBatchId}` works on batches not yet posted.

## Check setup before a load

| Question | Resource |
|---|---|
| Is the period open? | `accountingPeriodStatusLOV` |
| Does the source or category exist? | `journalSourcesLOV`, `journalCategoriesLOV` |
| Does the account exist? | `accountCombinationsLOV` |
| Which ledger and chart of accounts? | `ledgersLOV`, `chartOfAccountsLOV` |
| Which rate type? | `currencyConversionTypesLOV` |

## Load

`POST erpintegrations`. The four calls are in `references/fbdi-guide.md`.
