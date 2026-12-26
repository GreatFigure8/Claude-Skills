# Lessons from past projects: compensation

Generalized from real conversion and support work. **[confirmed]** means the work itself showed it: a query ran, or a load returned that result. **[reported]** means someone
stated it and nobody proved it. Treat both as leads to check on the user's own pod, not as Oracle documentation.

**Coverage:** thin. All of it is UltiPro pay history into Salary.dat. Nothing covers rate definitions, grade rates, salary components
or SQL on Fusion salary tables, and no load result was seen.

## From UltiPro to Salary.dat

1. For hourly staff, UltiPro `EecAnnSalary` and `EjhAnnSalary` are computed (rate × scheduled hours × 26), not agreed pay. Load the hourly rate when pay type is H and the annual salary when it is S; leave anything else blank and flag it. [confirmed]

2. People move between hourly and salaried, so today's pay type misreads older rows. Take the pay type from each `EmpHJob` history row. [confirmed]

3. UltiPro `EjhIsRateChange` misses real pay changes, about a quarter in one sample. Ignore the flag and compare pay amount and pay type with the previous row (`LAG`). [confirmed]

4. Several pay changes on one date create duplicate Salary user keys. Keep only the last of the day, ordered by `EjhJobEffDate`, `EjhDateTimeCreated`, `AuditKey`. [confirmed]

5. When loading a limited window of salary history, always add one carry-in row: the last change before the window. Adding it only for people with no change in the window leaves others without pay until their first change. [reported]

6. Pay dated before the assignment starts cannot load. For a rehire, use only pay from the last hire date onward for the current assignment, and date any fallback row on that same day. [reported]

7. Join `EmpHJob` to the chosen employment on both EEID and company. Joining on EEID alone mixes in pay from the person's other employments. [confirmed on test data]

8. Legacy pay rows can be dated after a worker's termination. Drop them, set each DateTo to the next DateFrom minus one day, and end the last row on the termination date. [reported]

9. UltiPro has no salary basis object, and SalaryBasisName must match a basis configured in the pod exactly. Treat values such as "Hourly" and "Annual" as placeholders and get the configured names before loading. [reported]

10. UltiPro `EecDateOfLastSalReview` is often null or earlier than hire, so it is a poor source for the required Salary DateFrom. Use the effective date of the actual pay change in `EmpHJob`, and fall back to last hire. [confirmed]

11. PersonNumber alone is ambiguous when a person has more than one period of service. Carry the AssignmentNumber through the extract and into Salary.dat so pay attaches to the right assignment. [reported]

12. The first salary row should use the same action as the assignment row on that date (HIRE or REHIRE), with a salary-change action afterwards. Confirm in the pod that each action is allowed for salary before building the file. [reported]
