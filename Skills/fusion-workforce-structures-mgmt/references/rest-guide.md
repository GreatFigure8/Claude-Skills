# REST guide: workforce structures

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Everything here is **GET only except `locationsV2`**.
Look fields up with `scripts/fusion.py rest <resource>`.

## Conventions

- Header `REST-Framework-Version: 4` is what Oracle's examples use. Content type for writes:
  `application/vnd.oracle.adf.resourceitem+json`.
- OAuth or basic auth over TLS. An empty `items` list can mean no data access rather than no data.
- `onlyData=true` drops the links; `fields=` trims columns; page with `limit` and `offset` until `hasMore` is false.
- To read as of a date use `?effectiveDate=YYYY-MM-DD`. Without it you get today, so future-dated rows look missing.
- `{...UniqID}` in a path is a hash key. Take it from the record's `self` link; never build one.

## Read

```
GET jobs?q=JobCode='ANALYST'&onlyData=true
GET grades?finder=findByGradeId;GradeId=300100001&expand=steps
GET gradeRates?finder=findByGrade;pGradeCode=G7,pGradeSetCode=COMMON&expand=rateValues
GET positions?finder=findByPositionId;PositionId=300100002&expand=validGrades
GET organizations?q=ClassificationCode='DEPARTMENT'&fields=OrganizationId,Name,Status
```

The main resources return IDs, not names: `positions` gives `JobId`, `DepartmentId`, `LocationId`. Resolve them with the
matching resource, or use SQL, which can join. The `...Lov` resources (`jobsLovV2`, `positionsLovV2`, `departmentsLovV2`,
`locationsLovV2`, `gradesLov`) suit pickers and quick code checks.

## Create a location (after Oracle's example)

`POST locationsV2`, header `Effective-Of: RangeStartDate=2027-01-01`

```json
{
  "LocationCode": "EX_100",
  "LocationName": "Example Office",
  "ActiveStatus": "A",
  "SetCode": "COMMON",
  "addresses": [{
    "AddressUsageType": "MAIN",
    "AddressLine1": "1 Example Street",
    "TownOrCity": "Springfield",
    "Region2": "IL",
    "Country": "US",
    "PostalCode": "62701"
  }]
}
```

## Change a location

| Goal | Header on `PATCH locationsV2/{id}` |
|---|---|
| New dated row, history kept | `Effective-Of: RangeStartDate=2027-06-01;RangeMode=UPDATE` |
| Fix the existing row | `Effective-Of: RangeMode=CORRECTION` with the row's own dates |

```json
{"MainPhoneCountryCode": "1", "MainPhoneAreaCode": "555", "MainPhoneNumber": "555-1213"}
```

- `locationsV2/{id}/action/changeEffectiveStartDate` moves a row's start date. `ActiveStatus` `I` retires a location.
- Run `python scripts/fusion.py check POST locationsV2 body.json` before sending.
- For more than a handful, use `Location.dat`.

## When a call fails

| Sign | Likely cause |
|---|---|
| 405, or "method not allowed" on `jobs`, `grades`, `positions`, `organizations` | They are read-only. Use HDL |
| 200 with no rows | Wrong effective date, a set the user can't see, or a data role gap |
| 400 on a location | A region in the wrong column for that country, or an address that fails geography validation |
| 404 with an ID from SQL | The path wants the hash key from the `self` link |
