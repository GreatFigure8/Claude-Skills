# REST guide: fixed assets

Base: `https://<pod>/fscmRestApi/resources/11.13.18.05/`. **No REST resource creates, changes or retires a fixed asset.** What
exists:

| Resource | Use |
|---|---|
| `fixedAssetBooksLOV` | Books: `BookTypeCode`, `BookClass`, `CurrencyCode`, `DateIneffective` |
| `fixedAssetCategoriesLOV` | Categories and whether they're enabled |
| `accountCombinationsLOV` | Check that an account exists |
| `erpintegrations` | Upload an FBDI file, submit the process, read its output |
| `leaseAssets` | Assets on a lease. A different product; see its fields with `fusion.py rest leaseAssets` |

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

## Check setup before building a file

```
GET fixedAssetBooksLOV?onlyData=true&limit=100
GET fixedAssetCategoriesLOV?q=EnabledFlag='Y'&onlyData=true&limit=500
```

Compare the book and category values with the extract, one by one. That the category exists doesn't prove it's set up in the
book: check `FA_CATEGORY_BOOKS` with SQL.

## Load

`POST erpintegrations`. The four calls are in `references/fbdi-guide.md`.

## Read asset data

There's no resource for cost, depreciation or assignments. Use a BIP report on the queries in `references/sql-guide.md`; a
report can itself be run through a web service when another system needs the data.
