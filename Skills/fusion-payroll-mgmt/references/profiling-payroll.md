# Profiling a payroll extract

Goal: say whether the data will load and pay correctly, and show the pay setup the source reveals. Skip what the file
can't support, and say so. **Mask bank and tax ID numbers as soon as you read them.**

## 1. Detect before you profile

Parse with code. Read person, code, bank and tax ID columns **as text**; use decimals, never floats, for money.

| Artifact | One row is | Feeds |
|---|---|---|
| Earnings and deductions master | person and code | `ElementEntry` |
| Payroll register | person, period and code | Reconciling, parallel runs |
| Year-to-date totals | person, code, tax unit | `InitializeBalanceBatchLine` |
| Tax elections | person and jurisdiction | `CalculationCard`, `USTaxation` |
| Garnishments | one order | `CalculationCard` components, third-party payment methods |
| Direct deposit | person and account | `ExternalBankAccount`, `PersonalPaymentMethod` |
| Code list | one earning or deduction | `PayrollElementDefinition` |
| Labor distribution | person and account string | `CostAllocationV3` |

First reply: what the file is, row and person counts, periods covered, control totals, and the findings that matter most.

## 2. Read the payroll model from the data

- **Pay groups and frequencies.** Each usually becomes a payroll definition. Look for one-person groups and dead ones.
- **Codes.** For each: headcount, total, last date used. Codes unused for a year are candidates to drop, by the client's choice.
- **What a code does.** Earning, pre-tax, after-tax, employer cost, memo. A name can mislead: check its effect on net.
- **Recurring or one-time.** Same amount every period says recurring.
- **Who else is paid.** Courts, unions, pension providers: each needs a third party and a payment method.
- **Tax units.** Which legal entities report, and who worked in more than one this year.

## 3. Load-readiness checks

| Check | Fails when |
|---|---|
| Person and assignment | not in the worker load, or several assignments and none named |
| Payroll | a pay group has no target payroll definition |
| Code maps | a code has no element, or two codes share one and lose detail |
| Value | an amount in a rate field, a percentage as 5 in one row and 0.05 in another |
| Dates | an entry starts before the assignment, or falls in a processed period |
| Limits | a deduction has a goal amount and nothing holds the balance still owed |
| Bank | the account or routing number fails its check digit or lost leading zeros |
| Split | percentages don't reach 100, or two accounts claim the remainder |
| Shared account | many workers paid into one account: report it to the client, quietly |
| Tax | a work or home state with no election, or an old form type still in use |
| Year to date | gross less taxes and deductions doesn't equal net |

## 4. Reconcile

Tie every load to a control total from the source: people, sum by code, net pay. For a mid-year go-live compare
gross, each tax, each deduction and net by person for the quarter and the year. Explain every difference; a small total
can hide two large errors.

## 5. Verdict

Rate each area ready, ready after cleanup, blocked, or can't tell. Give counts and totals, not names. Close with the
decisions only the client can make, each with who decides and what waits on it. Tax treatment is always theirs.
