# HDL guide: absences, enrollments and balances

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## Which object

| Load | File and component |
|---|---|
| Absences, with maternity and day detail | `PersonAbsenceEntry`, `PersonMaternityAbsenceEntry`, `PersonAbsenceEntryDetail` |
| Enroll workers in an accrual plan | `PersonAccrualPlanEnrollment` |
| Opening balances, adjustments, carryover | `PersonAccrualDetail` |
| Used entitlement on a qualification plan | `PersonEntitlementDetail` |
| Public holidays and closures | `CalendarEvent`, `CalendarEventCoverage` |

Oracle titles the first file both `AbsenceEntry.dat` and by its component. Take the file name from the pod's business object page.

## Load order

Workers and assignments, then work schedules, then plan enrollments, then opening balances, then absences, then used
entitlement and absence cases.

## Absences (after Oracle's examples)

Time-based schedule:

```
METADATA|PersonAbsenceEntry|Employer|PersonNumber|AbsenceType|AbsenceStatus|ApprovalStatus|StartDate|StartTime|EndDate|EndTime|AbsenceReason
MERGE|PersonAbsenceEntry|Example Corp US|1001|Sick Leave|SUBMITTED|APPROVED|2027/01/11|08:30|2027/01/12|17:00|Illness
```

Elapsed schedule: leave the times out and give the length of the first and last day.

```
METADATA|PersonAbsenceEntry|Employer|PersonNumber|AbsenceType|AbsenceStatus|ApprovalStatus|StartDate|EndDate|StartDateDuration|EndDateDuration
MERGE|PersonAbsenceEntry|Example Corp US|1001|Vacation|SUBMITTED|APPROVED|2027/02/01|2027/02/02|8|8
```

- For a type counted in calendar days, the durations are `1` or `0.5`.
- `Employer` must be the legal employer on the absence's start date. The type must be valid that day and in the same
  legislative data group as the worker.
- Give a reason if the type requires one.
- With no work schedule on the worker, HDL uses default hours.
- Deleting an absence entry also deletes its child records.

## Enroll in an accrual plan

```
METADATA|PersonAccrualPlanEnrollment|PersonNumber|WorkTermAsgNum|PlanName|ManualEnrollment|RunAccruals|EnrtStDt|EnrtEndDt
MERGE|PersonAccrualPlanEnrollment|1001|ET1001|Vacation Plan|N|Y|2027/01/01|
```

- Accrual plans only. No overlapping enrollment for the same assignment and plan. The start is within employment.
- `WorkTermAsgNum` is the employment **terms** number (`ET...`), not the assignment number (`E...`).
- `RunAccruals` = `Y` calculates accruals. Think before using it with an opening balance: the two can add up twice (a
  caution of ours, not Oracle's).
- An enrollment can be deleted only while the plan has no accrual record.

## Opening balances and carryover

```
METADATA|PersonAccrualDetail|PersonNumber|WorkTermsNumber|PlanName|AccrualType|ProcdDate|Value|Planterm
MERGE|PersonAccrualDetail|1001|ET1001|Vacation Plan|COVR|2027/01/01|100|
MERGE|PersonAccrualDetail|1001|ET1001|Vacation Plan|ORA_ANC_PREVCOVR|2027/01/01|50|2025
```

- Oracle's example covers carryover: `COVR` for the total, `ORA_ANC_PREVCOVR` with `Planterm` for each earlier year.
  `ProcdDate` is the enrollment start date, and `Planterm` is earlier than it.
- An opening balance normally uses type `INIT` †. Check the lookup in the pod first.
- Load a value once per type, plan and date. Reloading without source keys can add a second row.

## Used entitlement on a qualification plan

```
METADATA|PersonEntitlementDetail|SourceSystemOwner|SourceSystemId|PersonId(SourceSystemId)|PlanName|WorkTermsId(SourceSystemId)|ProcdDate|StartDate|EndDate|PayFactor|Value
MERGE|PersonEntitlementDetail|LEGACY|1001_ENT1|1001|Sick Pay Plan|1001_TRM|2027/01/11|2027/01/11|2027/12/31|100|-5
```

**Used entitlement is negative.** A positive number gives the worker more leave.

## Calendar events

- The geography or department tree must exist first. Categories come from lookup `PER_CAL_EVENT_CATEGORY`; Oracle delivers `PH`.
- An event affects a worker only once it is added as an exception to the schedule or schedule assignment.
- An event assigned to a work schedule can't be deleted.

## Absence cases

The absences must exist first. If the case has a category, every absence in it has the same one.
Delete by `AbsenceCaseCode` †.
