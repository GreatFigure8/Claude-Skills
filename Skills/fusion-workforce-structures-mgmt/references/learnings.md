# Lessons from past projects: workforce structures

Generalized from real conversion and support work. **[confirmed]** means the work itself showed it: a query ran, or a load returned that result. **[reported]** means someone
stated it and nobody proved it. Treat both as leads to check on the user's own pod, not as Oracle documentation.

**Coverage:** thin. Every line is about the source side, mostly UltiPro. Nothing covers a job, position, location or grade load, or SQL on
Fusion organization tables.

## From UltiPro to Fusion structures

1. UltiPro `EecPositionCode` can be empty for every current and past employment, even when position-control reason codes exist. Prove the column is populated before planning a position conversion; otherwise design positions in Fusion or leave PositionCode and PositionGrade blank. [confirmed]

2. A partly populated grade column is not proof of a grade structure; it can hold one repeated placeholder. Group by value across every candidate column, and deliver an evidenced empty extract if nothing real exists, not invented grades. [confirmed]

3. Documented UltiPro columns such as `EecSalaryGrade` may be missing from a given replica, and the query then fails with `Invalid column name`. Check `INFORMATION_SCHEMA.COLUMNS` before running supplied SQL. [confirmed]

4. Mapping Fusion department to the UltiPro role-group level alone loses the work site. Agree whether a department is the site, the role group or a combination before building Organization and Assignment.DepartmentName, because both must use the same name. [confirmed for the gap]

5. When several `OrgLevel` levels are combined into one organization list, descriptions repeat even where codes stay unique. Test both for duplicates, and build the unique Name from the code, not the description alone. [confirmed]

6. `OrgStatus = 'A'` in UltiPro does not mean an organization is in use; closed units can stay active. Add active headcount to the extract and have the business decide whether zero-headcount organizations load. [confirmed]

7. UltiPro `OrgLevel` has no effective date, classification or set code. Agree one EffectiveStartDate with the business and take classification and SetCode from the Fusion configuration, not from audit timestamps. [confirmed for the source]

8. Picking the home company as LegalEmployerName can return dissolved entities that are not legal employers in Fusion, and those rows fail lookup. Map or exclude them once and share the rule across Worker, Assignment and Seniority. [confirmed for the source; load failure reported]

9. UltiPro has no real equivalent of BusinessUnitShortCode, and the company code used as a stand-in is space-padded. RTRIM it, and replace it with the short code configured in the pod before loading. [confirmed]

10. UltiPro `EecJobtitle` is mostly blank, so using it for AssignmentName leaves most workers without a title. Use the job description from the job code table instead. [confirmed for the blanks; alternative reported]

11. Filtering to the main company removes the `EmpComp` duplication but also silently drops people employed only in other entities. Count people per company and get the scope signed off. [confirmed]
