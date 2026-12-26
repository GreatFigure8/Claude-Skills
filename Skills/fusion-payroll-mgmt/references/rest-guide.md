# REST guide: payroll

Base: `https://<pod>/hcmRestApi/resources/11.13.18.05/`. Look fields up with `scripts/fusion.py rest <resource>`.

## Conventions

- Header `REST-Framework-Version: 4`; writes use content type `application/vnd.oracle.adf.resourceitem+json`.
- Element entries, payment methods, relationships and costing are date-effective. `Effective-Of` sets the date:

| Goal | Header |
|---|---|
| Create from a date | `Effective-Of: RangeStartDate=2027-01-01` |
| Change from a date, history kept | `Effective-Of: RangeMode=UPDATE;RangeStartDate=2027-04-01;RangeEndDate=4712-12-31` |
| Fix the existing row | `Effective-Of: RangeMode=CORRECTION` with the row's own dates |

- `{...UniqID}` in a path is a hash key. Take it from the record's `self` link; never build one.
- Page with `limit` and `offset` until `hasMore` is false. An empty list can mean no access.

## Read

```
GET payrollRelationships?finder=findByAssignmentNumberPersonNumber;AssignmentNumber=E1001,PersonNumber=1001
GET elementEntries?finder=findByAssignmentNumber;AssignmentNumber=E1001,SysEffectiveDate=2027-01-31&expand=elementEntryValues
GET personalPaymentMethods?finder=findByAssignmentNumberPersonNumber;AssignmentNumber=E1001,PersonNumber=1001&fields=Name,PaymentAmountType,Percentage,Priority
GET organizationPaymentMethodsLOV?finder=findByAssignmentNumber;AssignmentNumber=E1001
```

Ask for payment methods with `fields=` as above so bank details stay out of the output.

## Add an element entry (after Oracle's example)

`POST elementEntries`, header `Effective-Of: RangeStartDate=2027-02-01`

```json
{
  "PersonId": 300100001,
  "AssignmentId": 300100002,
  "ElementTypeId": 300100003,
  "EntryType": "E",
  "CreatorType": "F",
  "EntrySequence": 1,
  "elementEntryValues": [
    {"InputValueId": 300100004, "ScreenEntryValue": "250"}
  ]
}
```

- Get the element ID from `payrollElementDefinitionsLOV` and the input value ID from `payrollInputValuesLOV`.
- `ScreenEntryValue` is always text, numbers and dates included.
- `EntrySequence` goes up by one for a second entry of the same element. The element must allow several.
- The worker must be eligible for the element on that date.
- A recurring entry has no end by default. For a one-time payment use a nonrecurring element.

To stop an entry, `PATCH` its end date, and `clearEndDate` reopens it. `DELETE` removes history: avoid it once payroll has run.

## Add a personal payment method (after Oracle's example)

`POST personalPaymentMethods`, header `Effective-Of: RangeStartDate=2027-02-01`

```json
{
  "Name": "Main account",
  "OrgPaymentMethodId": 300100010,
  "PayrollRelationshipId": 300100011,
  "PaymentAmountType": "P",
  "Percentage": 100,
  "Priority": 1
}
```

- `PaymentAmountType`: Oracle's examples show `P` for a percentage and, in HDL, `M` for an amount.
- `BankAccountId` points to an account that already exists. **A changed bank account is the classic payroll fraud.** Ask
  for the request to be confirmed with the worker by a known route. The payroll user makes this change, not you.
- Percentages for one worker must cover the whole net pay.

## Assigned payroll, cards, costing

- Move a worker to another payroll: `POST payrollRelationships/payrollAssignments/assignedPayrolls/action/transferPayroll`
  with `payrollId` and `startDate`. Do it at a period boundary.
- `calculationEntries` reads and maintains cards. The nested component names depend on the country, so read one built
  in the pages first and copy its shape. Oracle publishes no request example.
- `assignmentCosting` splits cost with `CostAllocationAccounts`: `Proportion` and `Segment1` up. The proportions add up to
  the whole; check on an existing row whether that is 1 or 100.

## Flows

```
GET flowPatterns?finder=FindFlowsByLDG;LegislativeDataGroupId=300100020
GET flowInstances?finder=findByStatus;Status=ERROR
GET flowInstances/{FlowInstanceId}?expand=checklists
```

- `flowPatterns/{FlowId}/action/submitFlow` starts a flow: a unique `flowInstanceName` plus `parameterIdValues`, keyed by
  the parameter IDs from `flowPatterns/flowParameters`.
- **Submitting, retrying or rolling back is the payroll user's step** (see Safety). Reports, extracts and data loads that
  pay nobody are fine after a yes.
- `flowInstances/{FlowInstanceId}/action/getAvailableActions` shows what is possible without doing it.

## Results

`processResults` holds one row per task, `personProcessResults` one per person and process. Expand what you need:
`RunResult`, `BalanceView`, `messages`, `costingResults`. `payslips` returns amounts and dates and
`payslips/action/downloadAttachments` the document. Both show net pay: ask before you print either.

## Before and after

1. Read the current entry or method, and whether the period is already processed. Show old and new, and get a yes.
2. `python scripts/fusion.py check POST elementEntries body.json`
3. Send, then read back **as of the effective date** and as of the next pay date.
4. A timeout isn't a failure. Read before retrying: a second entry is a second payment.
