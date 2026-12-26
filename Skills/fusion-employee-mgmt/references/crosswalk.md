# Crosswalk: HDL component, table, REST resource

The master list is the `Worker.dat` hierarchy. (People often call it employee.dat; the file must be named
`Worker.dat`.) REST paths below omit `/child/` and IDs; get the full path with
`python scripts/fusion.py rest <path>`.

**†** = the component exists in Oracle's guide by name, but no published example shows the file
discriminator. Confirm the spelling in *View Business Objects* before using it.

## Person side

| HDL component | Main table | REST | Dated |
|---|---|---|---|
| `Worker` | `PER_PERSONS` (birth data), `PER_ALL_PEOPLE_F` (person number) | `workers` | yes |
| `PersonName` | `PER_PERSON_NAMES_F` | `workers/names` | yes |
| `PersonLegislativeData` | `PER_PEOPLE_LEGISLATIVE_F` | `workers/legislativeInfo` | yes |
| `PersonEmail` † | `PER_EMAIL_ADDRESSES` | `workers/emails` | from/to |
| `PersonPhone` † | `PER_PHONES` | `workers/phones` | from/to |
| `PersonAddress` † | `PER_PERSON_ADDR_USAGES_F` + `PER_ADDRESSES_F` | `workers/addresses` | yes |
| `PersonNationalIdentifier` † | `PER_NATIONAL_IDENTIFIERS` | `workers/nationalIdentifiers` | no |
| `PersonCitizenship` † | `PER_CITIZENSHIPS` | `workers/citizenships` | from/to |
| `PersonPassport` † | `PER_PASSPORTS` | `workers/passports` | no |
| `PersonVisa` † | `PER_VISAS_PERMITS_F` | `workers/visasPermits` | yes |
| `PersonEthnicity` † | `PER_ETHNICITIES` | `workers/ethnicities` | no |
| `PersonReligion` † | `PER_RELIGIONS` | `workers/religions` | no |
| `PersonDriversLicence` † | `PER_DRIVERS_LICENSES` | `workers/driverLicenses` | from/to |
| Disability † (check for a separate file) | `PER_DISABILITIES_F` | `workers/disabilities` | yes |
| `PersonImage` † | `PER_IMAGES` | `workers/photos` | no |
| `ExternalIdentifier` | `PER_EXT_APP_IDENTIFIERS` | `workers/externalIdentifiers` | from/to with time |
| `PersonDeliveryMethod` † | `PER_PERSON_DLVRY_METHODS` | `workers/otherCommunicationAccounts` is the nearest; compare fields first | from/to |
| Worker Extra Information † | `PER_PEOPLE_EXTRA_INFO_F` | `workers/workersEFF` | yes |
| User Information †, Person User Manual Roles † (create only) | `PER_USERS`, `PER_USER_ROLES` | `userAccounts` | no |

## Employment side

| HDL component | Main table | REST | Dated |
|---|---|---|---|
| `WorkRelationship` | `PER_PERIODS_OF_SERVICE` | `workers/workRelationships` + actions | start/end |
| `WorkTerms` | `PER_ALL_ASSIGNMENTS_M`, terms rows (`ASSIGNMENT_TYPE` = `ET`) | none: Fusion maintains it | yes |
| `Assignment` | `PER_ALL_ASSIGNMENTS_M` | `workers/workRelationships/assignments` | yes |
| `AssignmentSupervisor` | `PER_ASSIGNMENT_SUPERVISORS_F` | `.../assignments/managers` | yes |
| `AssignmentWorkMeasure` † (FTE, headcount) | `PER_ASSIGN_WORK_MEASURES_F` | `.../assignments/workMeasures` | yes |
| `AssignmentGradeSteps` † | `PER_ASSIGN_GRADE_STEPS_F` | `.../assignments/gradeSteps` | yes |
| `AssignmentExtraInfo` † | `PER_ASSIGNMENT_EXTRA_INFO_M` | `.../assignments/assignmentsEFF` | yes |
| `Contract` | `PER_CONTRACTS_F` | `workers/workRelationships/contracts` | yes |
| `SeniorityDate` (V3, update only) | `PER_SENIORITY_DATES_F` | `employmentTeamSeniorityDates`, read only | yes |
| `SeniorityHour` | `PER_SENIORITY_HOURS` | none | from/to |
| `WorkingHourPattern` | `PER_WORKING_HOUR_PATTERNS_F` | none | yes |
| `AssignmentEligibleJob` | `PER_ASG_ELIGIBLE_JOBS` | none | from/to |

"None" means none among the resources in this skill's release of Oracle's HCM REST spec. Those need HDL.

## Related objects, loaded from their own files

| Object | HDL | Table | REST |
|---|---|---|---|
| Contacts and dependents | Contact † | `PER_CONTACT_RELSHIPS_F`, plus the person tables | `hcmContacts` |
| Document records | `DocumentsOfRecord`, `DocumentAttachment` | `HR_DOCUMENTS_OF_RECORD` | `documentRecords` |
| Areas of responsibility | see Oracle's guide | `PER_ASG_RESPONSIBILITIES` | `areasOfResponsibility` |
| User updates | `User`, `UserRole` | `PER_USERS`, `PER_USER_ROLES` | `userAccounts` |
| Checklists | `AllocateChecklist` family | not covered | not covered |
| Source keys | set by every load | `HRC_INTEGRATION_KEY_MAP` | none |

## Same field, different name

| Meaning | REST | HDL | Column |
|---|---|---|---|
| Hire date | `StartDate` (work relationship) | `DateStart` | `PER_PERIODS_OF_SERVICE.DATE_START` |
| Termination date | `terminationDate` (action) / `TerminationDate` (read) | `ActualTerminationDate` | `ACTUAL_TERMINATION_DATE` |
| Gender | `Gender` | `Sex` | `PER_PEOPLE_LEGISLATIVE_F.SEX` |
| Department | `DepartmentName`, `DepartmentId` | `DepartmentName`, `OrganizationId` | `ORGANIZATION_ID` |
| Business unit | `BusinessUnitName`, `BusinessUnitId` | `BusinessUnitShortCode`, `BusinessUnitId` | `BUSINESS_UNIT_ID` |
| Line manager | `ManagerAssignmentNumber` | `ManagerAssignmentNumber` | `MANAGER_ID`, `MANAGER_ASSIGNMENT_ID` |
| Business title | `AssignmentName` | `AssignmentName` | `ASSIGNMENT_NAME` |
| Person type | `UserPersonType` | `PersonTypeCode` | `PERSON_TYPE_ID` |
| Adjusted service date | `EnterpriseSeniorityDate` | `EnterpriseSeniorityDate` | `ADJUSTED_SVC_DATE` |
| Original hire date | not on `workers` | not in Oracle's examples; check the pod | `ORIGINAL_DATE_OF_HIRE` |
