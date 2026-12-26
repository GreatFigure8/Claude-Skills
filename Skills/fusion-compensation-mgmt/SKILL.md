---
name: fusion-compensation-mgmt
description: Create, change, query and convert worker pay in Oracle Fusion Cloud HCM - salaries, salary components, salary bases and range differentials - across REST APIs (salaries and its component children, salary basis lookups, grade rates), HCM Data Loader files (Salary.dat, SalaryBasis) and the CMP_ tables (CMP_SALARY, CMP_SALARY_BASES and more). Use whenever someone gives a raise or loads pay by API or HDL, writes or debugs a salaries REST call or a Salary.dat file, writes SQL or BIP on salary, annual salary, compa-ratio or salary history, asks which table, HDL object or resource holds a pay field, or uploads a salary, pay-rate or pay-history extract to profile it, validate it or judge load-readiness. Triggers include salary basis, annualization factor, multiple components, salary effective date, pay change reason. Not for hiring or assignments, grade and step-rate setup, payroll elements and runs, benefits, or workforce compensation plan cycles.
---

# Fusion compensation management

Base pay in three views: the **REST** resource `salaries`, the **HDL** object `Salary.dat`, and the `CMP_*` **tables**.
Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Read or change a salary by REST | `references/rest-guide.md` |
| Build or debug Salary.dat or a salary basis file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on pay | `references/sql-guide.md` |
| Profile a client's salary extract | `references/profiling-salary.md` |
| Check salary data for load-readiness | `references/validation-salary.md` |
| Lessons from past projects, UltiPro pay history above all | `references/learnings.md` |
| See the depth expected of a profile | `references/example-salary.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find compa                      # search all three layers
python scripts/fusion.py rest salaries --writable        # methods, finders, fields you may send
python scripts/fusion.py hdl Salary                      # attributes in Oracle's examples
python scripts/fusion.py table CMP_SALARY annual         # key, or columns matching a word
python scripts/fusion.py check POST salaries body.json   # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"salaries`, `references/tables/*.jsonl` by `"t":"CMP_`,
`references/hdl/components.jsonl` by `"c":"`.

## REST or HDL?

| Situation | Use |
|---|---|
| One worker, or a trickle from another system | REST `salaries` |
| Conversion, mass raise, pay history | HDL `Salary.dat` |
| Salary bases, range differentials | HDL, or the setup pages |
| Grade rates and step rates | Workforce structures setup, not here |

## Rules that hold in every layer

1. **Salary hangs off the assignment, not the person.** Someone with two assignments has two salaries.
2. **The salary basis decides what the amount means.** 25.00 is a rate on an hourly basis and an error on an annual one.
   Read the basis before judging a number.
3. **One salary at a time per assignment.** A new row ends the previous one the day before.
4. **Pay can't start before the assignment,** and nothing should start after it ends.
5. **Annual figures are derived** from the amount, the basis's factor and FTE. Check them; don't load them blind.
6. **A salary also writes a payroll element entry.** Changing pay in a closed or processed period affects payroll.
7. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`
   (REST) or *View Business Objects* (HDL).

## Safety

- **Pay is sensitive.** Don't echo named people's salaries unless the task needs it, prefer ranges and counts, and put
  only invented people and amounts in examples.
- Before anything that writes to a pod, show the request, name the pod, and get a yes. Take extra care with `DELETE` and
  `PurgeAssignmentSalary`: together they can erase an assignment's whole pay history.
- Never write credentials into a command or file. SQL here is read-only.
