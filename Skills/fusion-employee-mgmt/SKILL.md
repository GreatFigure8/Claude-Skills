---
name: fusion-employee-mgmt
description: Create, change, terminate, query and convert employees in Oracle Fusion Cloud HCM, across all three layers - REST APIs (workers, assignments, managers, contacts, document records, user accounts), HCM Data Loader (Worker.dat and its components) and the underlying tables (PER_ALL_PEOPLE_F, PER_ALL_ASSIGNMENTS_M and more). Use whenever someone hires, rehires, transfers, promotes, terminates or updates a worker by API or HDL; writes or debugs a workers REST call, a Worker.dat file or employee SQL/BIP; asks which table, HDL component or REST resource holds an employee field; or uploads a worker master, census, assignment, demographics, national-ID, contact or supervisor extract, or a core-HR workshop transcript, to profile it, validate it or judge load-readiness. Triggers include employee.dat, Worker.dat, hcmRestApi, WorkTerms, work relationship, global transfer. Not for salary, absence, payroll, benefits, recruiting or talent, nor for loading jobs, grades, positions, departments or locations.
---

# Fusion employee management

One employee, three views: the **REST** resource `workers`, the **HDL** object `Worker.dat`, and the
`PER_*` **tables**. Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X; gaps between them | `references/crosswalk.md` |
| Build or debug a REST call: hire, update, transfer, terminate, query | `references/rest-guide.md` |
| Build or debug a Worker.dat file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on employees | `references/sql-guide.md` |
| Profile a client's worker extract or workshop transcript | `references/conversion-profiling.md` |
| Check worker data for load-readiness | `references/validation-rules.md` |
| Lessons from past projects, UltiPro extracts above all | `references/learnings.md` |
| See the depth expected of a profile | `references/worked-example.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find manager                         # search all three layers
python scripts/fusion.py rest workers/emails --writable       # methods, finders, fields you may send
python scripts/fusion.py hdl WorkRelationship                 # attributes in Oracle's examples
python scripts/fusion.py table PER_ALL_ASSIGNMENTS_M status   # key, or columns matching a word
python scripts/fusion.py check POST workers body.json         # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"workers/`, `references/tables/*.jsonl` by `"t":"PER_`,
`references/hdl/components.jsonl` by `"c":"`.

## REST or HDL?

| Situation | Use |
|---|---|
| One worker, or a trickle from another system, needing an immediate answer | REST |
| Conversion, mass update, date-effective history | **HDL.** Oracle says bulk loads must use it |
| Bulk extract | HCM Extracts or BIP, not paged REST |
| Finding out what changed | Atom feeds, not polling REST |
| Jobs, grades, positions, organizations as setup data | HDL: their REST resources are read-only |

A single REST worker create or update can take minutes, because Fusion post-processes across products.
Say so when someone proposes looping REST over a population.

## Rules that hold in every layer

1. **Person, then work relationship, then assignment.** Terminate the work relationship, never the person.
2. **Dates chain:** assignment start >= work relationship start >= person start. End of time is `4712-12-31`.
3. **Update or correct is a choice.** An update adds a dated row; a correction rewrites history. Ask which
   one when the request doesn't say.
4. **Date formats differ:** REST `YYYY-MM-DD`, HDL `YYYY/MM/DD`.
5. **Codes must exist in the pod:** actions, reasons, person types, assignment statuses, business units,
   legal employers. Look them up; never invent one.
6. **Field lists here come from Oracle's published docs.** Flexfields and pod customizations aren't in them:
   use `GET .../describe` (REST) or *View Business Objects* (HDL).

## Safety

- National IDs, birth dates, ethnicity, disability and religion are sensitive. Never echo full values,
  and put only fake people in examples.
- Never write credentials into a command or file. Use environment variables or OAuth.
- Before anything that writes to a pod, show the request, name the pod, and get a yes. Take extra care with
  `cancelWorkRelationship`, `DELETE`, `ZAP`, `removePersonInformation` and
  `SET PURGE_FUTURE_CHANGES Y`: they remove data.
- SQL here is read-only. Never suggest DML on `PER_*` tables.
