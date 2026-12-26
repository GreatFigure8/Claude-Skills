# Crosswalk: HDL component, table, REST resource

| Object | HDL | Table | REST |
|---|---|---|---|
| Time card, and its days | `TimeRecordGroup` (view only) | `HWM_TM_REC_GRP`, totals in `HWM_TM_REC_GRP_SUM` | `timeRecordGroups`, read only |
| Time entry | `TimeRecord` (view only) | `HWM_TM_REC` | `timeRecords`, read only |
| Entry-to-card link | none | `HWM_TM_REC_GRP_USAGES` | nested under `timeRecordGroups` |
| Attribute on an entry | `TimeRepositoryAttribute` | `HWM_TM_REP_ATRBS`, `HWM_TM_REP_ATRB_USAGES` | `timeRecords/timeAttributes` |
| Attribute definition | none | `HWM_TM_ATRB_FLDS_VL` | `timeAttributes` |
| Status of a card or entry | none | `HWM_TM_STATUSES`, `HWM_TM_STATUS_DEF_B` | `timeRecords/timeStatuses`, set by `statusChangeRequests` |
| Messages | none | `HWM_TM_REP_MSGS` | `timeRecords/timeMessages` |
| Incoming hours | none | `HWM_TM_REC_EVENT_REQS`, `HWM_TM_REC_EVENTS` | `timeRecordEventRequests` |
| Incoming punch | none | `HWM_TM_EVENT_REQS`, `HWM_TM_EVENTS` | `timeEventRequests`; manage with `timeEvents` |
| Web clock click | none | same event tables | `webClockEvents` |
| Hours sent straight to payroll | `PayrollTimeCard`, `TimeEntry`, `TimeEntryProperty` | payroll tables, not in this set | none |
| Imported schedule | `ScheduleRequest`, `ScheduleEvent`, `ScheduleShiftEvent` | `HTS_SCHEDULES`, `HTS_SCHEDULE_SHIFTS` | `scheduleRequests`; read `workforceScheduleShifts` |
| Shift definition | `EnterpriseShift` | `HTS_SHIFTS_B` | `schedulingShiftsLOV` |
| Work pattern | `WorkPattern`, `WorkPatternShift`, `WorkPatternBreak` | `HTS_WORK_PATTERNS_B`, `HTS_WORK_PATTERN_SHIFTS` | none |
| Workload | `WorkloadPlan` | `HTS_WORKLOAD_PLANS` | `workloadPlans`: create, change, delete |
| Staffing volume | none in this set | `HTS_STAFFING_VOLUMES` | `staffingVolumes`: create, change, delete |
| Availability schedule (used by absences) | setup page; exceptions by `ResourceException` | `ZMM_SR_SCHEDULES_VL`, `PER_SCHEDULE_ASSIGNMENTS` | none |

## Names that differ between layers

| Meaning | HDL | REST | Table |
|---|---|---|---|
| Whose time | `PersonNumber` with `ResourceType` `PERSON` | `reporterId` with `reporterIdType` | `RESOURCE_ID` with `RESOURCE_TYPE` |
| Assignment | `AssignmentNumber` | `assignmentNumber` or `subresourceId` | `SUBRESOURCE_ID` |
| Card start and end | `TcStartTime`, `TcStopTime` | see `fusion.py rest timeRecordGroups` | `START_TIME`, `STOP_TIME` on the group |
| Hours | `Measure`, `UnitOfMeasure` | `measure` | `MEASURE`, `UNIT_OF_MEASURE` |
| Kind of time | `AttributeName` `PayrollTimeType` | same name, in the attribute array | attribute columns on `HWM_TM_REP_ATRBS` |

Two scheduling models exist side by side. `ZMM_SR_*` availability schedules set absence durations; `HTS_*` holds
Workforce Scheduling's shifts. Ask which one the client uses before you query.
