# Audit evidence from X146 (learners, Super Learner, cross-fitting) for X138

Scale cells of audit row X146 (plan section 4), run with the X145 harness against cleverly-tmle
`7fec4e78` on a 4-core cloud session. Point ATE, binary outcome, n = 100,000, p = 100 (355 encoded
columns; p = 300 gives about 1,065), 10 outer folds, 20 nuisance fits per estimate. Wall and
overhead are warm medians of 3 repeats unless the row says otherwise. Overhead is wall time
with no learner call running. Tables and specs:
[R1](../X146/scale/R1-table.md), [threads](../X146/scale/threads-table.md),
[R0 and R2](../X146/scale/R0-R2-table.md), [Super Learner pilot](../X146/scale/sl-pilot.md),
[specs](../X146/scale/specs/), [route](../X146/probes/scale_routes.py).

## Verdicts against the plan's thresholds

| cell | wall s | learner s | overhead s | peak GB (above data, designs) | verdict |
| --- | --- | --- | --- | --- | --- |
| CatBoost (L1), `keep_learners=True` | 148.3 | 142.3 | 5.9 | 1.74 (3.18) | pass: overhead far under max(2 min, 0.5 x learner); memory under 8 designs and 3 GB |
| LightGBM, 500 trees, 63 leaves | 146.3 | 140.4 | 5.9 | 1.32 (1.98) | pass |
| CatBoost under `thread_limit(4)` | 142.7 | 137.1 | 5.6 | 1.46 (2.17) | pass |
| `GLM` in both slots (R0) | 309.8 | 304.2 | 5.5 | 2.06 (4.84) | pass; the learner time is the library's own GLM (below) |
| `GLM`, `screen_treatment=True` (R0) | 306.1 | 298.4 | 7.7 | 2.10 (5.28) | pass |
| `GLM` at p = 300 (R2, 1 warm repeat) | 2,168 | 2,152 | 16.1 | 5.52 (4.49) | information: see GLM growth |
| `GLM`, `screen_treatment=True`, p = 300 (R2, 1 warm repeat) | 2,217 | 2,193 | 23.8 | 5.55 (5.53) | information |

`planned_fits` matched the counted fits in every cell (20), and for an explicit Super Learner
before its fit (440 candidate fits, below).

## Information for X138

- **GLM growth with p.** The library `GLM` takes about 15 s per fit at 90,000 x 356 and about
  108 s at 90,000 x 1,066: a local exponent of about 1.8 in the encoded width, from the
  Gram-Schmidt rank detection X138 already lists (`_active_columns`). Its peak stays under
  6 designs at both widths. The R2 figures are single warm fits.
- **Outcome screen.** `screen_treatment=True` adds no measurable time or memory to a GLM fit at
  R0 or R2, against X138's source arithmetic of 11.8 copies per screen; X138 may want to rerun its estimate on these cells.
- **n_jobs.** `n_jobs=4` with one CatBoost thread per job: 133.8 s, peak 3.76 GB (10.8 designs,
  3.1 GB above data). `n_jobs=4` with four CatBoost threads per job (oversubscribed): 123.3 s,
  peak 3.84 GB (11.3 designs). Against one job with four threads (142.7 to 148.3 s, about
  1.5 GB), four jobs save at most 17% of the wall time and more than double peak memory. The
  plan's verdict cells run with `n_jobs=1`, so these are read as information, not a memory
  finding. The growth is four concurrent learners, four worker processes' imports and 0.57 GB
  of joblib memmaps (`/dev/shm`), per the [records](../X146/scale/records/). The CatBoost model
  alone peaks at about 1.1 designs above its input at this size (a bare fit, 90,000 x 355).
  Oversubscription costs no time here, so finding X146-F4 stays a documentation fix
  (cleverly-tmle #1018).
- **Explicit Super Learner.** CatBoost plus LightGBM in each slot makes 440 candidate fits per
  estimate (2 slots x 10 outer folds x (10 inner + 1 refit) x 2 candidates), as `planned_fits`
  states. At n = 5,000 the library added about 4 s to 1,653 s. At R1 the extrapolated wall is
  about 11 x the sum of the single-learner cells' learner time, roughly 50 min: an
  extrapolation, not a run.
- **Kept learners and saved results.** With `keep_learners=True` the R1 result pickles to
  369 MB. The kept CatBoost models are a small part of it (0.6 MB each at this size; at
  n = 5,000 keeping adds 2.5 MB to an 8.8 MB result), so the bulk is data-proportional state
  of the result itself, passed to X148 (saved artifacts).
- **A 1,000-level category.** Refused at ingestion (more than 50 levels), before any fit; the
  message's advice is X147-F6.
