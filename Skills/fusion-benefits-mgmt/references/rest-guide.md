# REST guide: benefits

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest <resource>`.
Oracle publishes the fields but **no request example** for these resources, so the bodies below follow the schema.
Prove one in a test pod before relying on it.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- Page with `limit` and `offset` until `hasMore` is false. An empty list can mean no access to that person's benefits.
- Give the effective date in the finder. Without it you get today, and next year's open enrollment elections look missing.

## Read

```
GET benefitEnrollments?finder=findByPerson;ParticipantPersonId=300100001,effectiveDate=2027-01-31&expand=costs,dependents
GET benefitEnrollmentOpportunities?finder=findByPersonNumber;PersonNumber=1001
GET benefitPlansLOV?finder=findByName;Name=Example Medical Plan,SysEffectiveDate=2027-01-31
GET lifeEventsLOV?finder=findByName;LifeEventName=New Hire,SysEffectiveDate=2027-01-31
```

- `benefitEnrollments` is read only. To enroll someone use HDL or the pages.
- `benefitEnrollmentOpportunities` shows whether a person has an open event and until when. Check it first when someone
  "can't enroll".
- `benefitPlansComparison` returns the plan comparison shown to workers.

## Benefit groups

`POST benefitGroups`

```json
{
  "BenefitGroupName": "Example Executives",
  "BenefitGroupDescription": "Senior leaders, all entities"
}
```

This creates the group, not its members. Add people with `PersonBenefitGroup.dat`, or on the person's benefits page.

## Year periods

`POST benefitYearPeriods`

```json
{
  "PeriodType": "CALENDAR",
  "StartDate": "2028-01-01",
  "EndDate": "2028-12-31"
}
```

`CALENDAR` stands in for the pod's own code: read an existing row for the right one. A missing year period is a common
reason that no choices appear for next year. `benefitYearPeriods/action/generateMultipleYearPeriods` makes several.

## Eligibility

- `eligibilityObjects` links something (`SourceObjectName`, `SourceObjectKey`, `SourceObjectValue`) to eligibility
  profiles through `eligibilityObjectProfiles`. `MandatoryFlag` means the profile must pass.
- `eligibilityObjectResults` holds the outcome per person. Writing one overrides the rules until `OverrideThruDate`:
  only on a clear request, and say when it ends.

## Calculators

`dependentCareFsaCalculator`, `healthCareFsaCalculator` and `healthSavingsAccountCalculator` serve Oracle's planning pages.
Their figures are estimates, not advice.

## Before and after

1. Read what exists. Show the change, and get a yes.
2. `python scripts/fusion.py check POST benefitGroups body.json`
3. Send, then read back on the effective date.
4. A timeout isn't a failure. Read before retrying.
