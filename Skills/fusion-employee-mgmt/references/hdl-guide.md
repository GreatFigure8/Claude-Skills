# HDL guide: Worker.dat

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples. That is not the
full list. The pod's *View Business Objects* page is, and it can generate a template.

## File rules

- The file is `Worker.dat`, pipe-delimited, inside a `.zip`. One `METADATA` line per component, then
  `MERGE` (create or update) or `DELETE` lines. Dates are `YYYY/MM/DD`.
- A person and all their components form one logical object. If one component fails, all of it is rejected.
- `#NULL` clears a value. Leaving a value blank does not.
- **Use source keys** (`SourceSystemOwner` + `SourceSystemId`), and register the owner first. With only a user
  key most components can't be updated, because the value you want to change is part of the key.
- Refer to a parent by source key with a hint: `PersonId(SourceSystemId)`,
  `PeriodOfServiceId(SourceSystemId)`, `WorkTermsAssignmentId(SourceSystemId)`. If the other object has a
  different owner, add that too: `JobId(SourceSystemOwner)`.
- `SET PURGE_FUTURE_CHANGES N` keeps future-dated rows. Set it deliberately on every update file.

## New hire: the minimum

`Worker` > `PersonName` > `WorkRelationship` > `WorkTerms` > `Assignment`, plus `PersonLegislativeData`,
which Oracle recommends. Every start date matches. Based on Oracle's tutorial:

```
METADATA|Worker|SourceSystemOwner|SourceSystemId|EffectiveStartDate|PersonNumber|StartDate|DateOfBirth|ActionCode
MERGE|Worker|EMP|1001|2027/01/04|1001|2027/01/04|1990/01/01|HIRE
METADATA|PersonName|SourceSystemOwner|SourceSystemId|EffectiveStartDate|PersonId(SourceSystemId)|NameType|LegislationCode|LastName|FirstName
MERGE|PersonName|EMP|1001_NME|2027/01/04|1001|GLOBAL|US|Doe|Jane
METADATA|PersonLegislativeData|SourceSystemOwner|SourceSystemId|EffectiveStartDate|PersonId(SourceSystemId)|LegislationCode|Sex|MaritalStatus
MERGE|PersonLegislativeData|EMP|1001_LEG|2027/01/04|1001|US|F|S
METADATA|WorkRelationship|SourceSystemOwner|SourceSystemId|PersonId(SourceSystemId)|LegalEmployerName|DateStart|WorkerType|PrimaryFlag
MERGE|WorkRelationship|EMP|1001_POS|1001|Example Corp US|2027/01/04|E|Y
METADATA|WorkTerms|SourceSystemOwner|SourceSystemId|PeriodOfServiceId(SourceSystemId)|ActionCode|EffectiveStartDate|EffectiveSequence|EffectiveLatestChange|AssignmentName|AssignmentNumber|PrimaryWorkTermsFlag
MERGE|WorkTerms|EMP|1001_TRM|1001_POS|HIRE|2027/01/04|1|Y|ET1001|ET1001|Y
METADATA|Assignment|SourceSystemOwner|SourceSystemId|ActionCode|EffectiveStartDate|EffectiveSequence|EffectiveLatestChange|WorkTermsAssignmentId(SourceSystemId)|AssignmentName|AssignmentNumber|AssignmentStatusTypeCode|PersonTypeCode|BusinessUnitShortCode|PrimaryAssignmentFlag|JobCode
MERGE|Assignment|EMP|1001_ASG|HIRE|2027/01/04|1|Y|1001_TRM|Analyst|E1001|ACTIVE_PROCESS|Employee|Example US BU|Y|ANALYST
```

WorkTerms needs only its mandatory attributes: grade, location, department and the rest go on Assignment. If
Fusion generates person numbers, leave `PersonNumber` out; the source key is then mandatory.

## Changes to an existing worker

These flags are for one-off actions. They aren't supported when loading full date-effective history, and only
one may be set on a work relationship row.

| Action | On `WorkRelationship` |
|---|---|
| Terminate | `TerminateWorkRelationshipFlag` = `Y`, `ActualTerminationDate`, `ActionCode`, `ReasonCode`. Assignments end by themselves |
| Correct termination | `CorrectTerminationFlag` = `Y`, new `ActualTerminationDate` |
| Reverse termination | `ReverseTerminationFlag` = `Y` |
| Change hire date | `NewStartDate` |
| Cancel | a `DELETE` line with `CancelWorkRelationshipFlag` = `Y`; removes all children |
| Make primary | `PrimaryFlag` = `Y`, `DateForPrimaryFlagChange` |
| Global transfer | load only the new relationship and its children: `GlobalTransferFlag` = `Y`, `DateStart` = transfer date, an action of type `EMPL_GLB_TRANSFER`. The old one ends the day before |

- **A global transfer needs one active relationship.** If the worker has two, make the primary one nonprimary
  first. To transfer a nonprimary one, also supply the Worker and the relationship being ended, without its
  children or the transfer flag.
- **Assignment change:** load `WorkTerms` and `Assignment` together, with the same start and end dates.
- **End an assignment:** `TerminateAssignmentFlag` = `Y` with `TerminationDate`. `CorrectAssignmentTerminationFlag`
  and `ReverseAssignmentTerminationFlag` undo it.
- **New manager:** `WorkTerms`, `Assignment` and `AssignmentSupervisor`, action `MANAGER_CHANGE`. With user
  keys, name the current manager in `ManagerAssignmentNumber` and the new one in
  `NewManagerAssignmentNumber` and `NewManagerPersonNumber`.
- **Several changes on one day:** `EffectiveSequence` 1, 2, 3; `EffectiveLatestChange` is `Y` on the last only.

## Load order for a conversion

1. Legal employers, business units, departments, locations, jobs, grades, positions
2. Lookups, actions, person types, assignment statuses; the employment model per legal employer
3. Role-provisioning rules. A user account with no role is suspended at once
4. Managers, then everyone else
5. V3 seniority: run *Calculate Seniority Dates*, then load adjustments
6. After loading: address geography check, *Send Pending LDAP Requests* for user updates

Decide before the first load whether accounts are created (User Information `GeneratedUserAccountFlag`) and
whether credentials are emailed (`SendCredentialsEmailFlag`, default `N`). **In a test pod with real work
emails, this is how you mail the whole company by accident.**

Duplicate check: `PersonDuplicateCheck` on Worker, for example `ORA_LN_FI_DOB_NID`. It overrides the
enterprise setting.

`Worker.dat` can't delete a worker, or change users and roles after the hire; use the `User` object for those.
