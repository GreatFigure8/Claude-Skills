# REST guide: talent

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest <resource>`.
Oracle publishes a request example for `checkInDocuments` only. The other bodies here follow the schema: prove one in a
test pod before relying on it.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- Page with `limit` and `offset` until `hasMore` is false.
- Keys ending in `UniqID` are long hash strings. Take them from the `self` link, never build one.
- Access follows the caller's role. An employee, a manager and an HR specialist see different documents, so an empty list
  can mean no access.

## Read

```
GET talentPersonProfiles?finder=findEligibleSections;PersonId=300100001,SysEffectiveDate=2027-01-31
GET performanceEvaluations?finder=findByPerformanceEvaluationAttr;LatestPerformanceDocument=Y&expand=Roles&onlyData=true
GET performanceGoals?finder=findByGoalId;GoalId=300100900
GET developmentIntents?finder=findByPersonId;PersonId=300100001
GET contentItemsLov?finder=findActiveContentItemByDate;ContentTypeId=125,Name=Example License,DateFrom=2027-01-01
GET ratingLevelsLOV?finder=findByRatingModelCode;RatingModelCode=EXAMPLE_MODEL
```

`performanceEvaluations`, `performanceGoals` and `givenFeedbacks` are read only.

## Check-in (after Oracle's example)

`POST checkInDocuments`

```json
{
  "CheckInTemplateName": "Example Check-In Template",
  "ReviewPeriodName": "2027 Review Period",
  "ManagerPersonNumber": "1002",
  "PersonNumber": "1001",
  "AssignmentNumber": "E1001",
  "DocumentName": "January check-in",
  "CheckInDate": "2027-01-29"
}
```

The person, assignment and review period can't be changed later. The worker must be eligible for the template.

## Goal plan

`POST goalPlans`

```json
{
  "GoalPlanName": "2027 Example Goal Plan",
  "GoalPlanExternalId": "GP_2027",
  "GoalPlanTypeCode": "ORA_HRG_WORKER",
  "StartDate": "2027-01-01",
  "EndDate": "2027-12-31",
  "ReviewPeriodId": 300100800,
  "EnableWeightingFlag": true
}
```

A new plan has no people. Set the population with the children `perfGoalIncludedWorkers`, `perfGoalExcludedWorkers` and
`perfGoalEligibilityProfiles`, then submit the plan in the pages or with `goalPlans/action/essProcessTrigger`.

## Library goal

`POST libraryGoals`

```json
{
  "GoalName": "Complete safety training",
  "Description": "Finish the yearly safety course",
  "GoalExternalId": "LG_SAFETY",
  "StartDate": "2027-01-01",
  "TargetCompletionDate": "2027-12-31"
}
```

## Add a license to a profile

Read the profile with `expand=certificationSections` first. You need the profile key and the section key.

`POST talentPersonProfiles/{talentPersonProfilesUniqID}/child/certificationSections/{certificationSectionsUniqID}/child/certificationItems`

```json
{
  "LicenseOrCertificate": "Example Forklift License",
  "CertificateNumber": "EX-1001",
  "IssueDate": "2027-01-15",
  "ExpirationDate": "2030-01-14",
  "Country": "US"
}
```

Languages, degrees, honors and competencies work the same way under their own section. The section must be active in the
pod's profile type.

## Ratings

`talentRatings` is the parent. The children `performanceRatings`, `riskOfLosses`, `careerPotential` and
`nBoxCellAssignments` hold the values, and send a level's code or ID from the pod's rating model.

## Before and after

1. Read what exists. Show the change, and get a yes.
2. `python scripts/fusion.py check POST checkInDocuments body.json`
3. Send, then read the record back.
4. A timeout isn't a failure. Read before retrying, or you create a second document.
