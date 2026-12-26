---
name: fusion-benefits-mgmt
description: Create, change, query and convert benefits data in Oracle Fusion Cloud Benefits - enrollments, dependents, beneficiaries, life events, coverage and rates, benefit groups, benefit balances, eligibility and billing calendars - across REST APIs (benefitEnrollments, benefitEnrollmentOpportunities, benefitGroups, eligibilityObjects), HCM Data Loader files (ParticipantEnrollment, DependentEnrollment, BeneficiaryEnrollment, PersonBenefitGroup, PersonHabits) and the BEN_ tables. Use whenever someone loads or reads elections by API or HDL, writes SQL or BIP on enrollments, coverage, contributions or life events, asks which table, HDL object or resource holds a benefits field, or uploads an enrollment, dependent, beneficiary or carrier extract to profile it or judge load-readiness. Triggers include open enrollment, medical, dental, 401(k), HSA, FSA, COBRA, dependents, beneficiaries, life event, program, plan, option. Not for payroll deductions already in payroll, leave plans, or salary.
---

# Fusion benefits management

Benefits in three views: **REST** resources, **HDL** enrollment files and the `BEN_*` **tables**.
Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Read enrollments, or keep groups, eligibility and calendars by REST | `references/rest-guide.md` |
| Build or debug an enrollment load file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on benefits | `references/sql-guide.md` |
| Profile an enrollment or dependent extract, check load-readiness | `references/profiling-benefits.md` |
| Lessons from past projects (very little so far) | `references/learnings.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find beneficiary                     # search all three layers
python scripts/fusion.py rest benefitEnrollments              # methods, finders, fields
python scripts/fusion.py hdl ParticipantEnrollment            # attributes in Oracle's examples
python scripts/fusion.py table BEN_PRTT_ENRT_RSLT cvg         # key, or columns matching a word
python scripts/fusion.py check POST benefitGroups body.json   # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"benefit`, `references/tables/*.jsonl` by `"t":"BEN_`,
`references/hdl/components.jsonl` by `"c":"`.

## REST or HDL?

| Situation | Use |
|---|---|
| Read who is enrolled in what, with costs and dependents | REST `benefitEnrollments` (read only) |
| **Enroll someone** | HDL, or the enrollment pages. No REST resource here creates an enrollment |
| Benefit groups, year periods, billing calendars, eligibility results | REST |
| Conversion or mass enrollment | HDL |
| Programs, plans, options, rates | The setup pages |

## Rules that hold in every layer

1. **An enrollment needs a life event.** A person becomes eligible for choices when an event is processed. No open event,
   no enrollment, by any route.
2. **The offering is a chain:** program, plan type, plan, option. Option in plan is its own object with its own ID.
3. **Coverage and rate are separate.** Coverage says how much insurance; the rate says what it costs, and starts on its
   own date.
4. **Dependents and beneficiaries hang off the participant's enrollment,** and must already be the worker's contacts.
5. **A suspended enrollment isn't in force.** It waits for a certificate or another action, often with interim coverage.
6. **Two benefit relationships exist,** default and unrestricted. One load uses one of them, never both.
7. **Rates become payroll entries.** Changing coverage dates in a processed period reaches payroll.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`
   (REST) or *View Business Objects* (HDL). A name marked † comes from general Fusion knowledge, not those docs: check it.

## Safety

- **Benefits data shows health, family and disability.** Prefer counts. Leave out dependents' names, birth dates and ID
  numbers unless the task needs them, and put only invented people in examples.
- Before anything that writes to a pod, show the request, name the pod, and get a yes. A wrong date can end someone's cover.
- Don't advise people which plan to choose, and leave tax or legal rules (COBRA, Section 125) to the benefits team.
- Never write credentials into a command or file. SQL here is read-only.
