# Profiling a benefits extract

Goal: say whether the data will load cleanly, and show the plan design the source reveals. Skip what the file can't
support, and say so. **Report counts, not families.**

## 1. Detect before you profile

Parse with code. Read person, plan and ID columns **as text**. Then say what the file is:

| Artifact | One row is | Feeds |
|---|---|---|
| Elections | person, plan and tier | `ParticipantEnrollment` |
| Dependents | person, dependent and plan | contacts first, then `DependentEnrollment` |
| Beneficiaries | person, plan and beneficiary | contacts or `PersonBeneficiaryOrganization`, then `BeneficiaryEnrollment` |
| Carrier file (834) | member and coverage | Reconciling, or elections if nothing better exists |
| Deduction list | person and code | Cross-check of cost, and payroll |
| Rate sheet | plan, tier and price | Setup |

First reply: what the file is, row and person counts, the date it describes, and the findings that matter most.

## 2. Read the plan design from the data

- **Plans and tiers.** Build the grid of plan by tier with headcounts. Empty cells and one-person cells need a question.
- **Who is eligible.** Compare those enrolled with worker type, hours, location and union. State the pattern as inferred.
- **Waivers.** Are they recorded, or simply absent? Fusion wants a waiver where the plan type has one.
- **Cost.** One price per plan and tier, or bands by age, pay or tobacco? Several prices in one cell say bands.
- **Coverage amounts.** Flat, or a multiple of pay? Test the ratio to salary.
- **Leavers with cover.** COBRA, retirees or mistakes: ask.

## 3. Load-readiness checks

| Check | Fails when |
|---|---|
| Person exists | not in the worker load, or terminated before the coverage date |
| Plan and tier map | a source code has no target program, plan and option |
| Tier against dependents | family tier with no dependents, or single tier with some |
| Dependent known | not a contact of the worker, or no birth date |
| Dependent age | a child over the plan's age limit with no disability or student mark |
| Same dependent twice | covered under both parents, where the plan forbids it |
| Beneficiary shares | primary or contingent doesn't add up to 100 |
| Two plans, one type | two medical plans at once |
| Dates | coverage before hire or before the waiting period ends |
| Life event | no event of the right kind and date will exist for the person |
| Cost | the deduction in payroll disagrees with the plan's price |

Agree on the elections' **as-of date**. Changes between the extract and go-live need a second, smaller file.

## 4. Verdict

Rate each area ready, ready after cleanup, blocked, or can't tell. Close with the decisions only the client can make,
each with who decides and what waits on it. Tax and legal questions go to the benefits team, not into the verdict.
