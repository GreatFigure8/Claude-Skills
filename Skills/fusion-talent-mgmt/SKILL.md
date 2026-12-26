---
name: fusion-talent-mgmt
description: Create, change, query and convert talent management data in Oracle Fusion Cloud HCM - talent profiles, skills, competencies, languages, degrees, licenses and certifications, goals and goal plans, performance documents, check-ins, feedback, succession plans, talent pools, talent ratings and talent review meetings - across REST APIs (talentPersonProfiles, goalPlans, performanceGoals, checkInDocuments, performanceEvaluations, talentRatings), HCM Data Loader files (EnhancedTalentProfile, Goal, GoalPlan, PerfDocComplete, SuccessionPlan, TalentPool) and the HRT_, HRG_, HRA_ and HRM_ tables. Use whenever someone loads or reads talent data by API or HDL, writes SQL or BIP on profiles, goals, evaluations or successors, or uploads a skills, license, goal or review extract to profile it or judge load-readiness. Triggers include performance review, 9-box, readiness, potential, risk of loss, rating model, content item. Not for course records, job applicants, or pay.
---

# Fusion talent management

Talent data in three views: **REST** resources, **HDL** objects and the `HRT_*`, `HRG_*`, `HRA_*`, `HRM_*` and `HRR_*`
**tables**. Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Read or change profiles, goals, check-ins, ratings by REST | `references/rest-guide.md` |
| Build or debug an HDL file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on talent data | `references/sql-guide.md` |
| Profile a skills, license, goal or review extract | `references/profiling-talent.md` |
| Lessons from past projects (few so far) | `references/learnings.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find certification                   # search all three layers
python scripts/fusion.py rest checkInDocuments                # methods, finders, fields
python scripts/fusion.py hdl TalentCertification              # attributes in Oracle's examples
python scripts/fusion.py table HRT_PROFILE_ITEMS rating       # key, or columns matching a word
python scripts/fusion.py check POST checkInDocuments body.json  # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"goal`, `references/tables/*.jsonl` by `"t":"HRT_`,
`references/hdl/components.jsonl` by `"c":"`.

## REST or HDL?

| Situation | Use |
|---|---|
| One person's profile: a language, license, degree or skill | REST `talentPersonProfiles` |
| Goal plans, library goals, one goal in a plan | REST `goalPlans`, `libraryGoals` |
| One check-in | REST `checkInDocuments` |
| Read performance documents and ratings | REST `performanceEvaluations` (read only) |
| **Create, complete, cancel or rate performance documents** | HDL `PerfDocComplete` |
| Succession plans, talent pools, review meetings | HDL, or the pages |
| Conversion or mass change | HDL |

## Rules that hold in every layer

1. **A profile is sections holding items.** Which sections exist is each customer's choice. Look at the pod's profile type
   before you map a single field.
2. **Items point at a catalog.** Degrees, licenses, languages and competencies must exist as content items first.
3. **Ratings live in rating models.** Load the level's code from the right model, not the label or the number.
4. **A performance goal needs a goal plan; a development goal doesn't.** The plan needs a review period.
5. **Performance documents have a life of their own.** You act on them (create, complete, reopen) instead of editing rows.
6. **Load each fact through its own module.** The profile file can't carry ratings or items that Learning, Recruiting,
   Goals, Performance or Talent Review contribute.
7. **Approvals don't run on HDL loads.** Settle pending goal transactions before loading.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`
   (REST) or *View Business Objects* (HDL). A name marked † comes from general Fusion knowledge, not those docs: check it.

## Safety

- **Ratings, potential, risk of loss and successor lists are among the most sensitive data in HR.** Prefer counts. Name
  people only when the task needs it, and never show someone their own succession or risk data.
- Before anything that writes to a pod, show the request, name the pod, and get a yes.
- Don't rank people or suggest a rating for anyone. Report what the data says and leave the judgment to managers.
- Never write credentials into a command or file. SQL here is read-only.
