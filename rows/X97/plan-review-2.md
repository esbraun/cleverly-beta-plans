# X97 part B: re-review of plan rev 2

**Verdict: implement.**

Counts: 0 blockers, 0 majors, 1 minor, 2 nits.

Plan rev 2 is plans commit `4a9bd52`, read against cleverly-tmle `f22208d8`. The scope is the
"Rev 2" table and the sections it changed (1, 2.4, 2.6, 3.1, 3.2, 4, 5.1, 5.2, 6, 7 and 8).
Section 9 records that part C was dropped, and I did not review it. All 14 findings of
`plan-review.md` are resolved. I re-ran every number that changed. The one new minor is in the
pilot command of 5.2. It is cheap to fix, and the design test would catch it.

## Scratch checks

The scripts are in `/tmp/claude-0/-home-user/53f32b06-63c0-5b6a-b81d-a015bb144e18/scratchpad/x97review2/six.py`
(my own code: an exact-law pooled logistic fluctuation over the six cells, with no sampling)
and `scratchpad/x97review/` from round 1.

`python six.py` printed:

```text
treated counts [20. 40. 60. 40. 20. 60.] Q0*counts [11. 24. 42. 16. 17. 30.] [18. 8. 9. 14. 36. 5.]
witness psi12 -0.180  psiL12 -0.018892  resid 0.5514
rank L paired 8 (smallest singular value 0.0124)  rank L single 5  rank d paired 3
d rank 3 TMLE err 3.6e-16 plugin miss 0.9633
  (a) paired miss 0.03162
L rank 8 TMLE err 3.3e-16 plugin miss 2.1154
  (a) paired miss 0.008412   (b) contrast max miss 0.2238
  (c) frozen paired fit max miss 0.07602   (c) frozen single fit max miss 0.08698
d T2 separate-fit paired miss 0.001481
   T8 identity err 5.6e-16  initial one-step vs TMLE 0.06012  untrunc covariate identity break 0.2115
L T2 separate-fit paired miss 0.002411
   T8 identity err 4.7e-16  initial one-step vs TMLE 0.8940  untrunc covariate identity break 0.1368
d T2 at (0.3,0.7) 0.000331
T17 relative beta shift after one round: 0.879 (oracle g, single), 0.880 (oracle g, paired),
    0.985 and 0.923 (g_bounds 0.45-0.55)
```

## Findings of rev 1: resolution

| # | sev. | remediation in rev 2 | resolved? | evidence |
| --- | --- | --- | --- | --- |
| 1 | major | T2, T7 and T8 move to a six-cell law, with a rank assertion before any mutation | **yes** | Every count is an integer. The spans have rank 8 of 12, 5 of 12 and 3 of 6. All witness numbers, mutation misses and T2/T8 values reproduce to the digits the plan prints (block above). Every mutation exceeds the 1e-3 floor. At `(0.3, 0.7)` the T2 miss is 3.3e-4, so the tighter bounds are needed, as the plan says |
| 2 | major | three cluster cases, and T12 at 20, 5 and 2 clusters | **yes** | The section 1 text matches `cluster.py:568-697` and `_inference_status.py:85-98`. The doctests give 9 clusters → `few_cluster_plugin`, 10 → `influence_curve`, 2 → `no_cluster_variance_plugin`, and `cluster_reference_df` of 5 clusters = 3, of 12 = 10 (J − 2), so 20 gives df 18. 3.2 skips `cluster_reference_df` below 3. Folds cap at the cluster count (`crossfit.py:1200`), so the 2- and 5-cluster cases can be reached |
| 3 | major | full declared run on the local queue. Targeted rerun withdrawn | **yes** | 5.2 states all three failed conditions correctly. The command uses only `--output` and `--jobs` (`declared_run.py:159-161`). Thread variables are set. 51 CPU-hours over 16 cores is about 3.2 hours. The run is filed last |
| 4 | major | fresh declaration: 2,400-replication TMLE pilot, recomputed design test, `regenerate.py` paragraph, design review, smoke | **yes**, with minor N1 | `test_conditional_projection_design.py:234-243` requires `REPLICATES = 2_400` for every GLM pilot row (`conditional_projection_pilot.py:45`). The `--groups` and `--raw` options exist (`:171-176`). Its fixture asserts `calibration_family_pooled` 0.962 ≥ 0.95 (`:229-230`), and 5.2 states what happens if it drops below 0.95 |
| 5 | minor | `DataError` above `_UNSOLVED`, and T17 | **yes** | `_UNSOLVED = 1e-6` at `targeting.py:158`. With the cap at 1 the shift is 0.88 to 0.99, far above 1e-6, so T17 can fail |
| 6 | minor | arrays captured at `f22208d8`, compared with `np.array_equal`, recorded in progress | **yes** | `_misspecified()` exists (`test_targeting_curves.py:382`), and the non-oracle identity tests are at `:424-475`. Not committing the arrays fits the version-tolerance rule in CLAUDE.md |
| 7 | minor | six files added | **yes** | All six named in 3.2, 5.1 and 6 |
| 8 | minor | through finding 4 | **yes** | The no-compare TMLE is piloted on the `assess` law. The `paired_2k` stand-in is rejected for the right reason |
| 9 | minor | units restated | **yes** | -0.70 and -7.2 own SD. The false claim of independence is removed |
| 10 | minor | no `roadmap=` | **yes** | `roadmap: str | None = None` at `exceptions.py:109`. `test_causal_study.py` asserts `record.roadmap is None` |
| 11 | nit | truncation condition added | **yes** | 2.6 |
| 12 | nit | 0.9927 and 0.976 | **yes** | matches round 1's `calibration_pass` output |
| 13 | nit | seeds `20261297` and `20261298` | **yes** | `grep -rn "2026129[78]" tests src docs` finds nothing |
| 14 | nit | compare-dependence noted, and EconML versions named | **yes** | 2.4, 6 and 8 |

## The rejected alternative in 2.4

The alternative was to keep the single-score path a one-step and make only the paired path a
TMLE. The rejection holds. I checked each of its three grounds.

- **Split estimator.** With `compare=`, the singles have to come from the paired `Q*`. A paired
  row built from separate fits misses the joint one by 0.0015 (difference) and 0.0024 (log
  ratio) on the six-cell law. Without `compare=`, the same parameter would then come from the
  one-step.
- **Log-ratio weakness.** The one-step log-ratio calibration has weights `D_t + D_r` that can be
  negative, and a Jacobian built from other weights (`effect_curves.py:845-853`). On the
  six-cell law the initial one-step differs from the TMLE by 0.894 on that scale.
- **Unbounded below.** The difference-scale one-step risk difference has no floor. The TMLE's
  is `-Var_n(tau*)`, shown exactly in round 1.

These are statistical grounds. Keeping the one-step to avoid the 51 CPU-hour rerun would trade
quality for study time.

## New findings

### N1. minor: the pilot's `--summarize` overwrites the whole pilot CSV

Evidence. `summarize(raw)` reads only the `raw/<label>.json` files that exist
(`tests/studies/conditional_projection_pilot.py:127-131`). `main` then writes the result over
`PILOT_CSV` (`:184-185`). Run on a raw directory that holds only `assess_score_2k.json`, as 5.2
step 1 does, it replaces the committed `conditional_projection_pilot.csv` with three rows. That
deletes every other group's pilot rows. `test_the_pilot_covers_every_calibration_row_on_its_own_stream`
(`test_conditional_projection_design.py:233-246`) would then fail, so nothing wrong could pass
unnoticed, but the step as written does not produce what 5.2 says ("its three rows replace lines
32 to 34").

Remediation. Summarize the new raw directory into a scratch frame and splice its three rows
into the committed CSV in place of lines 32 to 34. Or add a `--groups` filter to
`--summarize` that keeps the other rows, with a unit test.

### N2. nit: T8's computed values are for the difference scale only

The plan gives 0.060 (initial one-step against the TMLE) and 0.212 (untruncated covariate).
These are difference-scale values. On the log-ratio scale I get 0.894 and 0.137. Both clear the
floors. Give both scales in T8.

### N3. nit: the citation for building the six-cell law

"As the targeting-curve tests build theirs (`test_targeting_curves.py:66-105`)" is
approximately right. The saturated learners come from elsewhere: `CellMeans` from
`tests/discrete_law_longitudinal.py:579` and `SaturatedCategorical` from
`tests/discrete_law_oat.py:122` (imported at `test_targeting_curves.py:47-48`). Cite those.
