# Crosswalk: HDL component, table, REST resource

## Profiles and skills

| Object | HDL | Table | REST |
|---|---|---|---|
| Person profile | `EnhancedTalentProfile` | `HRT_PROFILES_B`, `HRT_PROFILES_TL` | `talentPersonProfiles` |
| Any item on a profile | one component per section | `HRT_PROFILE_ITEMS` | one child per section |
| License, certification | `TalentCertification` | same | `talentPersonProfiles/certificationSections/certificationItems` |
| Language | `TalentLanguage` | same | `talentPersonProfiles/languageSections/languageItems` |
| Degree | `TalentEducation` | same | `talentPersonProfiles/educationSections/educationItems` |
| Competency | `TalentCompetency` | same | `talentPersonProfiles/competencySections/competencyItems` |
| Honor, accomplishment | `TalentHonor`, `TalentAccomplishment` | same | `honorSections/honorItems`, `accomplishmentSections/accomplishmentItems` under the profile |
| Skill | `SkillsAssignment`, `CoreSkill` for core skills | `HRT_PROFILE_ITEMS`, `HRT_SKILLS_ASSIGNMENTS` | `talentPersonProfiles/publicSkills` |
| Model profile (job, position) | `EnhancedTalentProfile`, `TalentModelProfileExtraInfo`, `TalentProfileRelation` | `HRT_PROFILES_B`, `HRT_PROFILE_RELATIONS` | `profilesLov` |
| Catalog item | `ContentItem` | `HRT_CONTENT_ITEMS_B`, `HRT_CONTENT_ITEMS_TL` | `contentItemsLov` |
| Potential, risk of loss, performance rating | not in Oracle's examples | `HRT_PROFILE_ITEMS` | `talentRatings` and its children |

## Goals, performance, check-ins

| Object | HDL | Table | REST |
|---|---|---|---|
| Goal | `Goal` | `HRG_GOALS` | `performanceGoals` to read; `goalPlans/performanceGoals` to write |
| Library goal | `ContentItem` with context `GOAL` | `HRT_CONTENT_ITEMS_B` | `libraryGoals` |
| Goal plan | `GoalPlan` | `HRG_GOAL_PLANS_B`, `HRG_GOAL_PLANS_TL` | `goalPlans` |
| Goal in a plan | `GoalPlanGoal` | `HRG_GOAL_PLAN_GOALS` | `goalPlans/performanceGoals` |
| Who has the plan | `GoalPlanAssignment` | `HRG_GOAL_PLN_ASSIGNMENTS` | `goalPlanAssignees`: read and delete |
| Measure, task, alignment | `GoalMeasurement`, `GoalAction`, `GoalAlignment` | `HRG_GOAL_MEASUREMENTS`, `HRG_GOAL_ACTIONS`, `HRG_GOAL_ALIGNMENTS` | see `rest goalPlans` |
| Performance document | `PerfDocComplete` | `HRA_EVALUATIONS` | `performanceEvaluations`, read only |
| Participant | `Participant` | `HRA_EVAL_PARTICIPANTS` | `performanceEvaluations/Roles/Participants` |
| Section rating and comment | `RatingsAndComments` | `HRA_EVAL_RATINGS` | not here |
| Check-in | `CheckInDocument`, `DiscussionTopic` | `HRA_CHECK_IN_MEETINGS` | `checkInDocuments` |
| Anytime feedback | `CommonNote` | not in this set | not here |
| Requested feedback | none | `HRA_FEEDBACK_REQUEST`, `HRA_FEEDBACK_RESPONSE` | `givenFeedbacks`, read only |
| Questionnaire | `Questionnaire`, `Question`, `Answer` | `HRQ_QUESTIONNAIRES_B`, `HRQ_QUESTIONS_B` | `questionnaires`, `questions` |

## Succession and talent review

| Object | HDL | Table | REST |
|---|---|---|---|
| Succession plan | `SuccessionPlan` | `HRM_PLANS` | `successionPlansLOV` |
| Candidate | `SuccessionPlanCandidate` | `HRM_PLAN_CANDIDATES` | none here |
| Owner | `SuccessionPlanOwner` | `HRM_PLAN_OWNERS` | none here |
| External candidate | `SuccessionPlanExternalCandidate` | `HRM_PLAN_EXTERNAL_CANDIDATES` | `talentExternalCandidatesLOV` |
| Talent pool, member | `TalentPool`, `PoolMember` | `HRT_POOLS_B`, `HRT_POOL_MEMBERS` | `talentPoolsLOV` |
| Review meeting | `TalentReviewMeeting`, `Reviewee`, `Facilitator` | `HRR_MEETINGS`, `HRR_MEETING_REVIEWEES` | none here |
| Follow-up task | none | not in this set | `talentReviewTasks` |

## Names that differ between layers

| Meaning | HDL | Table | REST |
|---|---|---|---|
| Certificate number | `CertificationNumber` | `HRT_PROFILE_ITEMS` text column | `CertificateNumber` |
| License start | `DateFrom` | `DATE_FROM` | `IssueDate` |
| Goal progress | `PercentCompleteCode` | `PERCENT_COMPLETE_CODE` | `PercentCompletion` |
| Goal plan external key | `GoalPlanExternalId` | `GOAL_PLAN_EXT_ID` | `GoalPlanExternalId` |
| Performance document name | `CustomaryName` | `NAME` | see `rest performanceEvaluations` |
| Successor readiness | `CandidateReadiness` | `READINESS_CODE` | none |

**`HRT_PROFILE_ITEMS` is generic.** Its `ITEM_TEXT…`, `ITEM_NUMBER…` and `ITEM_DATE…` columns mean something different for
each content type. Read the mapping from the content type's setup before you trust a column.
