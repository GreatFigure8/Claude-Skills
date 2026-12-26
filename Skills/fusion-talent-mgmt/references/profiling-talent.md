# Profiling a talent extract

Goal: say whether the data will load cleanly, and what the source shows about how talent is managed. Skip what the file
can't support, and say so. **Report counts, not people's ratings.**

## 1. Detect before you profile

Parse with code. Read person, code and license number columns **as text**. Then say what the file is:

| Artifact | One row is | Feeds |
|---|---|---|
| Licenses, certifications | person and license | content items, then `TalentCertification` |
| Skills, competencies, languages | person and item | content items, then the matching component |
| Education | person and degree | degrees and schools, then `TalentEducation` |
| Goals | person and goal | `GoalPlan`, then `Goal` with `GoalPlanGoal` |
| Review results | person and review period | `PerfDocComplete`, or an attachment or rating if only the result matters |
| Succession or potential list | role and candidate | `SuccessionPlan`, `TalentPool` |
| Course completions | person and course | The learning area, not this one |

First reply: what the file is, row and person counts, the date range, and the findings that matter most.

## 2. Read the model from the data

- **The catalog.** List distinct items with counts. Group spelling variants. Expect a long tail typed once.
- **What a "license" is.** One table often mixes driving licenses, food and health certificates and labor cards. Split by type.
- **Rating scales.** Which values occur, in which years? A scale that changed needs two rating models or a mapping.
- **Where history stops being useful.** Ask how many years of reviews anyone will open.
- **Who has data.** Compare by location, job and worker type. State patterns as inferred.

## 3. Load-readiness checks

| Check | Fails when |
|---|---|
| Person exists | not in the worker load |
| Item in the catalog | no content item with that name and type |
| Section is active | the pod's person profile doesn't show that section |
| Same item twice | same person, item and start date |
| License dates | expires before it was issued, or no expiry where one is required |
| Expired licenses | decide: load, or leave behind |
| License number | lost leading zeros, or a number shared by several people |
| Rating level | not in the target rating model |
| Goal dates | outside the goal plan's period |
| Goal owner | no active assignment |
| Weights | don't add up to 100 |
| Review manager | left the company, so nobody can complete the document |
| Successor | has left, or is the person now in the role |

## 4. Verdict

Rate each area ready, ready after cleanup, blocked, or can't tell. Close with the decisions only the client can make,
each with who decides and what waits on it. The usual ones: how much review history to bring, who may see it, and who owns
the catalog afterwards.
