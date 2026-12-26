# Crosswalk: HDL object, table, REST resource

**†** = Oracle's guide describes the object, but its published examples don't show enough of the line to confirm every
name. Check *View Business Objects* before using it.

| Object | HDL file: components | Main tables | REST | By REST you can |
|---|---|---|---|---|
| Job family | `JobFamily.dat`: `JobFamily` | `PER_JOB_FAMILY_F` | `jobFamilies` | read |
| Job | `Job.dat`: `Job`, valid grades †, extra info †, legislative info † | `PER_JOBS_F`, `PER_JOBS_F_TL`, `PER_VALID_GRADES_F`, `PER_JOB_EXTRA_INFO_F`, `PER_JOB_LEG_F` | `jobs`, `jobs/validGrades` | read |
| Grade and steps | `Grade.dat`: `Grade`, `GradeStep` † | `PER_GRADES_F`, `PER_GRADES_F_TL`, `PER_GRADE_STEPS_F`, `PER_GRADE_STEPS_F_TL` | `grades`, `grades/steps` | read |
| Grade ladder and step rates | `GradeLadder.dat`: `GradeLadder`, grades in ladder †, step rate †, step rate value † | `PER_GRADE_LADDERS_F`, `PER_GRADES_IN_LADDERS_F`, `PER_RATES_F`, `PER_RATE_VALUES_F` | `gradeLadders` | read |
| Progression ladder | `ProgressionGradeLadder`, `GradesInProgressionLadder`, `ProgressionStepRate`, `ProgressionStepRateValue` | the same ladder and rate tables | `gradeLadders` | read |
| Grade rate | `GradeRate.dat`: `GradeRate`, values †; or `ProgressionGradeRate`, `ProgressionGradeRateValue` | `PER_RATES_F`, `PER_RATE_VALUES_F` | `gradeRates`, `gradeRates/rateValues` | read |
| Position | `Position.dat`: `Position`, valid grades †, extra info † | `HR_ALL_POSITIONS_F`, `HR_ALL_POSITIONS_F_TL`, `PER_VALID_GRADES_F`, `PER_POSITION_EXTRA_INFO_F`, `PER_POSITION_LEG_F` | `positions`, `positions/validGrades` | read |
| Position hierarchy | `PositionHierarchy` | `PER_POSITION_HIERARCHY_F` | none | - |
| Position budget | `PositionBudget` | `PER_POSITION_BUDGETS` | none | - |
| Location | `Location.dat`: `Location`, `LocationOtherAddress`, `LocationExtraInfo`, `LocationLegislative` | `PER_LOCATIONS`, `PER_LOCATION_DETAILS_F`, `PER_LOCATION_DETAILS_F_TL`, `PER_LOC_ADDRESS_USAGES_F`, `PER_ADDRESSES_F` | `locationsV2` | **create, change, delete** |
| Department, division, other org | `Organization.dat`: `Organization`, `OrgUnitClassification` | `HR_ALL_ORGANIZATION_UNITS_F`, `HR_ORGANIZATION_UNITS_F_TL`, `HR_ORG_UNIT_CLASSIFICATIONS_F`, `HR_ORGANIZATION_INFORMATION_F`; `PER_DEPARTMENTS` to read departments | `organizations` | read |
| Department tree | `DepartmentTree`, `DepartmentTreeVersion`, `DepartmentTreeNode` | `PER_ORG_TREE_NODE` is the organization tree; check the pod for the department tree's own table | `departmentTreeNodesLOV` | read |
| Organization tree | `OrganizationTree`, `OrganizationTreeVersion`, `OrganizationTreeNode` | `PER_ORG_TREE_NODE` | `organizationTreeNodesLOV` | read |
| Translations | `JobTranslation`, `GradeTranslation`, `PositionTranslation`, `LocationTranslation`, `OrganizationTranslation` and so on | the `_TL` tables | none | - |

"Read" is what Oracle's current HCM REST spec offers. Check again with `python scripts/fusion.py list` after a
skill refresh, and with `/describe` on the pod.

## Names that differ between layers

| Meaning | HDL | REST | Table |
|---|---|---|---|
| Reference data set | `SetCode` | `SetId`; `SetCode` on `locationsV2` | `SET_ID`, name in `FND_SETID_SETS` |
| Location code | `LocationCode` | `LocationCode` | `PER_LOCATIONS.INTERNAL_LOCATION_CODE` |
| Department on a position | see *View Business Objects* | `DepartmentId` | `HR_ALL_POSITIONS_F.ORGANIZATION_ID` |
| Position headcount | see *View Business Objects* | `HeadCount` | `HR_ALL_POSITIONS_F.MAX_PERSONS` |
| Ceiling step | on the grade | `grades/steps` | `PER_GRADES_F.CEILING_STEP_ID` |
| Rate minimum, midpoint, maximum | `MinimumAmount`, `MidValueAmount`, `MaximumAmount` (progression rate) | `gradeRates/rateValues` | `PER_RATE_VALUES_F.MINIMUM`, `MID_VALUE`, `MAXIMUM` |
| Fusion ID to source key | `SourceSystemOwner` + `SourceSystemId` | none | `HRC_INTEGRATION_KEY_MAP` |
