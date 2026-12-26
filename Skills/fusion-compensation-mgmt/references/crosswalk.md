# Crosswalk: HDL component, table, REST resource

| Object | HDL | Table | REST |
|---|---|---|---|
| Salary | `Salary` | `CMP_SALARY` | `salaries`: create, change, delete |
| Reason components (merit 2%, promotion 3%) | `SalaryComponent` | `CMP_SALARY_COMPONENTS` | `salaries/salaryComponents` |
| Simple components | `SalarySimpleComponent` | `CMP_SALARY_SIMPLE_COMPNTS` | `salaries/salarySimpleComponents` |
| Pay rate components | `SalaryPayRateComponent` | `CMP_SALARY_PAY_COMPONENTS` | `salaries/salaryPayRateComponents` |
| Salary basis | `SalaryBasis` | `CMP_SALARY_BASES` (`CMP_SALARY_BASES_VL` to read) | `salaryBasisLov`, read only |
| Basis simple components | `SalaryBasisSimpleComponent` | `CMP_BASIS_SIMPLE_COMPONENTS` | none |
| Basis pay rates | `SalaryBasisPayRate` | `CMP_BASIS_PAY_RATES` | none |
| Range differential | `SalaryRangeDifferential`, `SalaryRangeDifferentialValue` | not in this skill's table set | none |
| Rate definitions | not in this skill | `PAY_RATE_DEFINITIONS_F`, `PAY_RATE_VALUES` | none |
| Grade rate used for ranges | workforce structures | `PER_RATES_F`, `PER_RATE_VALUES_F` | `gradeRates`, read only |
| Stock grants | none | not in this skill's table set | `compensationStockProfiles` |

## Names that differ between layers

| Meaning | HDL | REST | Table |
|---|---|---|---|
| Whose salary | `AssignmentNumber` or `AssignmentId(SourceSystemId)` | `AssignmentId` | `ASSIGNMENT_ID` (`PERSON_ID` too) |
| Start and end | `DateFrom`, `DateTo` | `DateFrom`, `DateTo` | `DATE_FROM`, `DATE_TO` |
| Basis | `SalaryBasisName` | `SalaryBasisId` | `SALARY_BASIS_ID` |
| Amount | `SalaryAmount` | `SalaryAmount` | `SALARY_AMOUNT` |
| Annual, at actual FTE | calculated | `AnnualSalary` | `ANNUAL_SALARY` |
| Annual, at full time | calculated | `AnnualFullTimeSalary` | `ANNUAL_FT_SALARY` |
| Why it changed | `ActionCode`, `ActionReasonCode` | `ActionId`, `ActionReasonId` | `ACTION_ID`, `ACTION_REASON_ID` |
| Next review | `NextSalReviewDate` | see `fusion.py rest salaries` | `NEXT_SAL_REVIEW_DATE` |

Four kinds of salary basis: the amount entered directly, with reason components, with simple components, or
with pay rates. `SALARY_BASIS_TYPE` and `COMPONENT_USAGE` tell you which. Send only the children that match.
