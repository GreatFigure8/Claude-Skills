---
name: fusion-workforce-structures-mgmt
description: Create, change, query and convert Oracle Fusion Cloud HCM workforce structures - jobs, job families, grades, grade rates, grade ladders and steps, positions, position hierarchies, locations, departments, divisions and other organizations, and department trees - across REST APIs (locationsV2 writes; the rest are read-only), HCM Data Loader files (Job.dat, Grade.dat, Position.dat, Location.dat, Organization.dat, DepartmentTree) and the PER_ and HR_ tables. Use whenever someone builds or debugs one of those files or calls, writes SQL or BIP on jobs, grades, positions, locations or departments, asks which table, HDL object or resource holds a field, or uploads a job catalog, grade or step schedule, position list, site list, department or org-hierarchy extract, or a workforce-structures workshop transcript, to profile it or judge load-readiness. Triggers include union pay scale, set code, valid grades, department tree. Not for workers and assignments, salaries, legal entities, or inventory organizations.
---

# Fusion workforce structures management

The setup data every worker points at: jobs, grades, positions, locations, organizations. Mostly **HDL** to
write, **REST** or **SQL** to read. Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL object / REST resource holds X; gaps between them | `references/crosswalk.md` |
| Build or debug an HDL file; load order; deletes and inactivation | `references/hdl-guide.md` |
| Read structures by REST, or create and change a location | `references/rest-guide.md` |
| Write SQL or a BIP data model | `references/sql-guide.md` |
| Lessons from past projects | `references/learnings.md` |

For a client's extract or workshop transcript, read the profiling file, then its validation file:

| Object | Profile | Load-readiness rules | Depth example |
|---|---|---|---|
| Jobs, job families | `references/profiling-jobs.md` | `references/validation-jobs.md` | `references/example-jobs.md` |
| Grades, rates, ladders, steps | `references/profiling-grades.md` | `references/validation-grades.md` | `references/example-grades.md` |
| Positions | `references/profiling-positions.md` | `references/validation-positions.md` | `references/example-positions.md` |
| Locations | `references/profiling-locations.md` | `references/validation-locations.md` | `references/example-locations.md` |
| Departments, divisions, other organizations | `references/profiling-organizations.md` | `references/validation-organizations.md` | `references/example-organizations.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find ceiling                  # search all three layers
python scripts/fusion.py hdl OrgUnitClassification     # attributes in Oracle's examples
python scripts/fusion.py table PER_JOBS_F family       # key, or columns matching a word
python scripts/fusion.py rest locationsV2 --writable   # methods, finders, fields you may send
python scripts/fusion.py check POST locationsV2 b.json # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/hdl/components.jsonl` by `"c":"`, `references/tables/*.jsonl` by `"t":"PER_`,
`references/rest/*.jsonl` by `"r":"`.

## Rules that hold everywhere

1. **Order matters:** sets and legislative data groups, then locations, then organizations, then grades, then
   jobs, then positions. Each needs the ones before it.
2. **REST can't create jobs, grades, positions or organizations.** Those resources are GET only. Use HDL.
   Locations are the exception: `locationsV2` writes.
3. **The key is set + code, not code.** Jobs, grades, departments and locations belong to a reference data
   set. Positions belong to a business unit.
4. **Prefer inactivating to deleting.** Jobs, locations and organizations can't be deleted by HDL; grades,
   ladders, rates and some positions can.
5. **One go-live date** for flattened data. Fusion refuses a worker dated before the job, grade or location exists.
6. **Codes must exist in the pod.** Never invent a set, classification or action code.
7. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use
   *View Business Objects* (HDL) or `GET .../describe` (REST).

## Safety

- Before anything that writes to a pod, show the file or request, name the pod, and get a yes.
- Take extra care with `DELETE` lines, `DeleteChildNodesFlag` and `ReplaceFirstEffectiveStartDate`: they
  remove or move data that workers depend on.
- Never write credentials into a command or file.
- SQL here is read-only.
