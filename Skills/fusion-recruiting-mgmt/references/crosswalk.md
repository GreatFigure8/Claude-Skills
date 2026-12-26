# Crosswalk: HDL component, table, REST resource

| Object | HDL | Table | REST |
|---|---|---|---|
| Requisition | `JobRequisition` | `IRC_REQUISITIONS_B`, `IRC_REQUISITIONS_TL` | `recruitingJobRequisitions` |
| Posting | `PostingDetails` | `IRC_PUBLISHED_JOBS` | `recruitingJobRequisitions/publishedJobs`, read only |
| Hiring team | `HiringTeam` | `IRC_TEAM_MEMBERS` | `recruitingJobRequisitions/collaborators` |
| Other locations | `OtherLocation`, `OtherWorkLocation` | `IRC_REQ_LOCATIONS`, `IRC_REQ_WORK_LOCATIONS` | `otherLocations`, `otherWorkLocations` under the requisition |
| Requisition languages | `Language` | `IRC_REQ_LANGUAGES` | `recruitingJobRequisitions/languages` |
| Candidate, external | `Candidate` and children | `IRC_CANDIDATES`, `PER_ALL_PEOPLE_F` | `recruitingCandidates` |
| Candidate name | `CandidateName` | `PER_PERSON_NAMES_F` | `recruitingCandidates` |
| Email, phone | `CandidateEmail`, `CandidatePhone` | `IRC_CAND_EMAIL_ADDRESS_V`, `IRC_CAND_PREFERRED_PHONE_V` | `recruitingCandidates`, `recruitingCandidates/candidatePhones` |
| Education, experience, licenses | `CandidateProfile` | talent profile tables | children of `recruitingCandidates` |
| Preferences | `CandidatePreference`, `CandidatePreferredLocation` | `IRC_CAND_PREFERENCES`, `IRC_CAND_PREF_LOCATIONS` | `recruitingCandidates/workPreferences` |
| Job application | `CandidateJobApplication` | `IRC_SUBMISSIONS` | `recruitingJobApplications`: read, and actions |
| Answers | `QuestionnaireResponse`, `QuestionResponse` | not in this set | `questionnaireResponses` under the site resources |
| Phase, state | `CurrentPhaseCode`, `CurrentStateCode` | `IRC_PHASES_VL`, `IRC_STATES_VL` | `phaseId`, `stateId` in the move action |
| Candidate pool, member | `CandidatePool`, `CandidatePoolMember` | `IRC_POOLS_V`, `IRC_CAND_POOL_MEMBERS` | none here |
| Prospect | `Prospect`, `ProspectInteraction` | `IRC_PROSPECTS` | `recruitingUIProspects/action/createProspects` |
| Referral | `Referral` | `IRC_RF_REFERRALS` | `recruitingCEReferrals` |
| Interaction | `CandidateInteraction` | `IRC_INTERACTIONS` | none here |
| Where a candidate came from | `Source`, `SourceMedium` | `IRC_SOURCE_TRACKING`, `IRC_DIMENSION_DEF_B` | `SourceName`, `SourceMedium` |
| Interview | `RequisitionInterviewSchedule` | `IRC_IS_SCHEDULES_B`, `IRC_IS_INTERVIEWS` | see `find interview` |
| Offer | `JobOffer`, `JobOfferTeam`, `JobOfferLetter` | `IRC_OFFERS` | `recruitingJobOffers` (read), `recruitingJobOfferActions` |
| Offer assignment | `WorkRelationship`, `WorkTerms`, `Assignment` | `PER_ALL_ASSIGNMENTS_M` | none here |
| Background check | `BackgroundCheckConfiguration` for setup | `IRC_BC_CAND_SCREENINGS`, `IRC_BC_CAND_RESULTS` | `bcCandidateDetails`, `bcCandidateResults` |
| Assessment | `AssessmentConfiguration` for setup | `IRC_ASMT_RESULTS` | `recruitingCandidateAssessmentResults` |
| Tax credit | `TaxCreditConfiguration` for setup | `IRC_TC_CAND_PKG_RESULTS` | `recruitingTaxCreditsCandidateResults` |
| Career site | none | `IRC_CX_SITES_B`, `IRC_CX_SITES_TL` | `recruitingCESites` |

## Three families of site resources

| Prefix | For |
|---|---|
| `recruitingCE…` | Oracle's external career site, or a custom site that works like it |
| `recruitingICE…` | The internal career site for employees |
| `recruitingJobSite…` | A partner's job site that sends in candidates and applications |

Don't mix them in one flow. Each keeps its own source tracking.

## Names that differ between layers

| Meaning | HDL | Table | REST |
|---|---|---|---|
| Application key | `RequisitionNumber` + `CandidateNumber` | `SUBMISSION_ID` | `JobApplicationId` |
| Title | `RequisitionTitle` | `TITLE` | `Title` |
| Openings | `NumberOfOpenings` | `NUMBER_TO_HIRE` | `NumberOfOpenings` |
| No limit on openings | `UnlimitedOpeningsFlag` | `UNLIMITED_HIRE_FLAG` | `UnlimitedOpenings` |
| Hiring manager | `HiringManagerPersonNumber` | `HIRING_MANAGER_ID` | `HiringManagerId` |
| Primary location | `PrimaryLocationName` | `GEOGRAPHY_ID` | `PrimaryLocationId` |
| Work location | `PrimaryWorkLocationCode` | `LOCATION_ID` | `PrimaryWorkLocationId` |
| Business justification | `BusinessJustification` | `JUSTIFICATION_CODE` | `BusinessJustification` |

**Two locations.** The primary location is a place on a map that candidates search by. The work location is the HR location
record. They come from different setups and aren't interchangeable.
