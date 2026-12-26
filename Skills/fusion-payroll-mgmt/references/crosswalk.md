# Crosswalk: HDL component, table, REST resource

## People and their payroll data

| Object | HDL | Table | REST |
|---|---|---|---|
| Payroll relationship | `PayrollAssignmentDetails` for the details | `PAY_PAY_RELATIONSHIPS_DN` | `payrollRelationships` |
| Assignment, as payroll sees it | `PayrollAssignmentDetails` | `PAY_REL_GROUPS_DN` | `payrollRelationships/payrollAssignments` |
| Assigned payroll | `AssignedPayroll` | `PAY_ASSIGNED_PAYROLLS_DN`, `PAY_ASSIGNED_PAYROLLS_F` | `payrollRelationships/payrollAssignments/assignedPayrolls` |
| Element entry | `ElementEntry`, `ElementEntryWithCosting` | `PAY_ELEMENT_ENTRIES_F`, `PAY_ENTRY_USAGES` | `elementEntries` |
| Entry value | `ElementEntryValue` | `PAY_ELEMENT_ENTRY_VALUES_F` | `elementEntries/elementEntryValues` |
| Calculation card | `CalculationCard`, `CardComponent`, `ComponentDetail` | `PAY_DIR_CARDS_F`, `PAY_DIR_CARD_COMPONENTS_F`, `PAY_DIR_COMP_DETAILS_F` | `calculationEntries` |
| Card values | `EnterableCalculationValue`, `CalculationValueDefinition` | `PAY_VALUE_DEFINITIONS_F`, `PAY_RANGE_ITEMS_F` | nested under `calculationEntries` |
| Card-to-TRU link | `CardAssociation`, `CardAssociationDetail` | `PAY_DIR_REP_CARDS_F`, `PAY_DIR_REP_CARD_USAGES_F` | `calculationEntries/CIRCardAssociation` |
| US tax withholding | `USTaxation`, `FederalTaxes`, `TaxWithholding` | the card tables | `calculationEntries` |
| Personal payment method | `PersonalPaymentMethod` | `PAY_PERSON_PAY_METHODS_F` | `personalPaymentMethods` |
| Bank, branch, account | `Bank`, `BankBranch`, `ExternalBankAccount`, `ExternalBankAccountOwner` | `PAY_BANK_ACCOUNTS` (view) | none here |
| Person costing | `CostAllocationV3`, `CostAllocationAccountV3` | `PAY_COST_ALLOCATIONS_F`, `PAY_COST_ALLOC_ACCOUNTS` | `assignmentCosting`, `payrollRelationshipCosting` |
| Opening balance | `InitializeBalanceBatchHeader`, `InitializeBalanceBatchLine` | `PAY_BAL_BATCH_HEADERS` †, `PAY_BAL_BATCH_LINES` † | none |
| Balance adjustment | `BalanceAdjustmentHeader`, `...Group`, `...Line`, `...Value` | `PAY_BAL_ADJ_HEADERS`, `PAY_BAL_ADJ_LINES` | none |

## Setup

| Object | HDL | Table | REST |
|---|---|---|---|
| Payroll definition | `PayrollDefinition` | `PAY_ALL_PAYROLLS_F`, `PAY_TIME_PERIODS` | `payrollDefinitionsLOV`, `payrollTimePeriodsLOV` |
| Element | `PayrollElementDefinition`, `PayrollElementQuestionnaire` | `PAY_ELEMENT_TYPES_F` (`PAY_ELEMENT_TYPES_VL` to read) | `payrollElementDefinitionsLOV` |
| Input value | `InputValue` | `PAY_INPUT_VALUES_F` (`PAY_INPUT_VALUES_VL` to read) | `payrollInputValuesLOV` |
| Element eligibility | `ElementEligibility` | `PAY_ELEMENT_LINKS_F` | none |
| Balance | `PayrollBalanceDefinition`, `BalanceFeed`, `DefinedBalance` | `PAY_BALANCE_TYPES_VL`, `PAY_BALANCE_FEEDS_F`, `PAY_DEFINED_BALANCES` | `payrollBalanceDefinitionsLOV` |
| Organization payment method | `OrganizationPaymentMethod`, `PaymentSource` | `PAY_ORG_PAY_METHODS_VL` | `organizationPaymentMethodsLOV` |
| Fast formula | `FastFormula` | `FF_FORMULAS_F` | none |
| User-defined table | `UserDefinedTable` and its rows and columns | `FF_USER_TABLES` | `userDefinedTables` |
| Legislative data group | `LegislativeDataGroup` | `PER_LEGISLATIVE_DATA_GROUPS_VL` | `legislativeDataGroupsLOV` |

## Processing

| Object | Table | REST |
|---|---|---|
| Flow submitted | `PAY_FLOW_INSTANCES`, `PAY_FLOW_TASK_INSTANCES` | `flowInstances`, `processResults` |
| Process run | `PAY_PAYROLL_ACTIONS` | `processResults` |
| Process run for one relationship | `PAY_PAYROLL_REL_ACTIONS` | `personProcessResults` |
| Run result and its values | `PAY_RUN_RESULTS`, `PAY_RUN_RESULT_VALUES` | `personProcessResults/RunResult` |
| Balances | `PAY_RUN_BALANCES` | `personProcessResults/BalanceView` |
| Prepayments | `PAY_PRE_PAYMENTS` | `personProcessResults/Prepayments` |
| Costing | `PAY_COSTS` | `personProcessResults/costingResults` |
| Messages | `PAY_MESSAGE_LINES` | `personProcessResults/messages` |
| Payslip | archive | `payslips` |

## Names that differ between layers

| Meaning | HDL | REST | Table |
|---|---|---|---|
| Element | `ElementName` or `ElementCode` | `ElementTypeId` or `ElementName` | `ELEMENT_TYPE_ID` |
| Value entered | `InputValueName`, `ScreenEntryValue` | `InputValueId`, `ScreenEntryValue` | `INPUT_VALUE_ID`, `SCREEN_ENTRY_VALUE` |
| Second entry of an element | `MultipleEntryCount` | `EntrySequence` | `MULTIPLE_ENTRY_COUNT` |
| Payment order | `ProcessingOrder` | `Priority` | `PRIORITY` |
| Payroll | `PayrollDefinitionCode` | `PayrollId` | `PAYROLL_ID` |
