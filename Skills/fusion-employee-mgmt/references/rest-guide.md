# REST guide: employees

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest`.
Payloads marked **Oracle** follow Oracle's published examples; the values are samples, not real codes.

## Conventions

- **Headers.** `REST-Framework-Version: 4` (what Oracle's examples use), and a content type that depends on
  the call: `application/vnd.oracle.adf.resourceitem+json` for create and update,
  `application/vnd.oracle.adf.action+json` for `/action/` calls.
- **Auth.** OAuth or basic auth over TLS, as a user whose data role covers the people involved. An empty
  `items` list often means missing data access rather than no such person.
- **IDs in the path.** `{workersUniqID}` and `{assignmentsUniqID}` are long hash keys. Never build one or use
  PersonId in its place: read the record and take the `self` link. `onlyData=true` removes the links, so
  leave it off that call. `{PeriodOfServiceId}` is the plain number.
- **Field casing.** Resources use `PascalCase` fields with `camelCase` child arrays. Action bodies are all
  `camelCase` (`terminationDate`, not `TerminationDate`).
- **`expand` and `fields` don't combine;** if both are sent, only `fields` counts.

### Dates: the Effective-Of header

Resources that `fusion.py rest` calls date-effective take their dates from a header:

| Goal | Header |
|---|---|
| Create as of a date | `Effective-Of: RangeStartDate=2027-01-01` |
| Add a change from a date (keeps history) | `Effective-Of: RangeMode=UPDATE;RangeStartDate=2027-04-01;RangeEndDate=4712-12-31` |
| Fix the existing row (rewrites history) | `Effective-Of: RangeMode=CORRECTION` with the row's own dates |

To read as of a date, use `?effectiveDate=YYYY-MM-DD`. Without it you get today, so a future-dated hire looks
missing. Modes such as `ZAP` and `DELETE_CHANGES` remove rows. `Upsert-Mode` isn't supported on dated resources.

## Find a worker

```
GET workers?q=PersonNumber='1001'&expand=workRelationships.assignments
GET workers?finder=findByPersonId;PersonId=300100215315227
GET publicWorkers?q=...          # directory data only, active workers
```

For a person's team use finder `findReports` with `AssignmentNumber`, or `PersonNumber`, and
`DirectReportsFlag`. Page with `limit` and `offset` until `hasMore` is false.

## Hire (**Oracle**)

`POST workers`, header `Effective-Of: RangeStartDate=<hire date>`

```json
{
  "names": [{"LastName": "Doe", "FirstName": "Jane", "LegislationCode": "US"}],
  "emails": [{"EmailType": "W1", "EmailAddress": "jane.doe@example.com"}],
  "workRelationships": [{
    "LegalEmployerName": "Example Corp US",
    "WorkerType": "E",
    "assignments": [{"ActionCode": "HIRE", "BusinessUnitName": "Example US BU", "JobCode": "ANALYST"}]
  }]
}
```

Oracle's own example is just the name, legal employer, worker type, action and business unit; `emails` and
`JobCode` show how to add more. The schema also marks `StartDate`, `LegalEntityId` and the effective dates as
required, yet that example omits them. If a pod rejects the call, add them. Worker types: `E` employee,
`C` contingent, `P` pending, `N` nonworker. Leave `PersonNumber` out if the enterprise generates it.

Run `fusion.py check POST workers body.json` first. After a 201, keep `PersonId`, `PersonNumber`,
`PeriodOfServiceId`, `AssignmentNumber` and the `self` links. A timeout doesn't mean failure: search for the
person before retrying, or you may create a duplicate.

## Change an assignment (**Oracle**)

`PATCH workers/{id}/child/workRelationships/{pos}/child/assignments/{asgId}`, header `RangeMode=UPDATE...`

```json
{"ActionCode": "JOB_CHANGE", "JobCode": "SR_ANALYST", "GradeCode": "G7"}
```

Send only what changes, plus an action code. If the assignment follows its position, check
`SynchronizeFromPositionFlag` first: position values may override yours.

| Change | Where |
|---|---|
| Manager | `POST .../assignments/{asgId}/child/managers` with `ManagerAssignmentNumber`, `ManagerType: "LINE_MANAGER"`, `ActionCode`. Look for a current one first |
| FTE or headcount | `POST .../child/workMeasures` with `{"Unit": "FTE", "Value": 1}` |
| Grade step | `.../child/gradeSteps` |
| Second assignment | `POST .../child/assignments` (needs a multiple-assignment employment model) |
| Second work relationship | `POST workers/{id}/child/workRelationships`; Oracle's example uses action `HIRE_ADD_WORK_RELATION` |
| Rehire | The same POST on the existing person, with a rehire action from `actionsLOV`. No published example, so prove it in a test pod |
| Birth date, person number | `PATCH workers/{id}`, not dated |
| Email, phone, address, national ID | `workers/{id}/child/<resource>`; only addresses are dated |

## Actions on a work relationship

`POST workers/{id}/child/workRelationships/{pos}/action/<name>`

| Action | Body | Notes |
|---|---|---|
| `terminate` | `actionCode`, `reasonCode`, `terminationDate`, `lastWorkingDate`, `notificationDate`, `revokeUserAccess`, `recommendedForRehire` | Access normally ends the day after; `revokeUserAccess: "I"` is immediate |
| `correctTermination` | same | Changes an existing termination |
| `reverseTermination` | `actionCode`, `reasonCode` | |
| `changeLegalEmployer` | `actionCode`, `effectiveDate`, `legalEmployerName`, `businessUnitName`, `copyAssignmentFlag` | Global transfer. Oracle's example uses `GLB_TEMP_TRANSFER` for a temporary one |
| `changeStartDate` | `startDate` | Corrects the hire date |
| `changePrimaryFlag` | `effectiveDate` | |
| `addTemporaryAssignment` | `actionCode`, `effectiveDate`, `businessUnitName` | |
| `cancelWorkRelationship` | `actionCode`, `reasonCode` | **Removes the hire.** For no-shows and mistakes, not leavers |

`.../assignments/{asgId}/action/endAssignment` ends one assignment and leaves the work relationship.

## Around the worker

- **Contacts and dependents:** `hcmContacts`; finder `findContactsByWorker` with `RelatedPersonNumber`.
- **Documents:** `POST documentRecords` with `PersonNumber`, `DocumentType`, `DocumentCode`, `DocumentName`.
- **User account:** `userAccounts`, with a `resetPassword` action. Loading a worker may already create one.
- **Code lookups:** the `...LOV` resources. `python scripts/fusion.py find lov` lists them.
- **`emps` is on its way out.** Oracle advises `workers` for new integrations.

## When it fails

| Symptom | Look at |
|---|---|
| 400 on a value | Code missing in the pod, or not valid on that date; check the LOV with the same date |
| 400 on an attribute name | `fusion.py check`, then `GET .../describe` for flexfields |
| 401 / 403 | Credentials / missing REST privilege or data role |
| 404 on an item | A hash key for another effective date; read it again |
| Address accepted but wrong | REST doesn't validate geography; see `validation-rules.md` |
| Change made but not visible | Read with `effectiveDate`; check for a pending approval |
