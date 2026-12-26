# REST guide: salaries

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Oracle publishes the fields for `salaries` but **no request
example**, so the bodies below follow the schema. Prove one in a test pod before relying on it.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- `{SalaryId}` in the path is the plain number.
- **Dates are fields, not a header:** `DateFrom` and `DateTo`, `YYYY-MM-DD`. The `Effective-Of` header isn't used here.
- Page with `limit` and `offset` until `hasMore` is false. An empty list can mean no access to that person's pay.

## Read

```
GET salaries?finder=findByAssignmentIdAndDate;AssignmentId=300100001,EffectiveDate=2027-01-31&onlyData=true
GET salaries?finder=findByAssignmentId;AssignmentId=300100001&expand=salaryComponents
GET salaryBasisLov?finder=findByLegalEmployerName;LegalEmployerName=Example Corp US,EffectiveDate=2027-01-31
```

Get `AssignmentId` from the worker's assignment. `salaryBasisLov` returns the type, frequency, annualization factor and
grade rate: read it before choosing an amount.

## Add a salary

`POST salaries`

```json
{
  "AssignmentId": 300100001,
  "SalaryBasisId": 300100050,
  "DateFrom": "2027-04-01",
  "SalaryAmount": 62000,
  "ActionId": 300100070,
  "MultipleComponents": "N"
}
```

The schema also marks `DateTo` as required; leave it off first, and send `4712-12-31` if the pod asks. Look
`ActionId` up in `actionsLOV` and the reason in `actionReasonsLOV`.

With reason components, send `MultipleComponents` as `Y` and a `salaryComponents` array:
`python scripts/fusion.py rest salaries/salaryComponents --writable`.

## Correct or remove

- `PATCH salaries/{SalaryId}` rewrites that row. For a raise, add a new row instead, or the history is lost.
- `DELETE salaries/{SalaryId}` removes a row. Export it first, and check which row then becomes current.

## Before and after

1. Read the current salary and basis. Show old amount, new amount and percent change, and get a yes.
2. `python scripts/fusion.py check POST salaries body.json`
3. Send, then read back by assignment and date. Compare `AnnualSalary` with what was agreed.
4. A timeout isn't a failure. Read before retrying, or you may add a second row.

`salaries/action/...` entries serve Oracle's own pages (offers, caches, validation). Don't build on them.
