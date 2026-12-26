# Profiling an absence or leave balance extract

Goal: say whether the data will load cleanly, and show what the source reveals about its leave rules. This is a method,
not a form to fill in: skip what the file can't support, and say so.

## 1. Detect before you profile

Parse with code. Read person, employee and plan codes **as text** so leading zeros survive. Then say what the file is:

| Artifact | One row is | Feeds |
|---|---|---|
| Absence history | one absence, or one day of one | `PersonAbsenceEntry` |
| Leave balances | person and plan on one date | `PersonAccrualDetail` |
| Plan enrollment | person and plan over a period | `PersonAccrualPlanEnrollment` |
| Entitlement used | person, plan and year | `PersonEntitlementDetail` |
| Policy document or workshop notes | a rule | Setup design, no load |

A daily file must be grouped into absences first. Rows on consecutive **working** days with the same type and reason
are usually one absence; a weekend between them doesn't break it.

First reply: what the file is, row and person counts, date range, and the two or three findings that matter most.

## 2. Read the leave model from the data

- **Units.** Hours or days, per type. A mix within one type is a decision for the client.
- **Types and reasons.** List codes with counts. Separate real leave from pay codes parked in the leave file (holiday
  pay, jury duty, banked overtime).
- **Plan year.** Look for where balances reset: calendar year, anniversary or fiscal year.
- **Limits.** A pile-up at one balance suggests a cap. Negative balances show whether borrowing is allowed.
- **Accrual bands.** Compare the accrual rate with length of service. Label the result as inferred, not as policy.

## 3. Load-readiness checks

| Check | Fails when |
|---|---|
| Person exists | the number isn't in the worker load |
| Employer on the date | the absence starts before hire, after termination, or between two periods of employment |
| Type maps | a source code has no target absence type, or maps to two |
| Dates | the end is before the start, or the leave is open-ended on a type that forbids it |
| Overlap | two absences for one person cross |
| Duration | the length doesn't fit the worker's schedule, or a day is longer than 24 hours |
| Schedule | the worker has no work schedule, so default hours apply |
| Balance | not a number, no as-of date, or for a plan the worker isn't enrolled in |
| Sign | used entitlement isn't negative |
| Double count | the opening balance already has the loaded history taken out, and that history is loaded against the plan |

Settle the last one with the client before anything loads: either the balance is as of cutover and history loads for
information only, or the balance is as of the start of the history. Never both.

## 4. Verdict

Rate each area ready, ready after cleanup, blocked, or can't tell. Give counts and a few row numbers, never health
details. Close with the decisions only the client can make, each with who decides and what waits on it.
