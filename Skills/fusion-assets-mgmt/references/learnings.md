# Lessons from past projects: fixed assets

Generalized from real conversion and support work. **[confirmed]** means the work itself showed it: a query ran, or a load returned that result. **[reported]** means someone
stated it and nobody proved it. Treat both as leads to check on the user's own pod, not as Oracle documentation.

**Coverage:** thin. It rests on one template fill and one template review. No asset or project import was seen. Lines 11 to 15 are about
construction in progress and capital projects.

1. An asset register often shows two books side by side on one row. FA_MASS_ADDITIONS needs one row per asset per book, each with its own cost, date in service, life, accumulated depreciation and YTD depreciation, so unpivot the register before mapping. [confirmed]
2. After filtering unloadable rows, the two books can hold different sets of assets. Compare the asset list by book and get the difference explained rather than comparing totals only. [confirmed]
3. Accounting-basis labels in a register (GAAP, IFRS, tax) are not Fusion asset book codes. Get the real BOOK_TYPE_CODE values from the target, and ask about statutory or tax books, which the extract may leave out entirely. [reported]
4. Registers often hold life as decimal years in a text column, while the asset import takes months. Convert with ROUND(years * 12) and check that the result matches a life allowed for the category and method. [reported]
5. The Mass Additions distribution sheet joins to its asset row by Interface Line Number, although the template does not star that column there. If the file is split into batches, keep the numbering identical in both sheets of each batch. [confirmed]
6. The starred columns are not the full requirement. Category and date in service are needed when posting status is POST, and method and life when depreciation is on; the template does not say so and the gap appears only as import errors. Validate these rules in the extract. [reported]
7. A register extract normally has no asset clearing account, no Fusion depreciation expense account and only a legacy location code. Plan three crosswalks (category, location, expense account) and a clearing account decision before building distributions. [confirmed]
8. Check that the category crosswalk is populated, not just present: a legacy asset-class table had a Fusion remap column that was empty on every row. Build major/minor category from the legacy class and get Fixed Assets to approve it. [confirmed]
9. Register exports contain repeated header rows, section-code rows, blanks and grand totals. Remove them by rule (asset number and cost both valid), then use the removed grand total as the control figure. [confirmed]
10. Rows with zero or negative cost, zero life or an "out of period" method do not load as normal additions. Report them as an exception list for Fixed Assets to classify (retired, credit, fully depreciated) instead of dropping them silently. [reported]
11. Keep construction-in-progress out of the in-service asset load and give it its own path (project or CIP balance). CIP can hide in a dedicated legacy company as well as in an asset class, so filter on both. [confirmed]
12. `PJF_PROJECTS_ALL_XFACE` has no project type column. The type comes from the template named in SOURCE_TEMPLATE_NUMBER or SOURCE_TEMPLATE_NAME, so create one project template per capital project type, with capitalizable flags set on its tasks, before mapping projects. [confirmed]
13. The AX Project module can be empty while capital project codes live as a free-text financial dimension with no dates, status or tasks. Check PROJTABLE first; if it is empty, build projects from the ledger dimension, strip non-project tags, and define "open" by recent posting. [confirmed]
14. A legacy site dimension can mix sites, head-office departments, in-site concessions and consolidation entities in one list. Split it by family before using it for asset location or project organization; only the site family is a location. [confirmed]
15. PROJECT_NUMBER and SOURCE_PROJECT_REFERENCE both hold 25 characters, so a composite of legacy project and site must fit that limit. Test the longest combination, and carry the legacy code on the task (SOURCE_TASK_REFERENCE, 100 characters) if you need more lineage. [confirmed]
