# X143 part 1 plan: exact fixes for X175-F2 and X176-F2

Rev 5, 2026-12-07

Comparison plan under the [scaling review procedure](../../external-review/scaling-assessment-2026-11-14/review-procedure.md)
for the two audit fix-table entries X143 owns first. Both fixes are equivalent implementations:
they solve the same optimization problems as the current code, so the analysis does not change.
The other chokepoints in [scope.md](scope.md) (plugin `nu2` stack, balance, refuter copies, balance
plot) are later parts with their own plans; the audit found C2 not reproduced at 100k x 100
([X175 evidence](audit-evidence-X175.md)) and the refuter copies within thresholds
([X172 evidence](audit-evidence-X172.md)).

Baseline: cleverly-tmle `main` @ `4e57880a` (the commit both findings pin). One cleverly-tmle PR,
branch `claude/project-thread-1qxgmk`.

## 1. X175-F2: benchmark-covariate calibration

### Diagnosis

`simulated_confounding(..., benchmark_covariates=names)` builds the calibration table in
`_calibrate` (`src/cleverly/sensitivity/simulated_confounding.py:1716`). For each covariate and
each binary target (the treatment, and the outcome when binary) `_calibration_row` (`:1675`)
calls `_binary_calibration` (`:1558`), which:

1. runs `_classes_separate` (`:1507`), the Konis (2007) LP with a dense `n(K-1) x K(p+1)`
   constraint matrix built by `np.zeros((n_k, K, p+1))` blocks and `vstack`, handed to HiGHS
   (dense `A_ub` of 100,000 x 712 at R0; HiGHS's own copies take about 110 KB per row);
2. fits an unpenalized `LogisticRegression` and predicts the baseline classes;
3. copies the design, zeroes the block and predicts again.

Steps 1 and 2 and the baseline prediction do not depend on the covariate, yet run once per
covariate. `_calibration_row` also copies `data.covariates[recorded]` and `design[recorded]` on
every call, though the binary branch never reads the former. The longitudinal
(`_simulated_confounding_longitudinal.py:618`) and continuous-treatment
(`_simulated_confounding_continuous.py:959`) calibrations call `_binary_calibration` in the same
per-covariate loop; the survival replay (`_simulated_confounding_survival.py:662`) runs
`_classes_separate` on the pooled person-node design.

Measured (X175, 4 cores, 15 GB; records `rows/X175/probes/results/scale-R0-calibration-k1.json`
and the finding `external-review/library-audit-2026-12-06/findings/X175-F2.md`, both from plans
branch `claude/project-thread-06gqei`, until X175's PR merges them): the R0 cell
`X175-R0-calibration-k1` (100k x 100, 355 encoded columns, binary outcome, one covariate) was
stopped at the 13 GB budget after 449 s, peak RSS 14.1 GB. LP alone: +0.31 / +0.94 / +2.17 GB at
n = 5k / 10k / 20k. No registered study calls `benchmark_covariates` (checked in
`tests/studies/`), so this fix moves no study.

### Change

**(a) Row-generation separation LP.** Same LP, same optimum, solved by constraint generation:

- The objective vector `c = sum of margin rows` is formed in closed form without the matrix:
  block `j` of `c` is `K S_j - T`, with `S_j` the sum of class `j`'s rows (with intercept) and
  `T` their total. Derivation: each row `i` of class `y_i` contributes `+x_i` to block `y_i` once
  per other class (`K-1` times) and `-x_i` to every other block once.
- Start from a deterministic subset of margin pairs `(i, k)`, `k != y_i`: `batch =
  max(1000, 2K(p+1))` pairs evenly spaced over the pair list, stored as a sparse CSR matrix with
  `2(p+1)` nonzeros per row. Solve the restricted LP (same `highs` method, same box `|b| <= 1`).
- Exact early exit: a restricted optimum at or below the threshold proves the verdict `False`
  (the restricted optimum bounds the whole one from above), so most overlapping laws end after
  one round.
- Evaluate every pair's margin at the solution blockwise (`O(n K (p+1))` work, `O(n K)` memory).
  If no pair outside the active set has margin below `-tol`, the restricted optimum is feasible
  for the full LP and, being optimal for a relaxation, is optimal for it: return the same test as
  now, `-fun > _SEPARATION_TOLERANCE * n(K-1)` (the threshold still counts every pair). Otherwise
  add the most violated pairs (at most one batch per round) and repeat. The loop is finite (the
  active set grows strictly each round).
- `tol = 1e-7` absolute on a margin, HiGHS's (and scipy's) default primal feasibility
  tolerance: the accepted point is as feasible as the solver's own answer on the dense
  programme. A crossing narrower than that band is quasi-separation to both solvers; the band
  (the dense solve itself flips between widths 3e-8 and 1e-7) is not part of the contract.

Why this is the right fix rather than a screen: it returns the dense LP's optimum, so the
`nan` + `SEPARATION_METHOD` decision is unchanged. Memory is the active set plus `O(nK)` margin
vectors. Carathéodory bounds only the final basis (`K(p+1)` pairs), not the pairs generated: in
the worst case the set grows to every pair over `n(K-1)/batch` rounds, with the dense programme's
nonzeros (stored sparse, half the dense matrix's entries at K = 2). Observed (plan review 1, 25
laws): 1 to 6 rounds and at most 1,821 pairs; a near-separated law (one flipped label) at
p = 150, n = 6,000 took 5 rounds and 1,847 pairs. Prototype (p = 100, overlap law): n = 20,000 one round, 1,000 active pairs, 0.2 s and
+0.0 GB, against 3.5 s and +0.5 GB for the dense LP; separable, quasi-separated, rare-class and
three-class laws gave the same verdict in 1 to 4 rounds. A two-class reduction to `n x (p+1)` was
considered and rejected: it halves the matrix but keeps it linear in `n` at HiGHS's per-row cost.

**(b) Covariate-independent work hoisted.** Split `_binary_calibration` into a per-target model
(separation verdict, unpenalized fit, convergence flag, method text, baseline classes) built once
per target, and a per-block strength. Each caller (point, longitudinal, continuous treatment)
builds the model once per target and reuses it for every covariate; `_binary_calibration` stays
as the one-covariate composition for its tests. The survival replay's outcome rows
(`calibration_strength`) take the event model's separation verdict from a new
`event_model_separates`, computed once for every covariate. `_calibration_row` takes the
recorded-row design and target once per target, and indexes `data.covariates` only on the
Gaussian branches. The removed-block prediction runs in row chunks of 65,536 (chunk copy, zero
the block, `model.predict`) instead of a full design copy, so peak memory does not grow by a
design per covariate at 1M rows.

Exactness contract: separation verdicts, fits, method texts and `nan` rows are identical to the
baseline. Strengths are identical except where a row's decision margin lies within 1e-12 of a
class tie: chunked prediction changes BLAS blocking, which moves a decision function by up to
about 1e-15 (plan review 1 measured 8.9e-16), so such a row may predict the other class and move
a strength by `1/n`. sklearn's `ConvergenceWarning` from the calibration fit now appears once per
target rather than once per covariate.

### Equivalence witnesses (fast suite)

- Verdict and objective: a test-only copy of the baseline dense `_classes_separate` (the
  reference) against the new one on fixed laws of 3,000 rows (more pairs than the first restricted
  programme holds, so rounds run): overlap, separable, quasi-separated (ties on the boundary),
  rare class (5 events), rare and separable, a constant column, three classes overlapping,
  separable, and with one class alone. Same boolean on all; on the separable ones the final
  restricted optimum equals the dense optimum within 1e-9 relative. The caller's zero-weight mask
  and the survival pooled design are covered by the calibration witnesses below.
- Deliberate mutation: accepting a restricted solution unchecked can only call a non-separable
  law separated (a relaxation never under-reports). The control is a non-separable law (a
  separable law with three labels flipped on rows outside the first subset): the first
  restricted optimum must exceed the threshold, the real check must return `False` after more
  than one round, and with the feasibility tolerance set to infinity (the mutant) it must return
  `True`.
- Tolerance band: two rows outside the first subset, equal except for the sign of x0 and labelled
  against it, overlap by `gap`; at `gap = 1e-5` both programmes return `False`, at `1e-10` both
  return `True`.
- Calibration table against a frozen test-only copy of the baseline `_binary_calibration` (dense
  test, full-copy prediction) in `tests/unit/_simulated_confounding_support.py`: the copy asserts
  that no fixture row lies within 1e-12 of a class tie, then strengths and method texts must be
  equal (`==`). Fixtures: three-arm treatment with a missing treatment and a missing outcome
  (multinomial rows on recorded rows), weighted binary treatment and outcome with a categorical
  block and three covariates, and an unconverged fit (`max_iter=1` in both versions) giving
  `NONCONVERGENCE_METHOD` on every row. In the weighted fixture the prediction chunk is set to
  37 rows, so chunk edges fall inside it. Separation `nan` rows are covered by the existing
  separation tests and the verdict witness above. A single-class target raises `ValueError` in
  both versions (the dense copy's `vstack` of nothing; the new code says so explicitly).
- Longitudinal, survival-panel and continuous-time replays: a one-off comparison
  (`rows/X143/evidence/part1/calibration_compare.py`) wrote the calibration tables of the test
  fixtures, two covariates each, at the baseline and the candidate; the files are byte-identical
  (`calibration-baseline.json`, `calibration-candidate.json`). In the fast suite these replays
  carry the call-count guards below, which compare one covariate with two.
- Work guards (deterministic, no wall clock): patch `linprog` to record each restricted
  programme; at n = 20,000, p = 50 overlap the largest holds under 10% of the pairs; on the
  near-separated law (one flipped label) at most 10 rounds, with at most 15% of the pairs at
  n = 20,000, p = 50 and 40% at n = 6,000, p = 150. Call counts: on the point fit three
  covariates run two separation tests (treatment, outcome); on the longitudinal fit two
  covariates run the same tests as one; on the survival panel two covariates run the same tests
  as one, the pooled event-model test among them; on the continuous-time fit two covariates run
  one treatment test.

## 2. X176-F2: continuous `marginal_bounds` default quantile learner

### Diagnosis

`_default_quantile_candidates` (`src/cleverly/sensitivity/marginal.py:633`) includes
`QuantileRegressor(quantile=tau, alpha=0.0, solver="highs")`, fitted (`:794-806`) on each fold
half, side, arm and non-unit Gamma: 40 fits on about n/5 rows each for a default ATE call at two
Gammas. scikit-learn solves the primal LP: `m` equality rows, `2(p+1) + 2m` columns. Measured
(X176): 20,000 x 355 takes 1,133 s and 2.1 GB per fit; row exponent 1.9; extrapolated default call
at 100k x 100 about 12.6 h on one thread.

### Change

A library-internal estimator `_LinearQuantile(quantile)` in `sensitivity/marginal.py` (fit with
`sample_weight`, predict, scikit-learn clone-compatible) solves the dual of the same LP (standard LP
duality, derived here and checked numerically by the witnesses; no source is cited):

    maximize  y'd   subject to  Z'd = 0,   -(1 - tau) w_i <= d_i <= tau w_i,

with `Z = [1, X]` over rows of positive weight. The dual has `p+1` equality rows and `m` bounded
columns, so the simplex basis is `(p+1) x (p+1)` instead of `m x m`. It is solved by HiGHS's
interior point with crossover (`method="highs-ipm"`), which ends at an optimal basis; the
coefficients are the equality constraints' dual values (`-eqlin.marginals`), i.e. the primal
vertex solution. The default candidate name stays "linear quantile".

Guards, each falling back to the baseline primal solve (`QuantileRegressor(alpha=0,
solver="highs")`, with scikit-learn's own warnings), which restores the baseline cost on such
designs:

- Conditioning floor before the dual solve: the column-normalized design `[1, X]` must have a
  singular-value ratio of at least 1e-6 (read from the eigenvalues of its `(p+1)` Gram matrix).
  Plan review 1 found that a column equal to another plus 1e-9 noise (ratio 1e-9) makes the dual
  return a suboptimal point with status 0 from every HiGHS method (predictions 0.02 to 0.16 off,
  check loss higher): the equality rows are met only to the solver's tolerance, which moves the
  dual values. The dual agrees with the primal at noise 1e-7 (ratio 1e-7), so the floor keeps a
  factor 10 margin above the last agreeing case and 100 above the first failing one. An exactly
  collinear design (ratio about 1e-16) also takes the primal route.
- Weights are rescaled to a largest weight of one before the solve (the minimizer does not
  depend on their scale), so the solver's absolute tolerances read the bounds on `d` at their
  own size. Plan review 3 found that uniform weights of 1e-7 let the dual break its bounds by 30
  to 63% of their width; unit weights, and so SH1, are unchanged.
- Certificate after the dual solve, three checks against the largest weight: (i) the projection
  of `d` on the column space of the column-normalized design has no entry above 1e-8 (a
  feasible point satisfies `Z'd = 0` and has none; plan review 2 measured at most 5e-10 on good
  solves and 1.8e-2 to 4.1e-2 on the suboptimal ones of a nearly collinear design, which it
  rejects on its own when the floor is bypassed); (ii) `d` lies within its bounds to 1e-8;
  (iii) the check loss at the read coefficients exceeds the dual objective `y'd` by at most
  1e-9 of the larger of the loss and the outcome's weighted absolute spread, plus 1e-12 of
  `sum w|y|` for rounding at the outcome's location (accepted solves: at most 1.1e-11 relative;
  the spread term keeps a constant outcome or one exactly linear in the design, whose loss is
  zero, on the dual route). Once (i) and (ii) hold, `y'd` is a lower bound on the optimal loss
  up to their tolerances by weak duality, so (iii) certifies the coefficients to the
  certificate's tolerances. A non-success status, missing dual values or a failed check takes the primal
  route. The projection is computed through the Gram matrix, which the floor has checked first.

Equivalence is to the exact optimum of the programme, to the certificate's tolerance. Where the
baseline's primal solve is itself inexact (an outcome scaled by 1e-4, or tiny weights), the
candidate is the more exact one; the witnesses run at unit outcome scale, and SH1 has unit
outcome scale and unit weights.

Prototype (Gaussian design, t3 errors, tau = 2/3): coefficients equal scikit-learn's to
1.6e-14 (2,000 x 100) and 2.1e-14 (8,000 x 100); time 0.28 s vs 1.76 s, 1.26 s vs 23.5 s;
20,000 x 355: 22.3 s against 1,133 s measured by X176; 40,000 x 355: 47.8 s (linear in m).
Dual simplex on the same dual was 63.8 s at 20,000 x 355, so IPM with crossover is the default.

Where the primal optimum is not unique (tied or discrete outcomes), both solvers return an optimal
vertex but possibly different ones; any optimal vertex is the linear quantile regression, and the
pinball objective is equal. The study law (SH1, Gaussian outcome, 20 independent normal
covariates) has a unique optimum almost surely and a well-conditioned design.

Why not an approximate solver (first-order, smoothed, or plain interior point without crossover):
those return a different point than the exact fit the study validated. Why not a new dependency:
scipy's HiGHS already ships the IPM and crossover. Portnoy-Koenker preprocessing would add a
further constant factor at much larger `m/p`; it is noted as a follow-up only if the 1M x 500
confirmation needs it.

### Equivalence witnesses (fast suite)

- Coefficients against `QuantileRegressor(alpha=0, solver="highs")` on continuous laws (tau in
  {0.2, 0.5, 2/3, 0.8}, with and without sample weights, zero-weight rows): the dual route ran,
  coefficients and predictions within 1e-8 absolute.
- A constant column with an exactly collinear pair: the primal route ran, predictions within
  1e-7. Near-collinear pairs at noise 1e-9 and 1e-8 and an exact copy: the primal route ran,
  predictions within 1e-8; the same law without the pair takes the dual route (nonzero witness).
- Mutation control: with the certificate forced to fail, the primal route runs and equals
  scikit-learn's coefficients.
- Zero-loss outcomes (constant, and exactly linear in the design) keep the dual route and fit
  exactly.
- Certificate parts: the solver's own answer passes; the same `d` times 1.5 (still `Z'd = 0`,
  bounds broken) fails; coefficients moved by 1e-3 fail. Uniform weights of 1e-7 give the
  unit-weight fit to 1e-10.
- Certificate on its own: with the floor bypassed, the noise-1e-9 pair takes the primal route at
  tau 0.2, 0.6 and 2/3, and the design without the pair keeps the dual route.
- Tied law (outcome on 5 values): the dual route ran, pinball objective within 1e-9 relative.
- Work guard: patch `linprog` and assert the LP the default candidate passes has `p+1` equality
  rows and no `m x m` block.
- End to end: `marginal_bounds` on the existing continuous fixtures gives bounds and standard
  errors within 1e-8 of the baseline values, recorded from the baseline run of the same test
  (the test computes both through a `quantile_learner=` factory for scikit-learn's estimator).

### Affected study

`marginal-bound-limit-coverage` (study SH) ran "the default quantile and tail learners" on SH1
(Gaussian outcome) and SH2 (binary, closed form, untouched) in two draw streams: the primary
stream (2,000 replicates) and the property stream (6,800 per scenario,
`marginal_bound_coverage_properties.py`), which carries the gated calibration verdicts.

Equivalence check before the PR (`rows/X143/evidence/part1/sh_replay.py`, one process per draw
range, at the candidate commit): for the first 100 SH1 draws of each stream, fit the declared
TMLE once and compute the declared bounds twice, with the baseline candidate set (scikit-learn's
primal fit) and with the candidate's. Record every bound end and standard error at both Gammas
and every candidate's held-out pinball risk per side. Pass, for "study moved: none":

- every estimate and every standard error agrees within 1e-8 absolute;
- the selected quantile candidate is the same on every side;
- the smallest relative risk gap `|risk(linear) - risk(boosted)| / risk` over all draws and sides
  is at least 1e6 times the largest observed drift of a risk between the two runs. The argument
  is probabilistic: a flip in an unreplayed draw needs a gap a million times narrower than any
  of the 200 replayed draws' smallest, so the expected number of flips over the 8,600 unreplayed
  SH1 draws is about 4e-5 (plan review 2), read from the replayed gaps' distribution.

Otherwise SH is regenerated (its own design review and runner first).

## 3. Measurements (acceptance, X145 harness)

Same machine class as the audit (4 cloud cores, BLAS and OpenMP on one thread), baseline
`4e57880a` against the candidate head, fresh subprocesses, no other load (a record flagged
`LOADED` is rerun). Cells under 30 minutes run three paired repetitions, alternating baseline and
candidate; censored baseline cells keep the audit's bound and are not rerun. Report medians and
the range of the paired ratios. Budgets as the audit's plan section 4.

| cell | baseline | acceptance |
| --- | --- | --- |
| `X175-R0-calibration-k1` (100k x 100, one covariate, zero grid) | stopped at 13 GB, 449 s | completes; peak RSS at most `X175-R0-simulated`'s peak (the same call without calibration, 1.32 GB) + 0.5 GB; wall at most 60 s |
| same, k = 5 | not run (censored by k = 1) | peak within 0.2 GB of k = 1; wall at most 1.5x k = 1 |
| `X175-R0-simulated` (no calibration) | 57 s, 1.32 GB | paired ratio of wall and peak within 0.9 to 1.1 |
| calibration small-data control, 10k x 100, k = 3 | measured | candidate wall not above baseline + 0.5 s |
| X176 `marginal_g2`, continuous L0, p = 100, n = 10k | 231 s | candidate wall at most 0.5x baseline; peak not above baseline |
| same, n = 30k | measured by the audit | reading |
| same, n = 100k | censored (extrapolated 12.6 h) | completes under 1 h single-thread; peak at most 3 GB |
| quantile small-p control: one `_LinearQuantile` fit vs `QuantileRegressor`, 8,000 x 20 (the SH shape) | measured | candidate wall not above baseline |

The pilot reading (candidate only, before this revision): `X175-R0-calibration-k1` 7.1 s cold,
6.9 s warm, peak 1.38 GB; `marginal_g2` 68 s at 10k and 197 s at 30k, of which a 10k profile puts
30.6 of 35.4 s in the boosted quantile and mean candidates (`HistGradientBoostingRegressor`, 80
fits) and under 2 s in the linear quantile fits. The remaining cost is the default boosted
learners' own, linear in n; it is learner time, not library overhead, and the capability row's
cost label for it is X176's minors PR.

Results go to `rows/X143/evidence/part1/` with the harness records. Then the 1M x 500
confirmation of C1 and C3 (scope step 1) for the candidate only, under the harness's memory
guard, as a reading.

## 4. Tests and docs

- Fast suite: the witnesses above in `tests/unit/test_simulated_confounding_point_laws.py`,
  `test_simulated_confounding_missing_laws.py`, `test_simulated_confounding_longitudinal.py`,
  `test_simulated_confounding_survival.py`, `test_simulated_confounding_continuous.py` and
  `test_marginal_sensitivity.py`; targeted runs only here, the full suite in CI.
- Slow notebook checks for the notebooks that call `benchmark_covariates` or
  `marginal_bounds`: `pytest tests/unit/test_documentation_runtime.py -m slow -k <stem>` for
  `point-treatment-tmle`, `plots`, `twins-causal-inference`, `collaborative-tmle` and
  `discharge-to-readmission`.
- Docs: `docs/user-guide/sensitivity.md` keeps its examples; no cost statement is needed for the
  calibration once the cell passes. The capability row's `cost` for continuous marginal bounds and
  its docs cost note are X176's minors PR (X176-F2's disposition); this PR tells X176 the measured
  cost so its label is set from evidence.
- PR body: "study moved: none" (with the SH replay comparison) or the regeneration PR.

## 5. Risks and fallbacks

- A law where row generation needs many rounds (near-separation in high p): each round costs one
  `O(nK(p+1))` margin pass and a small LP; a round cap is not added, since stopping early would
  change the verdict. The work guard and a near-separated witness bound it in tests.
- HiGHS IPM numerical trouble on an ill-conditioned design: the conditioning floor and the
  certificate send it to the baseline primal solve (witnessed above).
- If any equivalence witness fails beyond tolerance, the fix is wrong, not the tolerance; the
  tolerances above are fixed now and not moved after runs.
