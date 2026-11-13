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
| seed | `stream_seed(STUDY, "width_ratio", cell)` under study 2's own `StudyRecord` (seed `2026111301`) | a named stream, disjoint from the property draws, reproducible from the record |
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
gains). 16 reported cells, 40 control rows, 2 witness rows, `falsifiers.csv` (mover, skew, means,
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

Smoke, before the declaration commit, on non-held-out groups only:

```text
python -c "from tests.studies import asymmetric_wald as s, asymmetric_wald_properties as p; \
p.generate_property_artifacts(n_jobs=4, budget=3, groups=s.SMOKE_GROUPS)"
python tests/canonical/asymmetric_wald/regenerate.py --replicates 3 --output <scratch>
```

**Open before declaring.**
1. The design re-review of the five laws (plan 7 item 7) and a review of this implementation.
2. The primary choice (above) is ours; the plan names none.
3. `declared_run.publish_run` still copies no property failure files (study 1's open item); H2's
   expected failed fits (about 6 at R = 4,000) make them likely here too.
4. The driver smoke needs to run once in an environment that permits it.
