# Profiling a recruiting extract

Goal: say whether the data will load cleanly, and what the source shows about the hiring process. Skip what the file can't
support, and say so. **Report counts, not applicants.**

## 1. Detect before you profile

Parse with code. Read requisition, candidate and phone columns **as text**. Then say what the file is:

| Artifact | One row is | Feeds |
|---|---|---|
| Requisitions | one job opening | `JobRequisition` |
| Candidates | one applicant | `Candidate` and children |
| Applications | candidate and requisition | `CandidateJobApplication` |
| Status history | one move | Reading the process only: history can't be loaded |
| Offers | one offer | New hires or pending workers, if accepted |
| Résumé folder | one file | Attachments: match by candidate number, not by name |
| Sources | code and name | Source mapping |

A "requisition" file with items, suppliers or cost amounts is purchasing data. Say so and stop.

First reply: what the file is, row and candidate counts, the date range, and the findings that matter most.

## 2. Read the process from the data

- **Stages.** List statuses with counts, and order them by the dates people pass through them. Map each to a phase and state.
- **How many selection processes?** Compare the path for hourly, professional and campus jobs. Different paths mean
  different processes.
- **What is still alive.** Split applications into open, hired and dead. Often a small share needs to move.
- **Reasons.** List rejection reasons. Free text needs a mapping.
- **How old are the candidates?** Set the counts by last activity beside the retention rule.

## 3. Load-readiness checks

| Check | Fails when |
|---|---|
| Requisition number | missing or used twice |
| Manager and recruiter | not in the worker load, or already left |
| Job, organization, location | no match in Fusion |
| Requisition status | no phase and state to put it in, or canceled |
| Open but old | open for over a year with no applications: ask before loading |
| Candidate is an employee | the same email or ID is in the worker load: internal, so not in `Candidate.dat` |
| Email | missing, badly formed, or shared by several candidates |
| Same candidate twice | same email or phone under two numbers |
| Application links | requisition or candidate isn't in the load |
| Same application twice | one candidate, one requisition, two rows |
| Offer in progress | can't be loaded: finish it in the old system |
| Consent | no record of it, or past the retention date |
| Résumés | file missing, too large, or a type the pod refuses |

## 4. Verdict

Rate each area ready, ready after cleanup, blocked, or can't tell. Close with the decisions only the client can make, each
with who decides and what waits on it. The usual ones: the last day to apply in the old system, which candidates may be
kept, and who tells applicants about the change.
