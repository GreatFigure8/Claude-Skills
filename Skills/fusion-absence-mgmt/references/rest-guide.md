# REST guide: absences and balances

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest <resource>`.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- Dates are `YYYY-MM-DD`, times `HH:MM`. Absence dates are ordinary fields; the `Effective-Of` header isn't used here.
- `{absencesUniqID}` is a hash key. Take it from the record's `self` link; never build one.
- Page with `limit` and `offset` until `hasMore` is false. An empty list can mean no access to that person.

## Read

```
GET absences?finder=findByPersonId;personId=300100001&onlyData=true
GET absences?finder=findByAbsStartAndEndDate;startDate=2027-01-01,endDate=2027-01-31&expand=absenceEntitlements
GET planBalances?finder=findByCurrentDate;personId=300100001&onlyData=true
GET absenceTypeReasonsLOV?finder=findByAbsenceTypeId;AbsenceTypeId=300100050
```

`planBalances` also has finders by person or assignment, plan and as-of date. Always say which date a balance is for.
`absenceNoEntitlements` lists absences that got none.

## Book an absence (after Oracle's example)

`POST absences`

```json
{
  "personNumber": "1001",
  "employer": "Example Corp US",
  "absenceType": "Vacation",
  "startDate": "2027-02-01",
  "startTime": "08:00",
  "endDate": "2027-02-01",
  "endTime": "17:00",
  "absenceStatusCd": "SUBMITTED"
}
```

- `absenceType` and `employer` are names and must match the pod exactly. Or send `absenceTypeId` and `legalEntityId`.
- The schema marks `absenceTypeId`, `legalEntityId` and `personId` as required; Oracle's own example sends the names instead.
- Elapsed schedules, and calendar-day types, use `startDateDuration` and `endDateDuration` instead of times.
- Leave `approvalStatusCd` out so the normal approval runs. Setting it can skip approval: only on a clear request.
- With several assignments, send `assignmentId`, or the split across them can surprise you.

## Change, withdraw, delete

`PATCH absences/{absencesUniqID}`

```json
{"comments": "Return date confirmed"}
```

- Changing dates recalculates every plan the absence draws on.
- Withdrawing keeps the record and gives the balance back. `DELETE` removes it. Prefer to withdraw, and read the status
  codes with `commonLookupsLOV` or from an absence withdrawn in the pages.
- An absence already paid needs the payroll team before you change it.

## Actions

| Action | Use |
|---|---|
| `absences/action/loadProjectedBalance` | What the balance would be if this absence were booked |
| `absences/action/getAbsenceTypeBalance` | Balance for one person, type and date: send `personId`, `typeId`, `effectiveDate` |
| `absences/action/absenceDailyDetailsBreakdown` | Hours per day |

Others serve Oracle's own pages. Don't build on them.

## Before and after

1. Read existing absences for the same dates: an overlap is the most common rejection.
2. Read the balance. Show the absence and the balance before and after, and get a yes.
3. `python scripts/fusion.py check POST absences body.json`
4. Send, read back, and compare `duration` with what was expected. A wrong duration points to the work schedule.
5. A timeout isn't a failure. Read before retrying, or you may book it twice.
