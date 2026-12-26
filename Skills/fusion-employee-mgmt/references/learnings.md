# Lessons from past projects: employees

Generalized from real conversion and support work. **[confirmed]** means the work itself showed it: a query ran, or a load returned that result. **[reported]** means someone
stated it and nobody proved it. Treat both as leads to check on the user's own pod, not as Oracle documentation.

**Coverage:** extracting from UltiPro and filling Worker.dat. No Fusion load result was seen, so nothing here proves a load. Lines about
lookup codes were checked against a template's own list; re-read the pod's lookup before using any code crosswalk.

## From UltiPro to Worker.dat

1. Newer UltiPro replicas may not have `EmpPers`. Person data is split across `iEmpPers` (SSN, marital status, ethnicity, email), `Person` (birth date, gender) and `PersonNames`; join `EmpComp.EecEEID = iEmpPers.EEID`, `iEmpPers.PersonID = Person.PersonID`, `Person.PrimaryNameID = PersonNames.PersonNameID`, with LEFT JOINs so orphans show up. [confirmed]

2. Leftover UltiPro tables (`TBD_*`, `*_GFE`, dated backups) can have the documented columns and one row per employee yet be years stale. Before sourcing from a look-alike, check its latest change date and its overlap with active staff. [confirmed]

3. UltiPro `EmpComp` holds one row per employee per company, so a join on EEID alone multiplies people. Rank to one row (in-scope status, then `iEmpPers.HomeCOID`, then latest hire) and use the identical rule in every HDL object, or PersonNumber will not reconcile between files. [confirmed]

4. UltiPro `EecEmpNo` is nullable and can differ by company, so it is unsafe as the legacy key. Use `EEID` for the source key or ExternalIdentifier, and carry `EecEmpNo` only as PersonNumber. [confirmed]

5. UltiPro stores `Z` for "none" in most code columns, so cleaning blanks only sends a literal Z into lookup-validated attributes. Use `NULLIF(NULLIF(RTRIM(col),''),'Z')`. [confirmed]

6. UltiPro ethnicity and Fusion US `PER_ETHNICITY` are both single digits but only code 1 agrees, so a pass-through is accepted and silently corrupts EEO-1 reporting. The crosswalk found was 1→1, 2→3, 3→4, 5→7, 6→5, 7→6, 8→2; codes 4, 9 and Z need a business decision, and the target pod's lookup should be re-read first. [confirmed against the template lookup list only]

7. UltiPro work-authorization letters collide with Fusion citizenship-status codes: `P` is permanent resident in UltiPro but "Active primary" in Fusion. Crosswalk explicitly, even where the letter looks valid. [confirmed against the template lookup list only]

8. UltiPro marital codes S/M/D/W match `MAR_STATUS` once Z is removed, but MaritalStatus was marked required in the template and some workers have none. Agree a landing value (`U`, Unknown, was in the list) instead of leaving a placeholder that fails lookup validation. [confirmed]

9. UltiPro education levels are not Fusion `PER_HIGHEST_EDUCATION_LEVEL` codes, and the `EmpEduc.EfeIsHighestLevel` flag is almost never set. Rank `EfeLevel` per person, then crosswalk the result. [confirmed]

10. UltiPro `EmpLicns` can hold occupational certificates (food safety, alcohol, health) and not driving licences. Profile the licence types first; send certificates to DocumentRecord, not PersonDriversLicense. [confirmed]

11. UltiPro `EjhReason` and `EecJobChangeReason` carry termination reasons on terminated rows, and the termination and job-change lists reuse the same codes with different meanings. Decode with `TrmReasn` when status is T, otherwise `JobChRsn`. [confirmed]

12. UltiPro has reasons but no Action master, so ActionCode cannot be mapped straight across; Action, ActionReason and their usages must be designed. Build the reason list from the master tables UNION the codes actually used, because used codes can be missing from the master. [confirmed]

13. A rehire needs two periods of service: a distinct AssignmentNumber and WorkTermsNumber for each, the first starting on original hire and the second on last hire. Build the earlier period only when `EmpHJob` shows both an employed and a terminated row for it; otherwise load a normal hire from the last hire date. [reported; the incomplete-history cases were confirmed]

14. Worker.StartDate and Assignment.DateStart must follow the same rehire rule. Using original hire on every Worker row leaves mismatches for rehires whose earlier period is not loaded, so reconcile the two files on PersonNumber and date. [confirmed]

15. When one assignment has several dated rows, set EffectiveEndDate to the next EffectiveStartDate minus one day, per person and period, and leave the last row open. [reported]

16. A legacy person table with current values only has no history to convert. Emit one Worker row per person and put dated events on the assignment; a second "latest" Worker row is a no-change update. [reported]

17. UltiPro `EecScheduledWorkHrs` was held per biweekly period, so pairing it with Frequency `W` doubles hours and FTE. Check the pay frequency and halve it; take StandardHours from `Company.CmpFTEWorkHrs`, since `EecWeeklyHours` can be zero throughout. [confirmed]

18. Fusion AssignmentCategory (`EMP_CAT`: FR, FT, PR, PT) combines full/part time with regular/temporary, while UltiPro letters combine full/part time with hourly/salaried. Matching by letter labels salaried staff as temporary; derive the value from full/part time plus employee type. [confirmed against the template lookup list only]

19. A status CASE that covers only A, T and L leaves other UltiPro statuses (S, O, R) null in the required AssignmentStatusTypeCode. Profile every status and agree the leave and suspended mapping, including SUSPEND_PROCESS versus SUSPEND_NO_PROCESS. [confirmed]

20. AssignmentSupervisor rows depend on the manager already existing: a sample file fails almost entirely if the managers are not in the pod. Include the managers in any test sample, leave out and report rows with no manager, and flag managers whose assignment starts after the row date. [confirmed for the sample gap; Fusion's date rule reported]

21. UltiPro `PhoneNumbers.Number` holds the whole number, sometimes with punctuation or a leading 1. Clean it, split area code and number only at exactly 10 digits, and list short or malformed numbers for correction, because a trial load rejected them in volume. [confirmed for the split; load failures reported]

22. UltiPro phone `TypeCode` is mostly Z, so derive the type from the join path (home, work, mobile) and then crosswalk to `PHONE_TYPE`. Remove duplicates again after the crosswalk on PersonNumber, PhoneType, AreaCode and PhoneNumber, since several source types collapse into one. [confirmed]

23. UltiPro's primary and alternate email columns do not mean work and home, and often repeat one address. Set EmailType by domain, drop case-insensitive duplicates, emit exactly one PrimaryFlag = Y, and flag addresses shared by several people. [confirmed]

24. UltiPro home addresses come from `iEmpPers.AddressID` to `Addresses`, and some IDs do not resolve, so report those people. Convert ISO-3 countries to ISO-2, including US territories, and repair ZIP+4 values that lack the hyphen. [confirmed]

25. In SQL Server, `ISNULL(col,'Required-Blank')` takes the column's own length and truncates the marker, so a check for the full text misses it. Cast to `varchar(4000)` inside the ISNULL, and strip markers and review columns before building the .dat. [confirmed]
