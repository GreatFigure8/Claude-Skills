# SQL guide: benefits tables

For BIP data models and read-only query tools. Look up columns with
`python scripts/fusion.py table <TABLE> [word]`; don't guess names. Abbreviations are decoded in `crosswalk.md`.

- `BEN_PRTT_ENRT_RSLT` isn't dated like an `_F` table. Coverage runs from `ENRT_CVG_STRT_DT` to `ENRT_CVG_THRU_DT`.
- **Old results stay in the table.** Leave out rows with a status in `PRTT_ENRT_RSLT_STAT_CD` (voided, backed out), and rows
  whose coverage ends before it starts. Without that, people look enrolled twice.
- `SSPNDD_FLAG = 'Y'` isn't in force. `INTERIM_FLAG` marks the temporary cover that stands in for it.
- Waived plans are enrollments too. Exclude them by option or plan when you count who is covered.
- Setup tables end in `_F`: join as of the coverage date.
- The amount per pay period, per month and per year are different columns: `RT_VAL`, `CMCD_RT_VAL`, `ANN_RT_VAL`.

## Who is covered on a date

```sql
SELECT papf.person_number, pgm.name AS program, pl.name AS plan_name, o.name AS option_name,
       r.enrt_cvg_strt_dt, r.enrt_cvg_thru_dt, r.bnft_amt, r.sspndd_flag, r.interim_flag
FROM   ben_prtt_enrt_rslt r
JOIN   per_all_people_f papf
       ON papf.person_id = r.person_id
      AND :p_date BETWEEN papf.effective_start_date AND papf.effective_end_date
JOIN   ben_pl_f pl
       ON pl.pl_id = r.pl_id
      AND :p_date BETWEEN pl.effective_start_date AND pl.effective_end_date
LEFT JOIN ben_pgm_f pgm
       ON pgm.pgm_id = r.pgm_id
      AND :p_date BETWEEN pgm.effective_start_date AND pgm.effective_end_date
LEFT JOIN ben_oipl_f oipl
       ON oipl.oipl_id = r.oipl_id
      AND :p_date BETWEEN oipl.effective_start_date AND oipl.effective_end_date
LEFT JOIN ben_opt_f o
       ON o.opt_id = oipl.opt_id
      AND :p_date BETWEEN o.effective_start_date AND o.effective_end_date
WHERE  :p_date BETWEEN r.enrt_cvg_strt_dt AND NVL(r.enrt_cvg_thru_dt, DATE '4712-12-31')
AND    r.prtt_enrt_rslt_stat_cd IS NULL
```

## What each enrollment costs

```sql
SELECT r.person_id, rv.acty_typ_cd, rv.tx_typ_cd, rv.rt_strt_dt, rv.rt_end_dt,
       rv.rt_val, rv.cmcd_rt_val, rv.ann_rt_val
FROM   ben_prtt_rt_val rv
JOIN   ben_prtt_enrt_rslt r
       ON r.prtt_enrt_rslt_id = rv.prtt_enrt_rslt_id
WHERE  r.person_id = :p_person_id
AND    rv.prtt_rt_val_stat_cd IS NULL
AND    :p_date BETWEEN rv.rt_strt_dt AND NVL(rv.rt_end_dt, DATE '4712-12-31')
```

`ACTY_TYP_CD` separates the worker's contribution from the employer's. `ELEMENT_ENTRY_VALUE_ID` leads to payroll.

## Life events

```sql
SELECT pil.lf_evt_ocrd_dt, l.name AS life_event, pil.per_in_ler_stat_cd, pil.strtd_dt, pil.procd_dt, pil.clsd_dt
FROM   ben_per_in_ler pil
JOIN   ben_ler_f l
       ON l.ler_id = pil.ler_id
      AND pil.lf_evt_ocrd_dt BETWEEN l.effective_start_date AND l.effective_end_date
WHERE  pil.person_id = :p_person_id
ORDER  BY pil.lf_evt_ocrd_dt DESC
```

## After a load

| Check | How |
|---|---|
| Heads match | covered people by plan and option against the source, on the cutover date |
| Dependents | rows in `BEN_ELIG_CVRD_DPNT` per family tier; family cover with none is an error |
| Beneficiaries | `PCT_DSGD_NUM` adds up to 100 per enrollment and `PRMRY_CNTNGNT_CD` |
| Suspended | `SSPNDD_FLAG = 'Y'`, with the reason in `BEN_PRTT_ENRT_ACTN` |
| Costs | worker and employer rates against the source; a factor of 12, 24 or 26 means the wrong period |
| Events left open | `BEN_PER_IN_LER` with no `CLSD_DT` after you closed them |
