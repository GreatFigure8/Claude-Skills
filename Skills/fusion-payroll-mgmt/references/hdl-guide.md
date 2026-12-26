# HDL guide: payroll files

`python scripts/fusion.py hdl <Component>` prints the attributes seen in Oracle's examples; the pod's
*View Business Objects* page has the full list. Rules here are Oracle's unless marked.

## Load order

1. Setup: payroll definitions, elements and eligibility, organization payment methods.
2. Workers and assignments. Oracle creates the payroll relationship for you.
3. `AssignedPayroll`.
4. Calculation cards.
5. `Bank`, `BankBranch`, `ExternalBankAccount`, then `PersonalPaymentMethod`.
6. `ElementEntry` and costing.
7. Opening balances, before any payroll run.

Salaries make their own element entries. Don't load those again as entries.

## Assigned payroll

```
METADATA|AssignedPayroll|EffectiveStartDate|AssignmentNumber|PayrollDefinitionCode|LegislativeDataGroupName|StartDate
MERGE|AssignedPayroll|2027/01/01|E1001|EX_WEEKLY|Example US LDG|2027/01/01
```

Set overtime period and time card details on the assignment, or they are lost when the worker changes payroll. Termination
sets the last standard process date; change it here if someone must be paid longer.

## Element entries

Recurring, with an open end:

```
METADATA|ElementEntry|SourceSystemOwner|SourceSystemId|EffectiveStartDate|EffectiveEndDate|LegislativeDataGroupName|ElementName|EntryType|CreatorType|HrAssignmentId(SourceSystemId)
MERGE|ElementEntry|LEGACY|1001_CAR|2027/01/01|4712/12/31|Example US LDG|Car Allowance|E|H|1001_ASG
METADATA|ElementEntryValue|SourceSystemOwner|SourceSystemId|EffectiveStartDate|EffectiveEndDate|LegislativeDataGroupName|ElementName|InputValueName|ScreenEntryValue|ElementEntryId(SourceSystemId)
MERGE|ElementEntryValue|LEGACY|1001_CAR_AMT|2027/01/01|4712/12/31|Example US LDG|Car Allowance|Amount|250|1001_CAR
```

- To end an entry, send `EffectiveEndDate` with `ReplaceLastEffectiveEndDate` = `Y`. Oracle's text asks for the entry and
  **every** value line; its sample shows only the entry line. Send both.
- **Nonrecurring entries need `MultipleEntryCount` raised** for each further entry of that element and assignment in the
  period. If one already exists, start at 2. Not needed with source keys.
- Only new, unchanged entries can be rolled back. With costing: accounts first, then allocations, then entries.
- `ElementEntryWithCosting` puts everything on one line, but it only creates: no updates, end dates, deletes, history or
  rollback. Always give it source keys, or a reload pays twice.

## Calculation cards

`CalculationCard`, then `CardComponent`, `ComponentDetail`, `CalculationValueDefinition` with `EnterableCalculationValue`, and
`CardAssociation` to tie it to the tax reporting unit.

- Card and component names depend on the country. Oracle keeps a guide per country (Doc ID 1504483.1).
- Some cards are created automatically at hire. **Update those using user keys** (assignment, card name, LDG, sequence).
  A second card with your own keys gives wrong tax.
- To change a value, send the component with its **original** start date, and the new date on the value itself.
- US withholding has flatter components: `USTaxation`, `FederalTaxes`, `CountyTaxes`, `CityTaxes`.

## Bank accounts and payment methods

- Bank, then branch, then account. HDL can't find banks or branches made any other way than as type Bank and Bank Branch.
- An account can have several owners; one has `PrimaryFlag` = `Y`. Pending workers can't have accounts loaded.
- `PersonalPaymentMethod` needs the assigned payroll, the organization payment method and the bank account first.
- If your payment method requires prenotes, the first pay may go out as a check. `PayBankAccountPrenote` marks accounts
  already proven. That is a payroll decision: ask.

Build these files by script straight from the source. Don't paste account numbers into a chat, a ticket or an example.

## Opening balances

```
METADATA|InitializeBalanceBatchHeader|BatchName|UploadDate|LegislativeDataGroupName
MERGE|InitializeBalanceBatchHeader|EX_YTD_1|2027/06/30|Example US LDG
METADATA|InitializeBalanceBatchLine|BatchName|LineSequence|PayrollName|PayrollRelationshipNumber|TermNumber|AssignmentNumber|BalanceName|DimensionName|TaxUnitName|Value
MERGE|InitializeBalanceBatchLine|EX_YTD_1|1|Example Weekly|1001|ET1001|E1001|Regular Earnings|Assignment Tax Unit Year to Date|Example Corp US|6000
MERGE|InitializeBalanceBatchLine|EX_YTD_1|2|Example Weekly|1001|ET1001|E1001|FIT Withheld|Relationship Tax Unit Year to Date|Example Corp US|954.06
```

1. Load both files. **Nothing has changed yet**: they only fill batch tables.
2. Payroll runs the *Load Initial Balances* flow. It checks the batch and makes the adjustments. A bad batch can be rolled back.
3. Load year to date **and** quarter to date, and the related balances too (withheld, gross and exempt go together).
4. The dimension level matters: earnings by assignment, taxes by relationship.
5. It must happen before the worker's first run. After that use `BalanceAdjustmentHeader`, `BalanceAdjustmentGroup` (one per batch),
   `BalanceAdjustmentLine` and `BalanceAdjustmentValue`.

Oracle advises this over re-running past payrolls.

## Elements

Element loads fill a template and start a separate process. **HDL can report success while the element failed.** Read
the process log, then look for the element, its input values and its eligibility.
