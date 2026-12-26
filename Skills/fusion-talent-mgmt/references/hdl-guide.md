# HDL guide: talent

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## Load order

1. Workers and assignments. Talent profiles are created with the worker, unless that was switched off for migration.
2. Rating models, content items and review periods.
3. Profile items: licenses, languages, degrees, competencies.
4. Goal plans, then goals, then goal plan sets.
5. Performance documents, then participants, then ratings. Check-ins after the template exists.
6. Talent pools, succession plans, then talent review meetings, which can refer to both.

## Content items

Oracle delivers spreadsheet templates for licenses, degrees, languages, competencies, honors, establishments and more.
Prefer them over a hand-built `ContentItem.dat`: they apply the checks of each content type. Library goals are content items
too, with `ContextName` set to `GOAL`.

## Profile items on an existing profile

The template name of each section in the profile type matches the component name: the *Degrees* section uses *Education*, so
load `TalentEducation`. Only sections that are active there can be loaded.

```
METADATA|EnhancedTalentProfile|ProfileCode
MERGE|EnhancedTalentProfile|PERS_300100001
METADATA|TalentEducation|ProfileCode|SectionContext|DateFrom|ContentItemName
MERGE|TalentEducation|PERS_300100001|PERSON_DEGREE|2019/05/31|Bachelor of Science
```

Profiles made by the application have codes you didn't choose. Read `PROFILE_CODE` from `HRT_PROFILES_B`, or get the source
keys with the *Integration Object User Key Map* extract.

## New profile with a license (legacy load)

Only for workers without a profile.

```
METADATA|EnhancedTalentProfile|SourceSystemOwner|SourceSystemId|ProfileCode|PersonNumber|ProfileTypeCode|ProfileStatusCode|ProfileUsageCode|Description|Summary
MERGE|EnhancedTalentProfile|LEGACY|PROF_1001|Pers_1001|1001|PERSON|A|P|Talent profile for 1001|Talent profile for 1001
METADATA|TalentCertification|SourceSystemOwner|SourceSystemId|ProfileId(SourceSystemId)|SectionContext|ContentItemId(SourceSystemOwner)|ContentItemId(SourceSystemId)|DateFrom|IsLinkedIn|CertificationNumber
MERGE|TalentCertification|LEGACY|CERT_1001_1|PROF_1001|PERSON_CERTIFICATION|LEGACY|FORKLIFT|2026/02/01|N|EX-1001
```

To send back a license check from a verification firm, use `TalentCertification` with `ProfileId`, `CertificationId`,
`ExternalPartyVerified`, `LastVerifiedBy` and `LastVerifiedOn`. `ExternalPartyVerified` is `Y` whatever the outcome.

## Goals

| Kind | Needs a goal plan | Notes |
|---|---|---|
| Worker performance goal | yes | Assignment needed |
| Worker development goal | no | One measurement at most |
| Organization goal | yes | The line manager owns it |
| Template goal | yes | Used in goal plans |

```
METADATA|Goal|SourceSystemId|SourceSystemOwner|GoalName|Description|StartDate|TargetCompletionDate|WorkerPersonNumber|WorkerAssignmentNumber|StatusCode|GoalSourceCode|AllowKeyAttrUpdateFlag|IncludeInPerfdocFlag|AssignedByPersonNumber
MERGE|Goal|GOAL_1001_1|LEGACY|Shorten month-end close|Close in five days|2027/01/01|2027/12/31|1001|E1001|Not started|HR|Y|Y|1002
METADATA|GoalPlanGoal|SourceSystemId|SourceSystemOwner|GoalId(SourceSystemId)|GoalPlanName|GoalPlanStartDate|GoalPlanEndDate|PriorityCode
MERGE|GoalPlanGoal|GPG_1001_1|LEGACY|GOAL_1001_1|2027 Example Goal Plan|2027/01/01|2027/12/31|MEDIUM
```

- `GoalVersionTypeCode` can only be `ACTIVE`. Approvals don't run. Settle pending goal transactions first.
- Naming a library goal doesn't copy it. Supply every value yourself.
- `AllowDelGoalFlag` isn't Y or N here: Oracle uses `ORA_MGR_DEL_GOAL` and `ORA_EMP_MGR_DEL_GOAL`.

## Goal plans

```
METADATA|GoalPlan|GoalPlanExternalId|GoalPlanName|GoalPlanTypeCode|GoalPlanActiveFlag|EnableWeightingFlag|StartDate|EndDate|EnforceGoalWeightFlag|GoalAccessLevelCode|IncludeInPerfdocFlag|ReqSubmittedByPersonNumber|RequestSubmissionDate|ReviewPeriodName
MERGE|GoalPlan|GP_2027|2027 Example Goal Plan|ORA_HRG_WORKER|A|Y|2027/01/01|2027/12/31|Y|HR specialist and manager|N|1002|2026/12/15|2027 Review Period
```

- Loading a plan doesn't assign it. Schedule the assignment, or load `GoalPlanAssignment`.
- With `IncludeInPerfdocFlag` set to `Y` you must also load `GoalPlanDocTypes`.
- Don't delete a plan that people already have. `GoalPlanGoal` and `GoalPlanAssignment` aren't deleted with the plan: delete
  them first.

## Performance documents

`Operation` decides what the line does. The template period must exist.

| Operation | Needs |
|---|---|
| `ORA_CREATE_PD` | the template period and the assignment |
| `ORA_COMPLETE_PD` | a document not completed or canceled |
| `ORA_CANCEL_PD` | a document not canceled |
| `ORA_REOPEN_PD` | a completed or canceled document |
| `ORA_RESTORE_PD`, `ORA_DELETE_PD` | a canceled document |
| `ORA_ADD_PARTICIPANT` | an existing document |
| `ORA_RATING_PD` | an existing document |

```
METADATA|PerfDocComplete|AssignmentNumber|CustomaryName|StartDate|EndDate|Operation|ManagerAssignmentNumber
MERGE|PerfDocComplete|E1001|2027 Annual Review|2027/01/01|2027/12/31|ORA_CREATE_PD|E1002
```

One action per file: you can't create a document and add its participants in the same `.dat`. For ratings, send
`ORA_RATING_PD` with `RatingsAndComments` lines that name the section and the participant's role.

## Succession plans and pools

```
METADATA|SuccessionPlan|SourceSystemOwner|SourceSystemId|PlanName|PlanType|Status|AccessTypeCode|JobCode|JobSetCode
MERGE|SuccessionPlan|LEGACY|SP_CTRL|Controller succession|JOB|ACTIVE|PRIVATE|CONTROLLER|COMMON
METADATA|SuccessionPlanOwner|SourceSystemOwner|SourceSystemId|PlanId(SourceSystemId)|OwnerTypeCode|PlanOwnerPersonNumber
MERGE|SuccessionPlanOwner|LEGACY|SPO_CTRL|SP_CTRL|ADMINISTRATOR|1002
METADATA|SuccessionPlanCandidate|SourceSystemOwner|SourceSystemId|PlanId(SourceSystemId)|PlanCandidatePersonNumber|Status|CandidateReadiness
MERGE|SuccessionPlanCandidate|LEGACY|SPC_CTRL_1001|SP_CTRL|1001|ACTIVE|READY_NOW
```

- **Check `AccessTypeCode` on every plan.** A public plan is seen by more people than its owners expect (our advice).
- `TalentPool`: `PoolTypeCode` is always `TALENT`, and `Status` must be in the file.
- Review meetings: use source keys. The user key holds the person number, so you can't correct a wrong person without them.
