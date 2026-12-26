# HDL guide: workforce structures

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples. For jobs, grades and
positions Oracle publishes only fragments, so **generate a template from the pod's *View Business Objects* page**
before building those files. The rules below are Oracle's.

## File rules

- Pipe-delimited `.dat` inside a `.zip`. One `METADATA` line per component, then `MERGE` (create or update) or
  `DELETE` lines. Dates are `YYYY/MM/DD`.
- An object and its children are one logical object: if a child fails, all of it is rejected.
- **Use source keys** (`SourceSystemOwner` + `SourceSystemId`), and register the owner first. With user keys you
  can't change the code, because it is the key.
- Refer to a parent with a hint: `OrganizationId(SourceSystemId)`, `GradeId(SourceSystemId)`.
- `#NULL` clears a value; a blank leaves it alone.

## Load order

1. Reference data sets, legislative data groups, legal entities, business units: setup, not HDL
2. `Location.dat`
3. `Organization.dat`, then trees
4. `Grade.dat`, `GradeLadder.dat`, `GradeRate.dat`
5. `JobFamily.dat`, then `Job.dat` with **benchmark jobs first**
6. `Position.dat`, then position hierarchies
7. Department and position managers, after the workers exist

## Locations

```
METADATA|Location|SourceSystemOwner|SourceSystemId|EffectiveStartDate|SetCode|LocationCode|LocationName|ActiveStatus|Country|AddressLine1|TownOrCity|Region2|PostalCode
MERGE|Location|LEGACY|LOC_100|2000/01/01|COMMON|100|Example HQ|A|US|1 Example Street|Springfield|IL|62701
```

- Which region column holds the state or county depends on the country. Check one location made on screen first.
- The first start date and last end date can't be changed later. Set the start early enough for the oldest worker.
- Locations can't be deleted. Set `ActiveStatus` to `I`.

## Organizations

Every organization needs at least one classification, with the **same start date** (based on Oracle's example):

```
METADATA|Organization|SourceSystemOwner|SourceSystemId|EffectiveStartDate|Name|ClassificationCode
MERGE|Organization|LEGACY|SALES|2000/01/01|Sales|DEPARTMENT
METADATA|OrgUnitClassification|SourceSystemOwner|SourceSystemId|OrganizationId(SourceSystemId)|EffectiveStartDate|ClassificationCode|SetCode|Status
MERGE|OrgUnitClassification|LEGACY|SALES_DEP|SALES|2000/01/01|DEPARTMENT|COMMON|A
```

- Classification codes include `DEPARTMENT`, `HCM_DIVISION`, `HCM_REPORTING_ESTABLISHMENT`,
  `HCM_DISABILITY_ORGANIZATION` and `PER_WORKER_UNION`.
- To move the first start date, put `ReplaceFirstEffectiveStartDate` = `Y` on both lines.
- Organization extra information must be in the same file as its organization.
- Organizations can't be deleted. Set the classification's `Status` to `I`.

## Department trees

- `TreeStructureCode` is `PER_DEPT_TREE_STRUCTURE`. Load `DepartmentTree`, `DepartmentTreeVersion`, then
  `DepartmentTreeNode`.
- One top node, whose parent is blank. A department appears once per version.
- Nodes load in a single thread, so a large tree is slow. That's normal.
- **A loaded version isn't live.** Audit, flatten and activate it in the pod afterwards.
- `DeleteChildNodesFlag` on a node delete removes everything beneath it.

## Grades, ladders, rates

- **`Grade.dat`**: the grade, with one step line per step. Steps and the ceiling belong to the grade, not the ladder.
  Grades live in a set.
- **`GradeLadder.dat`**: the ladder, its grades in sequence, and for a ladder of type `STEP` the step rate and one
  value per grade and step.
- **`GradeRate.dat`**: a rate in a legislative data group, with a value or a minimum and maximum per grade. A range
  needs both ends.
- A grade can be deleted only if nothing refers to it. A grade's start date can only move earlier.

**Progression ladders** (automatic step or grade progression) use other objects. `ProgressionGradeLadder` takes
`GradeType` (`GRADE` or `STEP`) and `ProgressionStyleCode` (`CMP_GSP_GP` for grade, `CMP_GSP_GSP` for grade and step);
Oracle's examples use action `CMP_GRADE_STEP_PROGRESSION`. Step rates travel in the ladder file, and Oracle advises giving the ladder
and its step rate the same name. Grade rates load separately as `ProgressionGradeRate`.

## Jobs

- Load the family first. A job that names a benchmark job needs that job loaded already (`BenchmarkJobFlag` †).
- Children (valid grades, extra information, legislative information) take the job's start date.
- Jobs can't be deleted. Set `ActiveStatus` to `I`:

```
METADATA|Job|SourceSystemOwner|SourceSystemId|EffectiveStartDate|ActiveStatus
MERGE|Job|LEGACY|SALES_CONS|2027/01/01|I
```

## Positions

- A position needs a business unit, a job and a department. All its children share its start date.
- Single incumbent: headcount 1 and FTE at most 1. Shared: headcount 1 or more.
- Leave `PositionCode` blank if the business unit generates codes; then the source key is your only handle.
- **Use one kind of hierarchy**, `PositionHierarchy` or position trees, and check which one the enterprise has enabled.
- A position can be deleted only if it never had an incumbent.
- If position changes go through approval, a pending transaction can block the load. Oracle's profile option for that
  check is `HR_DISABLE_PENDING_APPROVALS_CHECK_IN_HCM_DATA_LOADER`. Changing it is the user's decision.

## When a load fails

1. Read the line error, not just the file status. "Loaded with errors" hides whole objects.
2. "Not valid" on a code usually means the wrong **set**, or a start date later than the row using it.
3. Fix and reload only the failed objects. `MERGE` on the good ones is harmless but slow.
4. Check the counts with the queries in `references/sql-guide.md`.
