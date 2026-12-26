# Crosswalk: HDL component, table, REST resource

| Object | HDL | Table | REST |
|---|---|---|---|
| Enrollment result | `ParticipantEnrollment`, `CompensationObject` | `BEN_PRTT_ENRT_RSLT` | `benefitEnrollments`, read only |
| Rate paid | calculated | `BEN_PRTT_RT_VAL` | `benefitEnrollments/costs`, read only |
| Covered dependent | `DependentEnrollment`, `DesignateDependent` | `BEN_ELIG_CVRD_DPNT` | `benefitEnrollments/dependents`, read only |
| Beneficiary | `BeneficiaryEnrollment`, `DesignateBeneficiary` | `BEN_PL_BNF` | none here |
| Trust or organization as beneficiary | `PersonBeneficiaryOrganization` | `BEN_PER_BNF_ORG` | none |
| Primary care provider | none in this set | not in this set | `benefitEnrollments/providers`, read only |
| Life event, processed | named in the enrollment files | `BEN_PER_IN_LER` | `benefitEnrollmentOpportunities`, read only |
| Life event, potential | none | `BEN_PTNL_LER_FOR_PER` | none |
| Choices open to a person | calculated | `BEN_ELIG_PER_ELCTBL_CHC`, `BEN_ENRT_RT`, `BEN_ENRT_BNFT` | `eligiblePlansLOV`, `eligibleOptionsLOV` |
| Eligibility result | calculated | `BEN_ELIG_PER_F`, `BEN_ELIG_PER_OPT_F` | `eligibilityObjectResults` |
| Action item, certificate | none | `BEN_PRTT_ENRT_ACTN`, `BEN_PRTT_ENRT_CTFN_PRVDD` | none |
| Benefit group, and who is in it | `PersonBenefitGroup` for members | `BEN_BENFTS_GRP`, `BEN_PER_BENEFIT_GROUP_F` | `benefitGroups` for the group itself |
| Benefit balance | `PersonBenefitBalance` | `BEN_PER_BNFTS_BAL_F` | none |
| Tobacco, disability, student | `PersonHabits` | `BEN_PER_LE_HABITS_COV_F` | none |
| Billing | none | `BEN_BILL_CHARGES`, `BEN_BILL_PAYMENTS` | `benefitBillCalendars` for the calendar |

## Setup

| Object | Table | REST |
|---|---|---|
| Program | `BEN_PGM_F` | `benefitProgramsLOV` |
| Plan type | `BEN_PL_TYP_F` | `benefitPlanTypesLOV` |
| Plan | `BEN_PL_F` | `benefitPlansLOV` |
| Option | `BEN_OPT_F` | `benefitOptionsLOV` |
| Option in plan | `BEN_OIPL_F` | `benefitProgramsLOV/plansInProgramLOV/optionsInPlanInProgramLOV` |
| Life event | `BEN_LER_F` | `lifeEventsLOV` |
| Eligibility profile | `BEN_ELIGY_PRFL` | `eligibilityProfilesLOV`; attach with `eligibilityObjects` |
| Standard and variable rate | `BEN_ACTY_BASE_RT_F`, `BEN_VRBL_RT_PRFL_F` | none |
| Year period | `BEN_YR_PERD` | `benefitYearPeriods`: create, change, delete |

## Reading the column names

`PRTT` participant, `ENRT` enrollment, `RSLT` result, `CVG` coverage, `RT` rate, `LER` life event reason, `PL` plan,
`PGM` program, `OPT` option, `OIPL` option in plan, `DPNT` dependent, `BNF` beneficiary, `ELCTBL` and `CHC` electable choice,
`STRT` start, `THRU` through, `SSPNDD` suspended, `VOIDD` voided, `BCKT` backed out.

| Meaning | HDL | Table |
|---|---|---|
| Coverage start and end | calculated from the plan's rules | `ENRT_CVG_STRT_DT`, `ENRT_CVG_THRU_DT` |
| First ever enrolled | `OriginalEnrollmentDate` | `ORGNL_ENRT_DT` |
| Life event date | `LifeEventOccuredDate` | `LF_EVT_OCRD_DT` |
| Beneficiary share | `BeneficiaryPercentage` | `PCT_DSGD_NUM` |

`LifeEventOccuredDate` is Oracle's own spelling. Correcting it breaks the file.
