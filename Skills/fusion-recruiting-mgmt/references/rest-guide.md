# REST guide: recruiting

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest <resource>`.
The requisition and candidate bodies below follow Oracle's examples. The rest follow the schema: prove them in a test pod.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- Page with `limit` and `offset` until `hasMore` is false.
- `recruitingCandidates` is keyed by candidate number. Keys ending in `UniqID` are hash strings: take them from the `self` link.
- Prefer `onlyData=true` and `fields=` so you don't pull personal data you don't need.
- Resources with `UI` in the name serve Oracle's own pages and may change (our caution).

## Read

```
GET recruitingJobRequisitions?finder=findByRequisitionNumber;RequisitionNumber=R1001&expand=publishedJobs
GET recruitingJobApplications?finder=findByRequisitionNumberAndEmailAddress;RequisitionNumber=R1001,EmailAddress=pat@example.com
GET recruitingCandidates?finder=findByPersonId;personId=300100001
GET recruitingCEJobRequisitionDetails?finder=ById;Id=1001,siteNumber=CX_1
GET recruitingCESites?finder=SiteByNumberFinder;SiteNumber=CX_1
```

A list of open jobs for a career site comes from `recruitingCEJobRequisitions` with the `findReqs` finder. The jobs are in
its child `requisitionList`, so expand it.

## Requisition (after Oracle's example)

`POST recruitingJobRequisitions`

```json
{
  "RequisitionNumber": "R1001",
  "Title": "Example Accountant",
  "RecruitingType": "ORA_PROFESSIONAL",
  "HiringManagerId": 300100002,
  "RecruiterId": 300100003,
  "PhaseId": 1,
  "StateId": 21,
  "PrimaryLocationId": 300100500,
  "OrganizationId": 300100600,
  "UnlimitedOpenings": "N",
  "NumberOfOpenings": 1,
  "BusinessJustification": "ORA_NEW_POSITION"
}
```

- Oracle marks type, manager, recruiter, phase, state, location, title and unlimited openings as required.
- Phase 1 with state 21 comes from Oracle's example. Read `IRC_PHASES_VL` and `IRC_STATES_VL` in your pod for the values.
- A template or a job doesn't fill the description by itself: send the text fields, or check what your pod defaults.

## Candidate (after Oracle's example)

`POST recruitingCandidates`

```json
{
  "FirstName": "Pat",
  "LastName": "Example",
  "Email": "pat@example.com",
  "PreferredLanguage": "US",
  "SourceMedium": "Example Partner"
}
```

Search by email before you create, or you make a duplicate. Address, phone, education and experience are children.
`recruitingCandidateDuplicates` runs and returns Oracle's own duplicate check.

## Move an application

`POST recruitingJobApplications/{JobApplicationId}/action/move`

```json
{
  "phaseId": 300100701,
  "stateId": 300100711,
  "reasonId": 300100721,
  "comments": "Passed phone screen"
}
```

`withdraw`, `confirm` and `sendConfirmationRequest` are actions too. A move can send the candidate a message and start a
screening. Use it for one application on a clear request, not as a loop over a list.

## Partners

| Partner | Reads | Writes back |
|---|---|---|
| Background check | `bcCandidateDetails` | `bcCandidateResults` |
| Assessment | `recruitingPartnerCandidateDetails` | `recruitingCandidateAssessmentResults` |
| Tax credit | `recruitingTaxCreditsCandidateDetails` | `recruitingTaxCreditsCandidateResults` |
| Job boards | `jobDistributionDetails` | `jobPostingDetails` |
| Job site | `recruitingJobSitePostedJobs` | `recruitingJobSiteCandidates`, `recruitingJobSiteJobApplications` |

The partner must be set up in the pod first, and its account must be able to reach only its own resources.

## Offers

`recruitingJobOffers` is read only. `recruitingJobOfferActions` acts on an existing offer (`OfferId` or requisition and
candidate number, with `Action`). To create offers use the pages or HDL.

## Before and after

1. Read what exists. Show the change, and get a yes.
2. `python scripts/fusion.py check POST recruitingCandidates body.json`
3. Send, then read the record back.
4. A timeout isn't a failure. Read before retrying, or you create a second candidate.
