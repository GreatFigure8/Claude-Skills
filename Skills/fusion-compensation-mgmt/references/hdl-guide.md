# HDL guide: Salary.dat

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## Before you load

- The worker's employment and assignment exist, with a start on or before the salary's.
- The salary basis exists in the right legislative data group, spelled exactly as in the pod.
- For range checks, the assignment has a grade and that grade is in the basis's grade rate.
- For a basis with a payroll-period frequency, the assignment has a payroll.

## Load salaries (after Oracle's examples)

With source keys:

```
METADATA|Salary|SourceSystemOwner|SourceSystemId|AssignmentId(SourceSystemId)|DateFrom|SalaryAmount|SalaryBasisName|ActionCode|SalaryApproved|MultipleComponents
MERGE|Salary|LEGACY|1001_SAL1|1001_ASG|2027/01/04|60000|Example Annual Basis|HIRE|Y|N
MERGE|Salary|LEGACY|1001_SAL2|1001_ASG|2027/04/01|62000|Example Annual Basis|CHANGE_SALARY|Y|N
```

With user keys, use `AssignmentNumber` in place of `AssignmentId(SourceSystemId)` and drop the source key columns.

- Loading a newer salary ends the open one the day before. Leave `DateTo` blank except on the last row of a
  terminated assignment, where it is the assignment's end date.
- Actions Oracle lists: `HIRE`, `REHIRE`, `HIRE_ADD_WORK_RELATION`, `PROMOTION`, `TRANSFER`, `GLB_TRANSFER`,
  `CHANGE_SALARY`, `ALLOCATE_GRP_CMP`.
- **HDL doesn't round.** Round to the basis's precision yourself.
- `ComputeSalaryRates` = `Y` recalculates the salary from its rates and ignores the amount, which is still required.
- Pending workers: the salary starts on the proposed assignment start date.

## Reason components

`MultipleComponents` = `Y`, plus one `SalaryComponent` line per reason. (One Oracle example shows `N` with components;
its text says `Y`.)

```
METADATA|SalaryComponent|SourceSystemOwner|SourceSystemId|SalaryId(SourceSystemId)|ComponentReasonCode|ChangeAmount|ComponentApproved
MERGE|SalaryComponent|LEGACY|1001_SAL2_M|1001_SAL2|MERIT|1500|Y
```

- Reason codes come from lookup `CMP_SALARY_COMPONENTS`.
- On the first salary the components add up to the amount. After that, the amount is the previous salary plus the changes.

## Salary bases

`SalaryBasis`, with `SalaryBasisSimpleComponent` or `SalaryBasisPayRate` where used. Frequency codes come from lookup
`CMP_SALARY_BASIS`. For `PERIOD`, leave `SalaryAnnualizationFactor` blank. A basis can be deleted only while nobody uses it.

## Delete

- A `DELETE` line removes one salary. Check the end date of the row before it afterwards.
- **`PurgeAssignmentSalary` = `Y` on a delete of the latest `DateFrom` removes every salary on the assignment.**
- Each salary owns an element entry. Deleting pay already processed in payroll needs the payroll team first.

## Load order

Bases, then workers and assignments with grade and payroll, then salaries oldest first, then a comparison of annual
salary with the source, employee by employee.
