# HDL guide: enrollments and personal benefits data

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## What each object lets you do

| Object | Create | Update | Delete |
|---|---|---|---|
| `ParticipantEnrollment` | yes | **no**: de-enroll, then enroll again | no |
| `DependentEnrollment` | yes | yes | no |
| `BeneficiaryEnrollment` | yes | yes | no |

You can't delete a wrong enrollment. Test with a handful of people first.

## Before you load enrollments

1. Workers, assignments, salaries, addresses and contacts are in and correct. Errors in them are hard to see later.
2. Every worker has a benefit relationship, starting on or after the hire date and on or before the life event.
3. Eligibility rules produce the choices you are about to load. Spot-check a few people.
4. **Leave certificates out of a conversion.** With them, finished enrollments can be suspended again.
5. Run participation evaluation **without** applying defaults. The number of started events must equal the number of
   people in your source. Fix every error here.
6. Beneficiary shares add up to 100% for primary, and 100% for contingent.
7. Leave the close-life-event attributes empty. Check the enrollments, then close the events with the process.

Use the default benefits relationship or the unrestricted one, not both.

## Enroll participants (after Oracle's example)

```
METADATA|ParticipantEnrollment|PersonNumber|ParticipantLastName|ParticipantFirstName|BenefitRelationship|LifeEvent|LifeEventOccuredDate|EffectiveDate
MERGE|ParticipantEnrollment|1001|Example|Pat|Default|New Hire|2027/01/04|2027/01/04
METADATA|CompensationObject|Program|Plan|Option|OriginalEnrollmentDate|PersonNumber|LineNumber
MERGE|CompensationObject|Example Benefits Program|Example Medical Plan|Employee Only|2024/01/01|1001|1
```

- Program, plan, option and life event names must match the pod exactly.
- `LineNumber` ties lines for one person together. Number them in order.
- `OriginalEnrollmentDate` keeps the legacy start date, which waiting-period and evidence rules may need.

**To change an election,** enroll in the new choice and name the old one on the same line:

```
METADATA|CompensationObject|Program|Plan|Option|OriginalEnrollmentDate|PersonNumber|DenrollPlan|DenrollOption|LineNumber
MERGE|CompensationObject|Example Benefits Program|Example Medical Plan|Waive Coverage|2027/01/04|1001|Example Medical Plan|Employee plus Family|1
```

`DenrollPlan` and `DenrollOption` are Oracle's own spelling.

## Dependents and beneficiaries

Load after the participant's enrollment.

```
METADATA|DependentEnrollment|PersonNumber|BenefitRelationship|EffectiveDate|LifeEvent|LifeEventOccuredDate
MERGE|DependentEnrollment|1001|Default|2027/01/04|New Hire|2027/01/04
METADATA|DesignateDependent|Plan|Program|Option|DependentPersonNumber|LineNumber|PersonNumber
MERGE|DesignateDependent|Example Medical Plan|Example Benefits Program|Employee plus Family|2001|1|1001
METADATA|BeneficiaryEnrollment|PersonNumber|BenefitRelationship|EffectiveDate|LifeEvent|LifeEventOccuredDate
MERGE|BeneficiaryEnrollment|1001|Default|2027/01/04|New Hire|2027/01/04
METADATA|DesignateBeneficiary|Plan|Program|Option|BeneficiaryPercentage|BeneficiaryPersonNumber|BeneficiaryType|LineNumber|PersonNumber
MERGE|DesignateBeneficiary|Example Life Plan|Example Benefits Program|1x Salary|100|2001|Primary|1|1001
```

- Each file has its own name: `DependentEnrollment.dat`, `BeneficiaryEnrollment.dat`. They are shown together only to save space.
- Dependents and beneficiaries need their own person number, so load them as contacts of the worker first.
- Dependent enrollment follows the life event date, not the effective date.
- For a trust or charity load `PersonBeneficiaryOrganization` first: `BnfTypCd` is `TTEE` for a trust, `ORG` for an organization.

## Other files

| File | Use |
|---|---|
| `PersonBenefitGroup` | Puts people in an existing group |
| `PersonBenefitBalance` | Amounts from outside, such as a legacy accumulator |
| `PersonHabits` | Tobacco, student, disability. Drives rates, so load it **before** evaluation (our advice) |
