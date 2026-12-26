---
name: fusion-recruiting-mgmt
description: Create, change, query and convert recruiting data in Oracle Fusion Cloud Recruiting (ORC) - job requisitions, postings, candidates, job applications, prospects, referrals, candidate pools, job offers, hiring teams, career sites, background checks and assessments - across REST APIs (recruitingJobRequisitions, recruitingCandidates, recruitingJobApplications, recruitingJobOffers, recruitingCEJobRequisitions), HCM Data Loader files (JobRequisition, Candidate, CandidateJobApplication, CandidatePool, Prospect, Referral, JobOffer) and the IRC_ tables. Use whenever someone loads or reads requisitions or applicants by API or HDL, builds a job board, career site or screening partner integration, writes SQL or BIP on applications, phases or time to fill, or uploads an applicant tracking extract to profile it or judge load-readiness. Triggers include ORC, Taleo, applicant, candidate selection process, job posting, offer letter. Not for purchase requisitions, or hiring steps after the offer is accepted.
---

# Fusion recruiting management

Recruiting in three views: **REST** resources, **HDL** objects and the `IRC_*` **tables**.
Work out which one the task needs, then load only that file.

## Load what the task needs

| Task | Read |
|---|---|
| Which table / HDL component / REST resource holds X | `references/crosswalk.md` |
| Requisitions, candidates, applications or partners by REST | `references/rest-guide.md` |
| Build or debug an HDL file | `references/hdl-guide.md` |
| Write SQL or a BIP data model on recruiting | `references/sql-guide.md` |
| Profile an applicant tracking extract, check load-readiness | `references/profiling-recruiting.md` |
| Lessons from past projects (none so far) | `references/learnings.md` |

Don't open the `.jsonl` files whole. Look up one record at a time:

```bash
python scripts/fusion.py find offer                            # search all three layers
python scripts/fusion.py rest recruitingJobRequisitions        # methods, finders, fields
python scripts/fusion.py hdl CandidateJobApplication           # attributes in Oracle's examples
python scripts/fusion.py table IRC_SUBMISSIONS date            # key, or columns matching a word
python scripts/fusion.py check POST recruitingCandidates body.json  # validate a body before sending
```

The script is offline and sends nothing. Without Python, search the files for one line:
`references/rest/*.jsonl` by `"r":"recruiting`, `references/tables/*.jsonl` by `"t":"IRC_`,
`references/hdl/components.jsonl` by `"c":"`.

## REST or HDL?

| Situation | Use |
|---|---|
| One requisition or candidate from another system | REST `recruitingJobRequisitions`, `recruitingCandidates` |
| Show open jobs on your own site | REST `recruitingCEJobRequisitions` (read) |
| Take applications from a partner job site | REST `recruitingJobSiteJobApplications` |
| Move or withdraw one application | REST actions on `recruitingJobApplications` |
| Return screening or assessment results | REST `bcCandidateResults`, `recruitingCandidateAssessmentResults` |
| Migrate requisitions, candidates, open applications, pools | HDL |
| Create offers in bulk | HDL: job offer, worker, salary and offer letter together |

## Rules that hold in every layer

1. **An application is called a submission in the tables.** `IRC_SUBMISSIONS` joins a candidate to a requisition.
2. **Phase and state drive everything.** They come from the candidate selection process, and moves follow its rules. You
   can't jump past a mandatory phase by any route.
3. **Requisitions have their own phases and states,** and many moves between them aren't allowed.
4. **A candidate is a person.** `PERSON_ID` leads to the same person tables as workers. An internal candidate is a worker:
   load them with the worker file, never with the candidate file.
5. **Bring open applications only.** Oracle advises against loading history, and applications with offers can't be loaded.
6. **Accepted offers at cutover become new hires or pending workers,** not offers.
7. **Loading can send messages.** Invitations, confirmations and alerts reach real applicants. Check before each load.
8. Field lists come from Oracle's published docs. Flexfields and pod changes aren't in them: use `GET .../describe`
   (REST) or *View Business Objects* (HDL). A name marked † comes from general Fusion knowledge, not those docs: check it.

## Safety

- **Applicant data is protected personal data,** and many applicants never agreed to a migration. Ask which consent and
  retention rules apply before moving anyone. Never show diversity, disability or veteran answers beside a name.
- Don't score, rank or reject candidates. Report counts and gaps, and leave selection to people.
- Before anything that writes to a pod, show the request, name the pod, and get a yes.
- Never write credentials into a command or file. SQL here is read-only.
