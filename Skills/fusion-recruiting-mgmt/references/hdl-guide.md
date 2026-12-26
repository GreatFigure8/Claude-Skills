# HDL guide: recruiting

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## Load order

1. Workers (hiring managers, recruiters), jobs, organizations, locations and the location hierarchy.
2. Candidate selection processes, apply flows and content library: setup, not data files.
3. `JobRequisition.dat`
4. `Candidate.dat`, for external candidates only
5. `CandidateJobApplication.dat`
6. `CandidatePool.dat`, `Prospect.dat`, `Referral.dat`
7. `JobOffer.dat` with its companion files, only if you create offers

**Turn off messages first (our advice).** Test with invented candidates and addresses that reach nobody.

## Requisitions

```
METADATA|JobRequisition|RequisitionNumber|RecruitingType|UnlimitedOpeningsFlag|RequisitionTitle|HiringManagerPersonNumber|RecruiterPersonNumber|PrimaryLocationName|OrganizationCode|CurrentPhaseCode|CurrentStateCode|PrimaryWorkLocationCode|BaseLanguageCode|CandidateSelectionProcessCode|ExternalApplyFlowCode|SourceSystemId|SourceSystemOwner
MERGE|JobRequisition|R1001|ORA_PROFESSIONAL|N|Example Accountant|1002|1003|United States|Example Corp US|REQUISITION_DRAFT|REQUISITION_IN_PROGRESS|EX_HQ|US|CSP-DEFAULT|DEFAULT_AF|REQ_1001|LEGACY
```

- Use the `JobRequisition` object. The older `Requisition` object is for vacancies, not Oracle Recruiting.
- You can create a requisition directly in a later phase, with everything that phase needs:

| Phase code | State codes you can create in |
|---|---|
| `REQUISITION_DRAFT` | `REQUISITION_IN_PROGRESS`, `REQUISITION_DELETED` |
| `REQUISITION_APPROVAL` | `REQUISITION_REJECTED`, `REQUISITION_CANCELLED` |
| `REQUISITION_JOB_FORMATTING`, `REQUISITION_POSTING` | `REQUISITION_IN_PROGRESS`, `REQUISITION_CANCELLED` |
| `REQUISITION_OPEN` | not posted, posted, scheduled, unposted, expired, canceled, filled |

- Open and posted needs at least one `PostingDetails` line, with a start after the requisition's creation date.
- Put descriptions in `.txt` files in a `ClobFiles` folder in the zip. HTML is allowed.
- `BaseLanguageCode` is required and must be an active language.
- A canceled or deleted requisition can't be updated.

## External candidates

```
METADATA|Candidate|CandidateNumber|ObjectStatus|AvailabilityDate|StartDate|AddedByFlowCode|ConfirmedFlag|VisibleToCandidateFlag|CandPrefLanguageCode|SourceSystemId|SourceSystemOwner
MERGE|Candidate|CAN1001|Active|2027/02/01 00:00:00|2027/01/04|ORA_INTERNAL|Y|Y|US|CAN1001|LEGACY
METADATA|CandidateName|EffectiveStartDate|CandidateNumber|NameType|FirstName|LastName|SourceSystemId|SourceSystemOwner
MERGE|CandidateName|2027/01/04|CAN1001|GLOBAL|Pat|Example|CAN1001_NAME|LEGACY
METADATA|CandidatePhone|CandidateNumber|AreaCode|PhoneNumber|PhoneType|DateFrom|SourceSystemId|SourceSystemOwner
MERGE|CandidatePhone|CAN1001|555|5550100|HM|2027/01/04|CAN1001_PHONE|LEGACY
```

- Candidate numbers: letters, digits, `_` and `-`.
- To be searchable, a candidate needs `ConfirmedFlag` `Y` and a start date not in the future.
- **A phone number loaded this way counts as verified, and the candidate can't change it on the career site.** Leave it out
  if they should be able to.
- Email is the default way to reach someone. The duplicate check runs on the preferred contact.
- `AddToPoolName` is for the first load only. Take the column out before you send the candidate again.
- You can delete a candidate only when they have no confirmed active application.
- Oracle's own `CandidateEmail` example repeats a column name in its METADATA line. Take that component's template from the pod.

## Applications

```
METADATA|CandidateJobApplication|RequisitionNumber|CandidateNumber|SubmissionLanguageCode|SourceSystemId|SourceSystemOwner|Source|SourceMedium
MERGE|CandidateJobApplication|R1001|CAN1001|US|CAN1001_R1001|LEGACY|email|campaign
```

- **Active applications only. They always start in the first phase and state.** Then move them with a second file, within
  the rules of the selection process. Oracle suggests a flexfield that marks migrated applications, and a formula that moves
  them on by itself.
- Applications with offers can't be loaded.
- Without `Source` and `SourceMedium` they count as coming from the internal career site, and source reports are wrong.
- `InactivateFlag` only hides an application, and only one in a final state.
- Phase dates are the time of the load. Time-in-phase reports start again at cutover.

## Pools, prospects, referrals

- Pool `OwnershipType`: `ORA_PRIVATE`, `ORA_SHARED` or `ORA_PUBLIC`.
- A prospect needs a requisition that is posted and not linked. `ContextTypeCode` is `ORA_CANDIDATE_POOL`,
  `ORA_CANDIDATE_SEARCH` or `ORA_REQUISITION`. You can hide a prospect with `InactivateFlag`, not delete it.
- **`SendInviteFlag` `Y` sends an invitation to the candidate.** Use `N` in a migration.
- A referral needs an open requisition, and creates the prospect and the source record itself.

## Offers

An offer takes several objects: `JobOffer`, the worker file, `Salary` and `JobOfferLetter`. The application must be in the
offer phase, in draft, or able to move there.

- Put `SET OFFER_ASSIGNMENTS_FILE Y` at the top of the worker file, and nothing but offer assignments in it.
- Work relationship, terms and assignment start **today**, even for a future starter. The start date goes in
  `ProposedStartDate` on `JobOffer`.
- The work relationship's `PrimaryFlag` is `N`.
- Use one source key for the assignment and repeat it in salary, payroll and element entry files.
- `OtherCompElementCount` must equal the number of element entries. Salaries built from rates aren't supported.
- **`SubmitOffer` `Y` starts the approvals.** With `N` the offer is only created.
