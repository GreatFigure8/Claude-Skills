---
name: fusion-absence-mgmt
description: Create, change, query and convert worker absences and leave balances in Oracle Fusion Cloud Absence Management - absence entries, maternity and family leave, accrual and qualification plans, enrollments, balances, carryover, absence cases and calendar events - across REST APIs (absences, planBalances, absence calendars and LOVs), HCM Data Loader files (PersonAbsenceEntry, PersonAccrualDetail, PersonAccrualPlanEnrollment, PersonEntitlementDetail) and the ANC_ tables. Use whenever someone books, changes, withdraws or loads an absence by API or HDL, reads a PTO or leave balance, writes SQL or BIP on absences or accruals, asks which table, HDL object or resource holds an absence field, or uploads an absence history or leave balance extract to profile it or judge load-readiness. Triggers include PTO, time off, leave of absence, sick leave, accrual, opening balance, carryover, entitlement, absence type, absence plan. Not for time cards, payroll runs, benefits, or hiring and assignments.
---

# Fusion absence management

Absences and leave balances in three views: the **REST** resources `absences` and `planBalances`, the **HDL** absence
objects, and the `ANC_*` **tables**. Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Book, change or read an absence or balance by REST | `references/rest-guide.md` |
| Build or debug an absence, enrollment or balance load file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on absences | `references/sql-guide.md` |
| Profile an absence or balance extract, check load-readiness | `references/profiling-absence.md` |
| Lessons from past projects (very little so far) | `references/learnings.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find accrual                      # search all three layers
python scripts/fusion.py rest absences --writable          # methods, finders, fields you may send
python scripts/fusion.py hdl PersonAbsenceEntry            # attributes in Oracle's examples
python scripts/fusion.py table ANC_PER_ABS_ENTRIES status  # key, or columns matching a word
python scripts/fusion.py check POST absences body.json     # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"absences`, `references/tables/*.jsonl` by `"t":"ANC_`,
`references/hdl/components.jsonl` by `"c":"PersonA`.

## REST or HDL?

| Situation | Use |
|---|---|
| One absence, or a feed from another system | REST `absences` |
| Read a balance, or project one before booking | REST `planBalances`, `absences/action/loadProjectedBalance` |
| Absence history, opening balances, mass enrollment | HDL |
| Absence types, plans, reasons, certifications | The setup pages: neither REST nor HDL here creates them |

## Rules that hold in every layer

1. **Type, plan and entry are three things.** A worker books a *type*. The type is linked to one or more *plans*, and
   the plan is what gains or loses balance.
2. **Accrual and qualification plans load differently.** Accrual plans hold a balance (PTO). Qualification plans hold an
   entitlement used up in bands (sick pay). Each has its own HDL object.
3. **A balance is a sum of dated entries.** Never treat one number as the balance without its as-of date.
4. **Status comes in pairs:** the absence status and the approval status. A report on one alone counts drafts or
   withdrawn absences.
5. **The work schedule sets the duration.** With no schedule, Oracle falls back to a default, and hours come out wrong.
6. **History can move a balance.** Loading past absences against an active plan deducts them. Decide first whether the
   opening balance is before or after that history.
7. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`
   (REST) or *View Business Objects* (HDL). A name marked † comes from general Fusion knowledge, not those docs: check it.

## Safety

- **Absence data is often health data.** Leave out reasons, comments, certifications and maternity details unless the
  task needs them. Prefer counts, and put only invented people in examples.
- Before anything that writes to a pod, show the request, name the pod, and get a yes. Say what it does to the balance,
  and whether payroll has already processed the period.
- Never write credentials into a command or file. SQL here is read-only.
