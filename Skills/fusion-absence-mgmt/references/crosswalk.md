# Crosswalk: HDL component, table, REST resource

| Object | HDL | Table | REST |
|---|---|---|---|
| Absence | `PersonAbsenceEntry` | `ANC_PER_ABS_ENTRIES` | `absences`: create, change, delete |
| Day-by-day detail | `PersonAbsenceEntryDetail` | `ANC_PER_ABS_ENTRY_DTLS`, `ANC_PER_ABS_DAILY_DTLS` | `absences/absenceEntryDetails` |
| Maternity, adoption, placement | `PersonMaternityAbsenceEntry` | `ANC_PER_ABS_MATERNITY` | `absences/absenceMaternity` |
| Certifications | none in this set | `ANC_PER_ABS_CERTS` | `absences/absenceEntryCertifications` |
| Absence case | `AbsenceCase` †, see the HDL guide | `ANC_PER_CASE_ABSENCES` | `absenceCaseId` on `absences` |
| What an absence took from each plan | none, calculated | `ANC_PER_ABS_PLAN_ENTRIES` | `absences/absenceEntitlements`, read only |
| Accrual plan enrollment | `PersonAccrualPlanEnrollment` | `ANC_PER_PLAN_ENROLLMENT` | `planBalances`, read only |
| Accrual balance by period | none, calculated | `ANC_PER_ACCRUAL_ENTRIES` | `planBalances`, read only |
| Balance movements, opening balance, carryover | `PersonAccrualDetail` | `ANC_PER_ACRL_ENTRY_DTLS` | `planBalances/planBalanceDetails`, read only |
| Qualification plan entitlement | `PersonEntitlementDetail` | `ANC_PER_ABS_QUAL_ENTL` | `absences/absenceEntitlements`, read only |
| Absence type | setup page | `ANC_ABSENCE_TYPES_F` (`ANC_ABSENCE_TYPES_VL` to read) | `absenceTypesLOV` |
| Absence plan | setup page | `ANC_ABSENCE_PLANS_F` (`ANC_ABSENCE_PLANS_VL` to read) | `absencePlansLOV` |
| Type-to-plan link | setup page | `ANC_ABSENCE_TYPE_PLANS_F` | none |
| Reason | setup page | `ANC_ABSENCE_REASONS_F`, `ANC_ABSENCE_TYPE_REASONS_F` | `absenceTypeReasonsLOV` |
| Public holiday or closure | `CalendarEvent`, `CalendarEventCoverage` | not in this skill's table set | `absenceCalendars/AbsenceCalendarEvent` |

## Names that differ between layers

| Meaning | HDL | REST | Table |
|---|---|---|---|
| Whose absence | `PersonNumber` or `PersonId(SourceSystemId)` | `personNumber`, `personId` | `PERSON_ID` |
| Legal employer | `Employer` | `employer` or `legalEntityId` | `LEGAL_ENTITY_ID` |
| Absence type | `AbsenceType` (name) | `absenceType` or `absenceTypeId` | `ABSENCE_TYPE_ID` |
| Absence status | `AbsenceStatus` | `absenceStatusCd` | `ABSENCE_STATUS_CD` |
| Approval status | `ApprovalStatus` | `approvalStatusCd` | `APPROVAL_STATUS_CD` |
| Hours or days on the first day | `StartDateDuration` | `startDateDuration` | `START_DATE_DURATION` |
| Enrollment dates | `EnrtStDt`, `EnrtEndDt` | see `fusion.py rest planBalances` | `ENRT_ST_DT`, `ENRT_END_DT` |
| Movement date | `ProcdDate` | see `fusion.py rest planBalances/details` | `PROCD_DATE` |
| Movement type | `AccrualType` | same | `TYPE` |

**Dates differ in form:** HDL wants `YYYY/MM/DD`, REST wants `YYYY-MM-DD`. Times are `HH:MM` in both.
