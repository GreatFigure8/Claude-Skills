---
name: fusion-time-mgmt
description: Create, change, query and convert time cards, clock events and work schedules in Oracle Fusion Cloud Time and Labor and Workforce Scheduling - time entries, punches, time card status, transfer to payroll and projects, shifts, work patterns, workload plans and schedule imports - across REST APIs (timeRecordEventRequests, timeEventRequests, timeRecordGroups, statusChangeRequests, scheduleRequests), HCM Data Loader files (TimeRecordGroup, PayrollTimeCard, ScheduleRequest, WorkPattern, EnterpriseShift) and the HWM_ and HTS_ tables. Use whenever someone loads or reads hours by API or HDL, connects a time clock, writes SQL or BIP on time cards or schedules, asks which table, HDL object or resource holds a time field, or uploads a timesheet, punch or schedule extract to profile it or judge load-readiness. Triggers include time card, timesheet, punch, web clock, overtime, shift, work schedule, HWM tables. Not for absences and leave balances, payroll runs, or project billing.
---

# Fusion time management

Time cards, clock events and schedules in three views: **REST** requests, **HDL** files, and the `HWM_*` (time) and
`HTS_*` (scheduling) **tables**. Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Send punches, hours, statuses or shifts by REST | `references/rest-guide.md` |
| Build or debug a time card, schedule or work pattern file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on time | `references/sql-guide.md` |
| Profile a time, punch or schedule extract, check load-readiness | `references/profiling-time.md` |
| Lessons from past projects (very little so far) | `references/learnings.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find overtime                                    # search all three layers
python scripts/fusion.py rest timeRecordEventRequests/timeRecordEvent     # fields and meanings
python scripts/fusion.py hdl TimeRecordGroup                              # attributes in Oracle's examples
python scripts/fusion.py table HWM_TM_REC measure                         # key, or columns matching a word
python scripts/fusion.py check POST timeRecordEventRequests body.json     # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"time`, `references/tables/*.jsonl` by `"t":"HWM_`,
`references/hdl/components.jsonl` by `"c":"Time`.

## Which route? This choice decides whether people get paid

| Situation | Use | Paid from it? |
|---|---|---|
| Punches from a time clock | REST `timeEventRequests` | Yes, after rules and approval |
| Finished hours from another system | REST `timeRecordEventRequests` | Yes, after rules and approval |
| Past time cards, to look at only | HDL `TimeRecordGroup` | **No. It never transfers to payroll or projects** |
| Hours straight into payroll, no time card | HDL `PayrollTimeCard` | Yes, by payroll |
| Shifts and schedules, a few at a time | REST `scheduleRequests` | Not applicable |
| Full schedules, shifts, work patterns, workload | HDL | Not applicable |

## Rules that hold in every layer

1. **Read-only time cards look real but pay nobody.** The first question on any time load is whether it must be paid.
2. **REST sends a request, not a time card.** A 201 means "received". The outcome is in the event's status and messages.
3. **Time is a tree:** a time record group (the card) holds groups for days, which hold time records (the entries).
   Attributes such as the payroll time type hang off a record.
4. **Everything is versioned.** An edited card keeps its old versions. Take the latest and skip deleted ones.
5. **Reported time and calculated time both exist.** Adding them up doubles the hours.
6. **A timestamp needs its time zone.** Without the offset, shifts slide and overtime lands on the wrong day.
7. Field lists come from Oracle's published docs. Time attributes differ by pod: read them with REST `timeAttributes`
   or *View Business Objects*. A name marked † comes from general Fusion knowledge, not those docs: check it.

## Safety

- Hours drive pay. Before anything that writes to a pod, show the request, name the pod, say which pay period it falls
  in, and get a yes. Take extra care once a period has gone to payroll.
- Clock data can hold locations. Leave them out unless the task needs them. Put only invented people in examples.
- Never write credentials into a command or file. SQL here is read-only.
