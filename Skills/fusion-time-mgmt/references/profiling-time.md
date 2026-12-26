# Profiling a time, punch or schedule extract

Goal: say whether the data will load and be paid correctly, and show the pay rules the source reveals. Skip what the
file can't support, and say so.

## 1. Detect before you profile

Parse with code. Read person, badge and pay codes **as text**. Then say what the file is:

| Artifact | One row is | Feeds |
|---|---|---|
| Punches | one clock event | REST `timeEventRequests` |
| Punch pairs or hours | one entry with start and stop, or a day and a number | REST `timeRecordEventRequests` |
| Approved timesheet history | one entry or a weekly total | HDL `TimeRecordGroup`, view only |
| Hours by pay code for payroll | person, period and code | HDL `PayrollTimeCard` |
| Shifts | person and shift | `ScheduleRequest` |
| Rota or pattern | a repeating cycle | `WorkPattern` |

**Ask early: must these hours be paid from Fusion, or only be visible?** The answer picks the route.

First reply: what the file is, row and person counts, date range, and the two or three findings that matter most.

## 2. Read the time model from the data

- **Period.** Weekly, biweekly or monthly, and the day it starts.
- **Rounding.** Do minutes cluster on 0, 15, 30, 45, or on tenths of an hour?
- **Pay codes.** List with counts and hours. Mark which are worked, which are absence (they belong in absences), and
  which are money rather than hours.
- **Overtime.** Test the usual rules, over 40 a week and over 8 a day, against the overtime rows. Report the fit as a
  percentage and label the rule as inferred.
- **Breaks.** Punched, or deducted automatically? A steady 30-minute gap between clock and paid time says automatic.
- **Time zones.** Look for an offset. If there is none, ask which site's time it is.

## 3. Load-readiness checks

| Check | Fails when |
|---|---|
| Person and assignment | the number isn't in the worker load, or a badge number has no person |
| Employed that day | time falls before hire or after termination |
| Which assignment | the worker has several and the row names none |
| Pairs | an in with no out, two ins in a row, or a stop before the start |
| Overlap | two entries for one person cross |
| Length | a day over 24 hours, or a shift over 16: check for a missed punch |
| Midnight | the shift crosses midnight and the source stores one date |
| Clock change | shifts on a daylight-saving night come out an hour off |
| Pay code maps | a code has no target time type or element, or that element isn't eligible for the worker |
| Duplicates | same person and timestamp twice: a resend, or two clocks |
| Profile | the worker has no time processing profile |
| Workload starts | not on a 15-minute mark |

## 4. Verdict

Rate each area ready, ready after cleanup, blocked, or can't tell. Give counts, hours affected and a few row numbers.
Close with the decisions only the client can make, each with who decides and what waits on it.
