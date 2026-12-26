# HDL guide: time cards, schedules and shifts

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## Read-only time cards

For history only. Oracle: this data doesn't transfer to consumers and isn't used to pay people or bill customers. To
load time for payment, use the REST requests.

```
METADATA|TimeRecordGroup|PersonNumber|ResourceType|TcStartTime|TcStopTime|GroupType|AssignmentNumber
MERGE|TimeRecordGroup|1001|PERSON|2027/01/04 08:00:00|2027/01/10 23:59:00|RPTD_TIME|E1001
METADATA|TimeRecord|PersonNumber|ResourceType|TcStartTime|TcStopTime|GroupType|OrderEntered|StartTime|StopTime|Measure|UnitOfMeasure|AssignmentNumber|TmRecType
MERGE|TimeRecord|1001|PERSON|2027/01/04 08:00:00|2027/01/10 23:59:00|RPTD_TIME|1|2027/01/04 08:00:00|2027/01/04 12:00:00|4|HR|E1001|RANGE
METADATA|TimeRepositoryAttribute|PersonNumber|ResourceType|TcStartTime|TcStopTime|GroupType|OrderEntered|AttributeName|AttributeDataType|AttributeStringValue
MERGE|TimeRepositoryAttribute|1001|PERSON|2027/01/04 08:00:00|2027/01/10 23:59:00|RPTD_TIME|1|PayrollTimeType|String|Regular Hours
```

- Time Record Group doesn't support source keys. Use user keys, and repeat the card's start and stop on every line.
- To change a card, send the **whole** card again, not just the changed lines.
- Delete by surrogate ID, and only the whole card.
- Card periods must match the worker's time processing profile: weekly, biweekly or monthly.
- Each worker needs a time processing profile. Time and Labor setup must be complete.
- Calculation rules still run on loaded cards.
- Query attribute names on the pod: `HWM_TM_ATRB_FLDS_VL`, leaving out the three building-block categories.

## Hours straight to payroll

`PayrollTimeCard` with `TimeEntry` and `TimeEntryProperty`. Look up the attributes with `fusion.py hdl TimeEntry`.

- Only a newly created card that hasn't been updated can be rolled back, by the flow or by *Import and Load Data*.
- If you may need to undo it, load it through the *Initiate Data Loader* flow.

## Worker schedules

```
METADATA|ScheduleRequest|ScheduleRequestNumber|RequestSource|RequestTime
MERGE|ScheduleRequest|SR0001|LEGACY|2027-01-02T13:25:20.010-06:00
METADATA|ScheduleEvent|ScheduleRequestNumber|ScheduleEventNumber|ImportMode|PersonNumber|PeriodStartDate|PeriodEndDate|AllowEdits|Publish|WorkerNotification
MERGE|ScheduleEvent|SR0001|SE001|FULL|1001|2027/01/04|2027/01/10|Y|Y|N
METADATA|ScheduleShiftEvent|ScheduleRequestNumber|ScheduleEventNumber|ScheduleShiftEventNumber|ShiftAction|ReferenceDay|ShiftStartTime|ShiftEndTime|ShiftTimeNotWorked|ShiftCategory|ShiftType
MERGE|ScheduleShiftEvent|SR0001|SE001|SSE101|CREATE|2027/01/04|2027-01-04T09:00:00-06:00|2027-01-04T17:00:00-06:00|60|WORK|TIME
```

- **HDL success isn't the end.** The file fills staging tables only. Run *Process Imported Shifts*, where most checks
  happen, and read its log.
- That process merges HDL and REST requests for a worker and applies them in order of request time.
- Workforce Scheduling imports are per department: `ImportMode` `FULL` first deletes every shift for that department and period.

## Shifts, patterns, workload

| File | Watch for |
|---|---|
| `EnterpriseShift` | Work hours and minutes are separate; the break is in minutes |
| `WorkPattern` with `WorkPatternShift`, `WorkPatternBreak` | Belongs to an assignment. Replace or end the old pattern first |
| `WorkloadPlan` | Type is Baseline, Adjusted or Actual. Starts fall on 15-minute marks: Oracle ignores rows that don't. Values are whole numbers |
| `ResourceException` | The schedule must exist; an exception in use can't be deleted |

## Event groups for time card resubmission

`EventGroup` with `DateTrackedEvent`, then `EventAction` and `EventGroupAction`. `EventGroupType` must be `A`, or the
group isn't used for time cards.
