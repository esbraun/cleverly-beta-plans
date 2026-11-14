# Fix-3 PR 3 notes (plan rev 6, sections 9.2 to 9.9)

Implementation notes for PR 3's declaration. The plan is `plan.md` rev 6; the review that cleared
it is `plan-review-5.md` (Rev 6 confirmation). This file records the choices the plan leaves
open, the fix of nit R6-1, and the declaration-ready summary.

## R6-1: the width clause's bootstrap, fixed before any run

Fixed here and in `tests/studies/asymmetric_wald_properties.py` (`width_ratio_bound`) before
any fit on C3. Nothing below was chosen after looking at a C3 fit: none has been made.

| item | choice | reason |
| --- | --- | --- |
| statistic | the ratio of mean widths, `sum(skew-widened width) / sum(capped-t width)`, over the cell's shown fits (all 4,000 replicates that did not fail; a C3 fit has no withheld status) | the plan's wording in 9.6 ("ratio of mean widths over the 4,000 fits"), and the quantity 9.7 sized |
| resampling unit | the fit (replicate); each draw resamples fits with replacement and keeps each fit's two widths together (paired) | the fits are iid; the two widths of one fit are dependent, so they are resampled as a pair, as the review asked |
| B | 10,000 (the study's `Margins.bootstrap_replicates`) | the shared default; at an SE of about 0.0006 the Monte Carlo error of a 0.995 quantile at B = 10,000 is below 1e-4 |
| seed | `stream_seed(STUDY, "width_ratio", cell)` under study 2's own `StudyRecord` (entropy `RESAMPLING_SEED = 2026111302`, which `stream_seed` reads from `record.resampling_seed`; corrected per pr3-review m5) | a named stream, disjoint from the property draws, reproducible from the record |
| interval type and bound | percentile; the bound is the 0.995 quantile of the bootstrap ratios, the upper end of the two-sided 99% percentile interval | the same 99% two-sided convention as every Clopper-Pearson bound of the study (the tail clause's "99% CP lower bound" is the 0.005 quantile), and the convention `rev6_sizing.py` used to size the clause (`1.08 - 2.576 se`) |
| fires | on `c3_ey1` or `c3_ate`, the bound exceeds 1.08 | plan 9.6 |
| a failed fit | absent from both sums (the bootstrap draws from the surviving fits) | a failed fit has no width; the falsifier reads no accounting, and C3's linear fits are not expected to fail |

## Choices where the plan is silent

- **The shipped default does not change in the declaration's commits** (plan 7 items 7 and 8: the
  flips follow the run, and a class whose falsifier fires does not flip). As in PR 1 (progress
  D2), the constructions ship as public functions the flip will call, and `ci` does not read them
  yet: `curve_acceleration` (`cleverly.inference`), `ParameterEstimate.acceleration` (computed in
  `__post_init__`, not read by `ci`), `skew_widened_ci` and `mover_ci` (`cleverly.inference`,
  beside `wald_ci`). The study computes its subject intervals with these same functions, so the
  flip changes no arithmetic the study measured. Deferred to the flip, after the run: the
  `components` field and its builders, `_wald_interval` reading 9.2 and 9.3, the inverted p-values
  (T31), the summaries' df column and notes (T33), `interval_scale` values `"mover"` and
  `"skew_t"`, the opt-in tests (T30, T32), the sparse warning text, `msm.py` and
  `effect_curves.py`, 9.8's audit and the docs (9.10).
- **MOVER's correlation** is read from the three variances, `c = (v_1 + v_0 - v_d) / 2` and
  `r = c / (s_1 s_0)`, clipped to `[-1, 1]`. Plan 9.8 states this identity is exact where the
  difference's curve is the difference of its arm curves (every TMLE difference this study fits).
  Reading it from the variances makes the symmetric-arm limit equal the difference's own Wald
  interval exactly, whatever the covariance rule (T29), which is the property 9.2 needs.
- **The arm intervals** MOVER reads are the arms' shipped PR 2 intervals (`plugin_interval`,
  range-logit normal). A difference whose arm is withheld inherits the status (PR 2), so MOVER
  never evaluates an arm at a bound.
- **The primary.** The plan names no primary scenario, and the shared driver needs one. The
  primary is `strata-boundary-mean`'s owner law (`canonical_stratified_tmle`, `boundary_v2`) at
  n = 2,000, R = 1,000, estimand `ate[V=2]`, with MOVER's interval in the shared columns (a
  withheld interval as the point, a miss, as study 1) and the shipped identity interval in
  `primary-shipped.csv`. It is a diagnosis law, read by the reporting policy; the plan's reported
  `boundary_2000_ate` property cell reads the same law at R = 4,000 on its own seeds.
- **Families.** `heldout_coverage` (the nine held-out gated cells), `owner_coverage` (the three
  owner cells), `reported`, `control`, `witness`. Gated rows' `passed` is the two legs on the
  first 2,000 replicates and both tail clauses on all 4,000, plus the paired gain on the owner
  cells. The C3 width clause is a falsifier (9.6), in `falsifiers.csv`; it is also published as
  `width_ratio` and `width_ratio_upper` on every continuous row, and gates no row.
- **Lost fits in the clauses** (failure accounting): the legs read the first 2,000 by replicate
  index, so a lost fit there is a miss in the lower leg and absent from the shown-only upper leg
  (study 1's D13). The tail clause's worst case counts each lost fit as a one-sided miss on the
  side being read, over shown fits plus the lost ones. The paired gain adds lost fits to `c`.
- **Controls per cell.** Differences: `normal_reference_control`, `range_logit_control`,
  `logit_t_control`, `cf_shift_control`. Bounded means: `normal_reference_control`,
  `logit_t_control`. Continuous targets: `normal_reference_control`, `capped_t_control`,
  `cf_shift_control`. `cf_shift_control` is `[psi - se (q - a K), psi + se (q + a K)]` with `q`
  the capped t on a continuous target and `z` on a difference.
- **Witness rows** are summary rows (study 1's D6): their replicates are another cell's fits read
  under a mutated interval. `passed` is true when the mutation fails its heavy-side tail clause.

## What was built (local branch `fix3-pr3` in cleverly-tmle, from `11e9227`; not pushed)

Commits `ee572d43` (library and unit witnesses) and `070cb14d` (study modules and design test).
Checks: `ruff format .` and `ruff check .` clean; `mypy` clean (231 source files; the five new
test modules also clean when named); targeted suite (the two new test files, provenance, canonical
regenerate, runner parity, line endings, property loops, registry, documentation API, the three
small-sample files, inference, serialization, cache keys, sparse influence, few-cluster, band
scale, status registry): 2,589 passed. `STUDY.modules` equals the provenance walk.
`sphinx-build -W --keep-going -b html docs <scratch>` from the project venv: clean (no doc source
changed, so `python -m tests.prose` was not needed).

- `cleverly.inference.curve_acceleration` (DiCiccio-Efron (6.6) over the rows given, `0.0` for a
  zero curve); `ParameterEstimate.acceleration` (init=False, over the carrying rows, centred under
  the covariance rule, `None` when clustered or the variance is not positive and finite);
  `skew_widened_ci`, `cornish_fisher_factor`, `implied_correlation`, `mover_ci` in
  `cleverly.inference.delta`. `ci` reads none of them.
- `tests/unit/test_asymmetric_intervals.py`: T26 (written-out value, symmetry, scale, sign, mask,
  centring with a mutation control), the estimate's acceleration (mask mutation control, `None`
  cases, `ci` unchanged), T27 (sign, two-sided shift and no-widening mutations, each rejected),
  T28 (`a = 0` is the capped t; a 3-df fixture reads the cap), T29 (Wald identity at r in
  {-0.5, 0, 0.5}; an `r = 0.4` asymmetric fixture written out, with the correlation term's nonzero
  witness; mutations dropping the r term, swapping each arm's sides, flipping r's sign, each
  rejected; symmetric arms of a real L1 fit reproduce its difference's Wald interval to 1e-10).
- Study modules, not registered (study 1's precedent): `tests/studies/asymmetric_wald_laws.py`,
  `asymmetric_wald.py`, `asymmetric_wald_properties.py`; `tests/canonical/asymmetric_wald/
  regenerate.py` with the declared red-cell reading and the R6-1 bootstrap.
- `tests/unit/test_asymmetric_wald_design.py`: every number of `rev5_design.out` (18 estimand
  lines, the per-law lines, the diagnosis reference block), `width_predict.out` (10 lines) and
  `rev6_sizing.out` (max tail 193 and 103, the 12 per-cell probabilities, the gains product, family
  0.9720, designed chance 0.9032, the trade table, the single-R families 0.9721 and 1.0000, the
  tail-fire table, witness powers 0.99621 and 1.00000, the width-clause midpoints 1.0785 and
  1.0788), recomputed from the modules at half a unit of the last printed digit; parity of the
  vector intervals with the library on L1 fits and synthetic rows; synthetic-row tests of the
  split legs, the tail clause either side of 193/194, a mutation reading the tails on 2,000 only,
  lost fits in the accounting candidates, the witness, the width bound (reproducible, paired,
  about 2.576 SE above the point), the falsifier truth table, the MOVER-against-identity direction
  with its mutation, and a full `property_accounting` pass over the declared clauses.
- Held-out samplers are checked by sample moments of observed variables (`P(V)`, `P(A = 1 | V = 2)`,
  `E[Y | A, V = 2]`, and on C1 to C3 the residual `Y - Q(A, W, V)`'s variance and skewness per arm)
  on one 200,000-row draw per law, seeds 1 and 2. **No estimator was fitted on D1, D2, C1, C2 or
  C3**; no estimate or interval was computed on them.

## Declaration-ready summary

**What the run fits.** 14 property groups at R = 4,000 each (56,000 fits): D1 (n = 3,000), D2
(2,000), C1 (2,500), C2 (2,000), C3 (2,500); diagnosis/owner groups `ho_sparse_treat` (H1),
`ho_hurdle` (H2), `lognormal06`, `student`, `lognormal`, `boundary_2000`, `boundary_1000`, `rare`,
`identity_msm` (n = 2,000 except `boundary_1000`). Gated cells (12): `d1_ey1`, `d1_ate`, `d2_ey0`,
`d2_ate`, `c1_ey1`, `c1_ate`, `c2_ey1`, `c3_ey1`, `c3_ate` (family `heldout_coverage`);
`ho_sparse_treat_ate`, `ho_hurdle_ey1`, `lognormal06_ey1` (family `owner_coverage`, with paired
gains). 16 reported cells, 37 control rows (3 differences x 4, 2 means x 2, 7 continuous x 3; corrected per pr3-review m5), 2 witness rows, `falsifiers.csv` (mover, skew, means,
mover against identity, harm (width)). Primary: `boundary_v2` `ate[V=2]` under MOVER, n = 2,000,
R = 1,000.

**Smoke (non-held-out only, 4 cores, BLAS threads 1).**
- Property path, `generate_property_artifacts(n_jobs=4, budget=3, groups=SMOKE_GROUPS)`: 9 groups,
  27 fits, 66 rows, falsifier table written (held-out rows empty, nothing fired): 3.1 s wall.
- Serial per-replicate cost (fit plus rows, 10 replicates each): `ho_sparse_treat` 0.022 s,
  `ho_hurdle` 0.029, `lognormal06` 0.022, `student` 0.020, `lognormal` 0.020, `boundary_2000`
  0.019, `boundary_1000` 0.042, `rare` 0.085, `identity_msm` 0.040.
- Primary, `draw_and_fit(replicates=4, n=2000, n_jobs=4)` and `extra_artifacts`: 2.2 s; rows carry
  MOVER limits, the shipped identity interval and implied correlations of 0.007 to 0.021.
- Summary: about 0.7 s per 4,000-row cell (the width and SE-ratio bootstraps at B = 10,000); about
  70 summary rows, computed twice (falsifier hook and driver): about 2 minutes.
- **Not run: the driver smoke** (`regenerate.py --replicates 3 --output <scratch>`); the session's
  permission classifier refused the command. The primary path it exercises ran through
  `draw_and_fit` and `extra_artifacts` above, as in study 1's PR 1 smoke.

**CPU estimate.** Non-held-out groups: 4,000 x 0.30 s = 1,190 s. Held-out groups by analogy
(not timed, since timing them would fit them): D1 like `rare` but n = 3,000, about 0.13 s; D2 like
H1, about 0.03 s; C1 to C3 like `student`, about 0.03 s each: 4,000 x 0.25 s = 1,000 s. Primary
about 30 s, summaries about 3 minutes, checkpoint overhead perhaps 30%. **About 0.8 CPU-hours,
roughly 15 minutes wall on 4 cores**; the plan's 4 CPU-hours estimate was conservative and the
declared budget of 12 CPU-hours holds with wide margin.

**Commands** (from a clean checkout of the declaration commit, `HEAD` equal to its upstream):

```text
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
NUMEXPR_NUM_THREADS=1 python tests/canonical/asymmetric_wald/regenerate.py \
  --output <empty dir outside the repo> --jobs <cores>
```

Smoke, before the declared run, on non-held-out groups only (runner brief step 1):

```text
python tests/canonical/asymmetric_wald/regenerate.py --replicates 3 --output <scratch> --jobs <cores>
python -m tests.canonical.asymmetric_wald.smoke --output <scratch2> --jobs <cores>
```

**Open before declaring** (all closed by the remediation below).
1. ~~The design re-review and the implementation review~~: `pr3-review.md`, GO after fixes.
2. ~~The primary choice~~: the review accepts it (a diagnosis-law primary keeps the driver smoke
   held-out-safe).
3. ~~`publish_run` copies no property failure files~~: fixed (m1).
4. The driver smoke still has not run here (refused again, also the post-fit smoke); it is step 1
   of `runner-brief-asymmetric-wald.md`, and a failure there stops the run before any held-out fit.

## Review remediation (`pr3-review.md`) and the declaration

On local `fix3-pr3` (not pushed), after merging `origin/claude/project-thread-ehxpx0` at
`e8d097a` (merge `51ebb139`):

| commit | finding | change |
| --- | --- | --- |
| `921abb95` | m1 | `declared_run.OPTIONAL_FILES` = the comparator failure files plus `PROPERTY_FAILURE_FILES`; `publish_run` copies each one present and drops stale ones; `test_declared_run` covers both sets |
| `13c475d7` | m2, n1, n2, n3, n5 | witness that a `second_moment` estimate's acceleration is uncentred, with the mutation `centered=True` rejected; each T27 mutant names the witnesses that must reject it (sign and no-widening: both; two-sided shift: the positive-acceleration witness only); margin is `m` in the display; "changes sign under a negative rescaling"; `cornish_fisher_factor` exported from `cleverly.inference` |
| `4339be75` | m3, m4, m6 | `skew_t` vector rule equals `rule_columns` to 1e-12 on three fits each of `student` and `identity_msm` (acceleration nonzero on every row); falsifier tails at the worst case (below); covariate-law checks for every held-out sampler (`P(V)` at all strata, `W | V` frequencies for D1 and C2, mean and variance of `W` for C1, C3 (Uniform(-1, 1)) and D2 (N(0, 1)), 200,000 rows, seed 3, no estimate); regenerate.py names the width stream's entropy |
| `f184e9f8` | M1 | `tests/canonical/asymmetric_wald/smoke.py`: the reviewer's post-fit smoke, committed. Drives `regenerate._property_artifacts` on `SMOKE_GROUPS`, budget 400, with `ho_hurdle` replicate 1 made to raise so the failure records, stamp, accounting and corrected summary run; exits 1 unless all files, the three failure files and the injected record are present. Refuses held-out groups and an output inside the study directory |
| `65f052eb` | declaration | regenerate.py's declaration paragraph (12 gated, 16 reported, 37 controls, 2 witnesses, family 0.9720, red chance 0.097, held-out laws unfitted) |
| `3f6ae5b7` | runner step 1 | the first runner's post-fit smoke stopped: the injected bare `RuntimeError` is not recordable (`cleverly.validation._failures.recordable` records `DataError`, `LongitudinalError`, `LinAlgError`, `FloatingPointError`, `ZeroDivisionError`, `OverflowError`, and plain `ValueError`/`RuntimeError` only when raised inside numpy, scipy, sklearn or statsmodels), so the harness correctly stopped. The smoke now raises `DataError`, the class H2's `CellMeans` raises on an empty design cell (study 1's committed `property-failures.csv` records six such `DataError`s on `ho_hurdle`); a design test pins that both are recordable and a bare `RuntimeError` is not. The covariate-law test is typed for mypy |
| `cd4ac53c` | re-declaration | supersedes `65f052eb` before any look (only non-held-out smokes ran under it); no number, cell, clause, seed or threshold changed. Pushed as `origin/claude/fix3-pr3` |

**m4 decision: the falsifiers read lost fits at the worst case.** `tails_fail` now adds every
lost fit of the cell to each side's one-sided count and to the shown total, one side at a time,
the same worst case as the gated rows' failure accounting; the falsifiers' lower leg already
counted lost fits among the first 2,000 as misses. Reason: a falsifier exists to stop a class
that does not work, so its error that matters is staying quiet when it should fire. Complete case
would let a lost held-out fit (whose interval could have missed on either side) hide a tail
failure, which is the anticonservative direction for this instrument; the worst case can only
make a falsifier fire. Expected held-out failures are about 0 (D1's and D2's constant-cell
probabilities 1.1e-3 and 6.1e-5 are withheld, not lost), so the choice almost surely moves
nothing. Witness: `test_a_falsifier_counts_each_lost_fit_as_a_tail_miss` (192 below among 3,998
shown passes complete case; with the two lost fits, 194 of 4,000, the skew falsifier fires; the
same misses with nothing lost do not fire it). Stated in regenerate.py's red-cell reading.

**n4 (deferred).** `implied_correlation` still clips silently; the identity is exact for every fit
this study makes (review: `max|IC_ate - (IC_1 - IC_0)| = 0`), so recording the unclipped value is
left to the plan 9.8 audit.

**Checks** (4 workers, BLAS threads 1): `test_asymmetric_intervals.py` 36 passed,
`test_asymmetric_wald_design.py` 96 passed; the targeted suite (those two, provenance,
documentation API, serialization, inference, small-sample scale and design, declared run,
property failures, registry, line endings, small-sample reference, structural model check, status
registry) 2,512 passed; doctests of `delta.py` and `influence.py` 14 passed; `ruff check .` and
`ruff format --check .` clean; `mypy src` clean (226 files) and the touched test modules clean.
No estimator was fitted on D1, D2, C1, C2 or C3.

**Runner.** `rows/Fix-3/runner-brief-asymmetric-wald.md`: step 1 the driver smoke and the
post-fit smoke, both run with `python -u -m` (a script path cannot import `tests`), step 2 the
declared run at `cd4ac53c` on `claude/fix3-pr3`.

## 2026-11-14: registration, default flips and the screen (PR 3 steps 2 to 4)

Branch `claude/fix3-pr3`, merged with `origin/main` at `210fb8a6` (contains the step_bound fix
`cd81d206`) and again at the v0.2.5 release `1b3148dd` (merge `04d0fe8f`). Commits after the PR 2 merge `86df2e5b`:

| commit | change |
| --- | --- |
| `24d8537c` | MOVER and the skew-widened t as the default intervals: `components`/`with_components`, `interval_scale` `"mover"`/`"skew_t"`, inverted `wald_test`, `reference_quantiles` in `delta.py`, components in point TMLE, LTMLE contrasts, MSM and effect curves, the replay copies the fitted support onto components, the 8.6 df column |
| `d91a8c51` | registration of `asymmetric-wald` (registry, descriptions, document, evidence page, grid row, toctree, support exemption, design test); F3-difference-near-bound and F3-skewed-continuous close, their small-sample-wald cells move to F3-normal-reference; roadmap and F41 |
| `26d6a178` | inference.md, references (Agresti and Caffo, Tang, DiCiccio and Efron, Kauermann and Carroll), workflow.md, results-assessment.md, validation-methods.md |
| `175d99b2` | 19 tutorials re-executed, prose and callbacks; `1.3` an unprinted decimal of separable-effects |
| `94f24f76` | the nine clause bindings; new composed kind `affine+affine+se/<f>` for the owner cells' light-side tail clause |
| `1533d6fe`, `6a579c77` | test typing; survey-nonresponse E-value callback (slow tier) |
| `cde7e00a`, `ae768775`, `2097de83` | `asymmetric_audit.py` and its tests (pushed as WIP before the screen finished), main's three new studies in the interval-audit screen, the asymmetric screen CSV |

**Deviations from the plan.**
- p-value: the plan words it "the smallest alpha" at which the null leaves the interval; the code
  takes the largest alpha whose interval still holds the null (the same number for a monotone
  family). MOVER is non-monotone in the level at r about 0.87 or more; inference.md states it.
- `survival/result.py` risk differences get no components and keep the identity interval.
- scope-and-refusals and evidence.md have no interval-type column, so they did not change.

**Binding the owner tail clause, above.** No kind of the grammar binds it: a uniform shift
toward the light side (I added negative shifts in a probe only), alone or with a wider SE, fails
a coverage leg first. `affine+affine+se/0.95` binds it on `lognormal06_ey1` (affine scale 0.873,
shift -0.597 spread, applied twice, then a 5% narrower SE). Added to `_composed()` with a
comment; the CI test of the witness passes.

**Screen result** (`tests/canonical/asymmetric-audit-screen.csv`, 149 studies). MOVER: 717 paired
groups, 577 move coverage by at most 0.0195, 65 out of scope, **no verdict flips, no moved
study**. 381 unpaired differences in 55 studies. Widening: 24 neutral, 123 `refits` (smallest
moving factor 10 at 1.02, 7 at 1.05, 21 at 1.10, 85 at 1.25), 2 current. Nothing is regenerated.
The `refits` rows need plan 9.8's `R_a` refits (20 per estimand: smallest df and 99% quantile of
`|a| K`, then `B`). No refit driver exists: each study needs its draw-and-fit called for 20
replicates with the curves kept. That is design work, not a runner brief, so no runner brief was
written. Most flagged groups at 1.02 to 1.05 are binary-outcome rows (stratified binary means,
C-TMLE selector nulls, survival risks), which the skew-widened t never touches; the continuous
ones include mtp-pricing's revenue regimen means.

**Fix-6 interaction.** `stratified-drtmle-foldwise` (main, #643) ran at `9ace1a3c`, before PR 2,
so its committed rows read the identity interval of a bounded mean; under the logit interval its
accepted red row `stratified_both_correct/ey[1][V=2]` covers 0.9193 (99% lower end 0.9075, floor
0.90). I first declared the flip in `SCREEN_REASONS` (`ae768775`); main's release (`adc37bc7`)
then audited the study with an `interval-audit.parquet`, so the merge `04d0fe8f` takes main's
`audited` row and drops my reason.

**Shared tests (`e179a9e6`, `8ccef270`).** The full unit run after the merge found 40 failures,
all tests that pinned a PR 2 identity or normal interval. They now read the shipped interval
(golden continuous copy re-read as the skew-widened t of its golden estimate and SE; OAT replay
against MOVER on committed rows; zipper refits one replicate). Two code changes came with them:
`wald_test(null=nan)` returned p = 0 on an asymmetric estimate and now returns nan, and
`to_frame()`/`to_dict()` carry `effective_df` so the summary's df column reads back from the
frame. The summary width test now allows a table past 78 characters only when its unbreakable
cells pass it: the in-sample SNMM fixture (all experimental, long coefficient names, df column)
needs 82 at least. The asymmetric-wald page now quotes all its declared margins (19 were missing;
`test_every_declared_threshold_is_published_in_the_study_s_own_table`).

**Band evidence (`b04e7d83`).** `simultaneous.standardized_deviation` read `wald_test` on a MOVER
or skew-t estimate, which refuses on a withheld outcome-adaptive C-TMLE arm; it now reads the
plug-in body, as every other scale reads `plugin_std_error`. The `ParameterEstimate` example
reads `'skew_t'`. Unit tier at `e179a9e6`: 38053 passed, 4 failed (these 3, fixed, and the
venv's stale 0.2.4 metadata). test_method_evidence: 9312 passed, 1 failed (fixed in `8ccef270`).
