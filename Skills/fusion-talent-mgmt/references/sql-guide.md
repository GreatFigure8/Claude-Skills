# SQL guide: talent tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names.

- `HRT_PROFILE_ITEMS` holds every section in one table. Always filter by content type or section.
- Its generic columns (`ITEM_TEXT…`, `ITEM_NUMBER…`, `ITEM_DATE…`) depend on the content type. Look at a few rows with
  known values before you name one in a report.
- Profile items have a history: filter on `DATE_FROM` and `DATE_TO`.
- `HRT_*` tables carry `BUSINESS_GROUP_ID` in their keys. Join it too.
- `HRM_PLANS` and `HRM_PLAN_CANDIDATES` keep old versions. Take `LATEST_RECORD_FLAG = 'Y'`.
- `HRG_GOALS` has versions as well: `GOAL_VERSION_TYPE_CODE = 'ACTIVE'` is the live one.

## Items on a person's profile

```sql
SELECT papf.person_number, ct.context_name, ci.name AS item_name, pi.date_from, pi.date_to
FROM   hrt_profiles_b p
JOIN   per_all_people_f papf
       ON papf.person_id = p.person_id
      AND :p_date BETWEEN papf.effective_start_date AND papf.effective_end_date
JOIN   hrt_profile_items pi
       ON pi.profile_id = p.profile_id
JOIN   hrt_content_types_b ct
       ON ct.content_type_id = pi.content_type_id
      AND ct.business_group_id = pi.business_group_id
LEFT JOIN hrt_content_items_vl ci
       ON ci.content_item_id = pi.content_item_id
WHERE  p.person_id IS NOT NULL
AND    :p_date BETWEEN NVL(pi.date_from, :p_date) AND NVL(pi.date_to, DATE '4712-12-31')
AND    ct.context_name = :p_context
```

Find the context names in your pod with `SELECT context_name FROM hrt_content_types_b`. An item with no content item was
typed in free text.

## Goals in a plan

```sql
SELECT g.person_id, gpt.goal_plan_name, g.goal_name, g.status_code, g.percent_complete_code,
       g.start_date, g.target_completion_date, gpg.weighting
FROM   hrg_goal_plan_goals gpg
JOIN   hrg_goals g
       ON g.goal_id = gpg.goal_id
JOIN   hrg_goal_plans_tl gpt
       ON gpt.goal_plan_id = gpg.goal_plan_id
      AND gpt.language = USERENV('LANG')
WHERE  g.goal_version_type_code = 'ACTIVE'
AND    gpg.goal_plan_id = :p_goal_plan_id
```

## Performance documents and ratings

```sql
SELECT e.worker_id, e.name, e.status_code, e.start_date, e.end_date,
       r.role_type_code, r.reference_type, rl.rating_short_descr, r.calculated_rating
FROM   hra_evaluations e
LEFT JOIN hra_eval_ratings r
       ON r.evaluation_id = e.evaluation_id
LEFT JOIN hrt_rating_levels_tl rl
       ON rl.rating_level_id = r.performance_rating_id
      AND rl.language = USERENV('LANG')
WHERE  e.review_period_id = :p_review_period_id
```

One document has many rating rows: per section, per item and per role. `REFERENCE_TYPE` says what was rated. Choose one type
and one role before you count or average.

## Successors

```sql
SELECT pl.plan_name, pl.plan_type, pl.access_type_code, c.person_id, c.readiness_code, c.candidate_ranking
FROM   hrm_plans pl
JOIN   hrm_plan_candidates c
       ON c.plan_id = pl.plan_id
      AND c.latest_record_flag = 'Y'
WHERE  pl.latest_record_flag = 'Y'
AND    pl.status = 'ACTIVE'
```

## After a load

| Check | How |
|---|---|
| Items per content type | counts by `CONTEXT_NAME` against the source |
| Free text items | rows with no `CONTENT_ITEM_ID` where the catalog should have matched |
| Duplicates | same profile, content item and `DATE_FROM` twice |
| Goals outside a plan | performance goals with no row in `HRG_GOAL_PLAN_GOALS` |
| Weights | `WEIGHTING` adds up to 100 per person and plan, where the plan enforces it |
| Document status | counts by `STATUS_CODE` in `HRA_EVALUATIONS` |
| Plans open to all | `ACCESS_TYPE_CODE` other than `PRIVATE` in `HRM_PLANS`, reviewed by HR |
