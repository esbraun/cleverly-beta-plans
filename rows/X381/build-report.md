# X381 build report

## Open questions

**What should happen when the full first-order paired curve has zero design SE but varies by row?** This blocks sign-off. With 80 identical clusters, BASE returns an experimental assessment on both scales. The build reaches `_pair_lost` and raises `ZeroDivisionError`. The loading norm is 35.78, the paired SE is exactly zero and the numerator of τ is 6.82e-17 on the difference scale and 1.80e-16 on the log-ratio scale. The constant-loss refusal does not apply. Rev 4 does not define this ratio. I left the decision open without adding a floor or a new refusal.

```python
import numpy as np
import pandas as pd
from tests.unit.test_score_silent_cells import assess

d = pd.DataFrame(dict(
    S=np.tile(np.repeat([0., 1.], 4), 80),
    W=np.tile([-1., 1.], 320),
    A=np.tile([0., 0., 1., 1.], 160),
    psu=np.repeat(np.arange(80), 8),
    Y=np.tile([1., 0., 0., 1., 0., 1., 1., 0.], 80),
))
for scale in ("difference", "log_ratio"):
    try:
        print(assess(d.assign(Z=-d.S), scale, cluster="psu").status)
    except ZeroDivisionError as exc:
        print(scale, exc)
```

**Is the second nonordinary label loss acceptable?** The plan reports one for a binary score with 1e-8 noise. Here seeds 22 and 165 both retain intervals but change from supported to experimental. Their deciding counts fall from 47.12 to 38.16 and 46.20 to 39.27. The frozen trial gives exactly the same results as the build. I kept the existing 40-unit rule. Run `labels.py` against BASE, trial and build to reproduce both cases.

## Scope and departures

The library is on `codex/x381` at `fcae02df915bfdb07c1e94d8c87d6d709453331f`. All §3 locations matched BASE. The cited line 2788 is the first parameter of `_corrected_scores`, defined at 2787. I applied the patch only to a separate copy, froze seven hashes and verified them again. No trial switches or raw-array adapter shipped.

- The common fitted-copy check also serves `targeting_curve`. Masking it unconditionally rejected a curve BASE accepted. I split out the row selection so targeting still checks all rows.
- The trial omitted cluster centring weights in the new variance call. The static review caught this. The final call uses the row's observation mass and centres the lost contribution accordingly for clusters. Eight independent delete-one comparisons agreed, including missing outcomes and saved fits.
- The draft T3 SE check alone let the subtraction mutation pass here. I added the identity that the two softplus changes at zero differ by the step. No existing tolerance changed.
- The first replay preceded the cluster repair. I repeated the full requested replay, comparisons and witnesses on the final source. The strict gate output and rank comparison were byte-identical across runs.
- I used offline docs settings and scoped the impact tool's Git diffs to edited areas. The test search exceeded 150 files, so I used the requested nearest-file and BASE-failures-only rule.

## Files and merge review

Under `tmle/src/cleverly/`:

- `effect_curves.py` adds `_Axis`, `_axis`, `_softplus_change`, `_PairLoading` and `_pair_lost` with its error and norm calculations. It changes `_log_ratio_numerators`, `_target_scores`, `_alternate_log_ratio` including `solve` and the round projections, `_one_step_estimates`, `score_assessment` including `built`, `_corrected_scores`, and `_SilentScores.calibration` and `.paired`.
- `inference/_projection_leverage.py` adds `Corrected.rows` and `Corrected.mapped`, and changes `Corrected.keeping` and `Corrected.coefficient`. After X380 lands, recheck the `_corrected_scores` call to `correct` against the linear stage and wrapper. The joint correction must keep the extra paired column, apply the calibration maps once, preserve the original deciding design and retain the map through `keeping`. Recheck offsets, combinations and replicate covariance.
- `study.py` changes `IdentifiedEffect._external_score`, `_assess_score_with_fit`, `targeting_curve` and the `assess_score` docstring, and adds `_external_score_on`. Preserve the two row selections when merging X394 and later X385.

Under `tmle/tests/unit/`, `test_score_assessment_tmle.py` and `test_score_silent_cells.py` contain the new cases and adapt the private calls, deliberate broken span, paired deciding count, near-pair refusal and strict statuses. `test_projection_fold_rank.py` and `test_projection_pull_factors.py` compare coefficients in the coordinates seen by each spy. `test_conditional_contrast.py` expects the prescribed positive-weight wording and still checks zero learner calls. `test_learned_rule_fold_covariance_sites.py` registers the fixed-score variance calculation, which has no learned rule. No existing test was weakened.

Documentation changed in `tmle/docs/technical-reference/conditional-effects.md`, `method-evidence/score-assessment.md` in that directory, and `tmle/tests/canonical/recorded-before.md`. The report and evidence are in `plans/rows/X381/build-report.md` and `plans/rows/X381/evidence/build/`. The plan and BASE are unchanged. Nothing was committed or pushed.

## Section 4

The same 62 selected cases passed on the frozen trial and build. All 28 named probe mutations and four additional controls failed as intended and were removed. T7 also ran directly against BASE.

| Test | Result and mutation |
|---|---|
| T1 | Exact law passed on both scales at six units. No spread and missing intercept map each failed. |
| T2 | Rows, clusters, levels and timestamp passed. No centring, unmapped curve and unmapped deciding vector each failed. |
| T3 | Rank five and SE agreement within 0.1% passed. Raw risk columns and direct subtraction each failed. |
| T4 | Excluded values, row order, rank and equality passed. No mask and no fill each failed. |
| T5 | Both scores passed the spacing and magnitude boundaries. Eight spacings and 1e31 each failed. |
| T6 | Reciprocal units passed. Swapping the maps failed. |
| T7 | Strict statuses passed. BASE failed at 5e-11 and 1e10. |
| T8 | Substitution and one-step agreed. Raw coordinates missed by 0.00399 here versus 0.25 in the plan, both above 1e-8. |
| T9 | First draws matched all committed property estimates within 1e-8 SE. Removing the intercept translation failed. |
| T10 | Opposite tiny scores passed. A rounded gap, separate losses, differenced corrected curves and unscaled deciding vector each failed. |
| T11 | Four cycling fits settled supported. Last-rank fallback, count-based labelling and a zero negligible-distance limit each failed. |
| T12 | Both redundant binary pairs retained rank four and the same line. No mutation specified. |
| T13 | Unequal units preserved the other score's rows. Two-column reconstruction and unscaled plug-in terms each failed. |
| T14 | Draw 977 settled experimental after dropping two directions. The old 1e-3 bound failed. |
| T15 | Both scales and the uneven-noise cases passed. Omitting δ, τ, its mean or its SE, using row errors for clusters, and ignoring replicate weights each failed. |
| T16 | The fitted copy was refused. Comparing all rows failed. |

Reading standardized scores in the existing binary silent-cell test also failed. The guard checks covered first fits, saved inputs and result round trips on both scales with rows, folds, weights, clusters, weighted clusters, JK1 and missing outcomes. Baseline strata and bootstrap retained their existing refusals. There is no supported fast-bootstrap score path.

## BASE and trial comparisons

No ordinary supported interval was lost. All ordinary fits that settled on BASE settled here. Of 2,288 ordinary draws, one BASE failure now settles experimental. The maximum difference-scale estimate and SE moves were 2.76e-11 and 4.94e-12 SE. Full-rank log-ratio maxima were 3.15e-11 and 7.41e-12 SE. Nine rank-seven fits moved by at most 0.0152 SE.

| Constant-offset log-ratio ranks | Fits | Largest estimate move | Largest own-row SE move |
|---|---:|---:|---:|
| 6 → 6 | 1,689 | 3.37e-7 SE | 3.02e-7 SE |
| 5 → 6 | 435 | 0.392 SE | 0.0943 SE |
| 5 → 5 | 620 | 6.03e-5 SE | 1.60e-5 SE |

At full rank 123 paired SEs moved over 1e-6, by at most 2.01%, as anticipated. The 1e-6 gates passed. The broader 5,000-fit sweep matched the frozen trial exactly here. BASE failed six fits. The build refused 106 noisy pairs, including 21 supported on BASE versus 20 in the plan. It gained 531 supported fits versus 550 reported. The two other losses are described above. Redundant pairs never changed rank.

All 34 non-assessment record hashes matched BASE with the same provenance clock. Without fixing the clock, only two creation timestamps differed among 2,165 targeting-record fields. Checks covered point projections, working models, folds, strata, weights, clusters, JK1, JKn, BRR, longitudinal means and risks, SDR, hazards, blips, jackknife, refits and targeting curves. These are measured route checks, not an exhaustive proof over all inputs.

## Replay and review witnesses

**38,400 successful fits, 197,000 matched rows, zero changed verdicts in 49 cells.** The two workers each saved 19,200 draws. All 32,400 log-ratio draws ran, with 27, 49 and 155 reduced fits in `single_crr_4k`, `paired_crr_4k` and `paired_crr_dr_4k`. Each of the six difference groups contributed 1,000 draws and none reduced rank. The largest changes were 0.0035 coverage, 0.01495 SE ratio and 0.0000767 standardized bias. The largest individual estimate move against committed data was 0.313 SE in the wrong-regression log-ratio group.

The rev 3 jitter and single-score witnesses passed using the rev 4 error measure. Rev 4 refused 60/60 bounded, 15/15 bounded with wrong regression, 30/30 cubic and 30/30 omitted-regression near pairs. The wider bounded case covered 57/60 and the forced cubic gap 28/30. All 500 practical comparisons returned, 250 below full rank. The cluster and JK1 laws covered 39/40 and 40/40 at both gaps. The wrong-regression law refused 39 near pairs and covered the survivor. The nearest-neighbour law covered none at either rank. Seed 2014 had eight quiet events and a 0.4792 SE discrepancy.

## Commands and limits

`evidence/build/README.md` gives the complete commands. The runner verified `cleverly.__file__`, disabled bytecode and used fresh test temporary directories.

| Command or script | Last result |
|---|---|
| `freeze.py`, `trial.py`, selected pytest | 7 hashes unchanged, 62 passed on each |
| `mutations.py`, `controls.py`, `guards.py`, `weighted.py` | 32 mutations detected, T7 failed twice on BASE, guard checks passed |
| `bits.py`, `target_fields.py`, `labels.py`, `zero.py` | 34 equal hashes, two timestamp differences, two label losses, two zero divisions |
| `replay.ps1`, `replay_gates.py ../scratch/refits 1000 gates` | 0 changed verdicts, largest standardized bias change 7.6617e-5 |
| `comparison.py`, `trial_sweep.py`, `witness.py` | rank gates passed, 5,000 trial matches, review results above |
| Four edited test modules | 343 passed |
| Static pytest with two workers | 12,097 passed, 19 failed, 1 skipped before repairs |
| `selection.py`, remaining 84 of 90 selected files | 464 candidates, 5,277 passed, 25 failed, 3 skipped before repairs |
| BASE pytest on 31 distinct failures | 26 failed, 5 passed |
| Affected-file reruns | 807 passed, 100 passed, final ledger 583 passed |
| `ruff check .`, `ruff format --check .`, `mypy` | All checks passed, 4,042 formatted, 412 source files clean |
| `tests.prose`, scoped `tests.docs_impact --worktree`, numpydoc | Both pages checked, PASS with four waivers, nine clean objects |
| Offline `nox -s docs` | Failed importing `myst_nb` |
| `collect.py`, scoped `git diff --check` | All evidence checks passed, no whitespace errors |

All five build-only test failures passed after repair. Of the remaining 26 BASE failures, 13 are Bash startup failures in `test_ci_scope_sites.py`. The other 13 require absent study data under `tests/canonical/`: `continuous_time_longitudinal/longitudinal-rows.csv.gz` and `property-replicates.parquet` in `projection_thin_cells`, `replicate_thin_projections`, `working_model_few_events`, `snmm_clustered_thin`, `drtmle` and `drtmle_stratified`. Those artifact checks, the full Sphinx build and the unselected CI suite remain unverified.
