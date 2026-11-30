# R1 implementation review 1: stages C1-C3

Range: `git diff 7aa065fc...96464d2d` on `claude/project-thread-c70nc9` (C1 a6afd14c + bf98c980,
C2 cf2319a7, C3 96464d2d). Plan rev 6. Read-only review. Runs were made in a scratch worktree at
96464d2d (`PYTHONPATH=src`, import checked to resolve to the worktree).

**Verdict: needs another review** (after the blocker and both majors are fixed).

Counts: 1 blocker, 2 major, 6 minor, 3 nit.

## Verified, no finding

- Plan conformance of the C1 catalog: ordered first-match table with default deny R-G0, every
  1.3 record, statuses `riesz_fixed_dictionary_plugin` / `riesz_score_unsolved`, support options
  and `riesz_policy_form` follow 1.3, 3.3 and 6.4. The shipped modules touched beyond `riesz/`
  (`_nuisance.fit_nuisances` dose path, `PolicySet.evaluate(mechanism=False)`, `_support`,
  `study`, `methods`, vocabulary) are what C2/C3 need, and each new option defaults to the
  shipped path (architecture invariant "Option defaults keep the shipped code path").
- Analytic covariate route vs `method="tmle"`: `RieszTMLE` reuses `TMLE`'s regression phase,
  `_submodel`, `_estimates_for`; T-PAR-P/PW/MTP assert `np.array_equal` of epsilon, targeted
  arrays, curve, SE, CI, p-value, status and support row on fits with `|eps| > 1e-4`.
- Guard (2.6): finiteness and support per column on `R_j`, clipped rootless limits per disjoint
  column, constant `Z` skips the rootless check. Signs of `s_c(+inf)` / `s_c(-inf)` match the plan.
  Routing pins the plan's tuples. `_stage_fits` rebuilds the submodel with the bounds and
  reference the solve used (`intermediate_value=None` is safe: R-X2 refuses intermediates).
- Direct ATE trace: dictionary fitted per outer training fold, scales on `A_j` without centering,
  `r = l(n) c1 Phi^-1(1 - c2/2p)/sqrt(n)` with the inner size inside inner folds, cluster-whole
  inner folds, warm-started path from the largest `c1`, row `i` reads its own fold's `rho` and
  scales, `alpha_star` at the arm state, the curve and SE read from the targeted direct
  submodel through the shipped `_estimates_for`.
- Direct MTP trace: `ratio[:, k] = alpha_k(observed)`, `ratio_at[:, s, k] = alpha_k(d_s)` in the
  shipped `(n, S, S)` order; `policy_form` and its reasons match 6.4 (a lone identity piece reads
  the breakpoint reason, literal to 6.4).
- Check (c), repeated cell column: alpha is unique; the lstsq finish handles the singular block;
  `rho` non-uniqueness reaches only the `active` count (nit 2). No finding.
- Check (d), armless `UnfittedPropensity.truncate`: only the new dose path builds an `(n, 0)`
  instance, `bound` on an empty array is empty, the positivity warning is skipped for direct fits,
  and a non-empty instance still raises. No finding.
- T-D10 / X129: `DIRECT_SUPPORT_CONDITION` opens with the label text, names fitted learners only
  in the informational sentence, certifies no learner.
- Mutation run 1: `_finish` with its sign and KKT checks removed fails
  `test_the_solution_meets_the_printed_penalty_in_the_halved_form` (caught).
- `test_sweep_coverage`, `test_riesz_refusals`, `test_riesz_support`, `test_riesz_targeting` and
  the two plot-matrix universe tests: 220 passed. The `UNSWEPT` exemption names a reason and
  owner R1, which is TRACKER row 103.
- Compatibility: no migration code, aliases or old-format tests. Python 3.11-3.13: no
  version-specific API. Float pins: solver checks use `atol=1e-8` against a polished reference;
  no bare float equality on library-dependent values.

## Findings

### B1 (blocker) The minimum-distance problem can have no minimizer, and the solver then hangs or returns a non-optimum silently

`src/cleverly/riesz/min_distance.py:259-263, 271-279, 310-315, 78`; `diagnostics.py:361`.

When a direction has zero second moment on the training moment rows but a nonzero moment `M`,
the objective `1/2 rho'G rho - M'rho + r|rho|_1` is unbounded below, and no minimizer exists.
The default dictionary reaches this whenever a joint categorical level has no rows in the member's
cell in an outer or inner training fold, for example a binary covariate level with no treated rows
in that fold. The levels are read from all training rows, and the intervention state reads every
row. Two failure modes:

- A zero column (`G_kk = 0`, `|M_k| > r_k`): coordinate descent skips it, `_finish` excludes it from
  the KKT check, and `Solve(converged=True)` is returned. Function-level check:
  `G = [[1, 0], [0, 0]], M = [1, 0.5], r = 0.1` returns `rho = [0.9, 0]` with gradient
  `[-0.1, -0.5]`, `converged=True`. This answers row check (b): the finish (and plain coordinate
  descent) accepts a non-optimum exactly here. In all other cases an accepted finish satisfies the
  full KKT condition and is the minimizer.
- Columns that are equal on the cell rows but differ at the intervention state (column 0 against
  the level-0 tensor constant when level 1 has no cell rows). Then `rho_0 - rho_dup` diverges
  linearly: `G = [[1, 1], [1, 1]], M = [1, 0.7]` gives `rho = [200.8, -200]` after 2,000 sweeps and
  `converged=False`. With `MAX_SWEEPS = 100_000` and an lstsq call each sweep, an end-to-end fit
  (n = 800, `W1` binary with `P(A=1 | W1=1) = 0`, `W2` uniform, `CounterfactualMean(1)`, 5 folds,
  p = 9) was still inside `_finish` after more than 20 CPU-minutes (faulthandler stack:
  `fit_point -> fit_direct -> _path -> coordinate_descent -> _finish -> lstsq`). `method="tmle"`
  fits the same data in seconds with a `PositivityWarning`.

In both cases `DirectFit.converged` is only stored in the diagnostics. Nothing warns or withholds
the interval, so `alpha_star` on the uncovered rows (zero, or about 1e4) reaches the plug-in
update with an interval shown.

Smallest fix: before solving each member's fold (outer and inner), raise `CleverlyError`, naming
the member, the stage and the level, when a dictionary direction has zero weighted second moment
on the training cell rows and nonzero `M`. Check the zero columns and also `M` minus its projection
on the range of `G` (one lstsq). Give it the overlap wording of the guard. Also route a
minimum-distance solve that reaches `MAX_SWEEPS` to a warning and a withheld interval, as
`route_failure` does for the fluctuation. Add a test for each failure mode: a fixture with an
empty level in one training fold, plus the two-column `G` cases above. Correct the module
docstring claim "an accepted finish is the minimizer" (`min_distance.py:30-31`) to state the
condition.

Pattern search: `min_distance.py:161` (`column_scales` maps a zero column's scale to 1, so its
`M_k` stays unscaled); `min_distance.py:515` (`_low_start`'s `np.linalg.solve` on the `b^low`
Gram raises a bare `LinAlgError` under `tuning="appendix"` when a level has no cell rows);
`dictionary.py:439-443` (levels read from every training row rather than per cell). No other
solver in `riesz/`.

### M1 (major) The direct path's counterfactual block for another member has no witness

`src/cleverly/riesz/direct.py:78-95` (`cell_at`), `engine.py:342-350` (direct arm block),
`engine.py:299-309` (direct MTP `ratio_at`).

For an arm member `k`, `alpha_k` at another arm's intervention state must be 0. That block
vanishes in the analytic route and in every exact law at the truth. Mutation run 2 made
`PointHistory.cell_at` return 1 for every arm state, so arm 0's plug-in moves with arm 1's
coefficient. The whole of `tests/unit/test_riesz_direct.py` (64 tests) passed. The same mutation
moves the direct ATE of `_arm_law(600, 0)` from 0.13607 to 0.14138 (arm-0 plug-in moves by up to
0.027). Plan 4.1's T-CF ("intervention state at the wrong arm") and T-DMAP (saturated population
solve returns `alpha_0`, observed-state `m` differs) are the planned witnesses. No 8.1 row assigns
them (C2 to C4 list neither), so the C3 gate passes without them.

Smallest fix: add to `test_riesz_direct.py` (1) a structural check that `member.at[s]` is exactly
0 for every arm `s != member.level` and that `submodel.arms[a][:, k] == 0` for `k != a`, and (2) a
longhand check that the direct ATE equals `mean(expit(logit Q(1,W) + eps_1 alpha_1*) -
expit(logit Q(0,W) + eps_0 alpha_0*))` from the stored arrays. Run the `cell_at` mutation
against both. For the MTP block, check `ratio_at[:, s, k]` against `member.evaluate(k, s)` for
`s != k`. Assign T-CF, T-DMAP, T-SIGN and T-UNION to a commit in plan 8.1.

### M2 (major) Public plots on a direct fit refuse with another estimand's reason, and the plot-matrix exemption hides it

`tests/unit/test_plotting_result_matrix.py:538-541`; `src/cleverly/sensitivity/positivity.py:660`;
`src/cleverly/sensitivity/balance.py:515-516`.

The `NOT_FITS` reason for `RieszResult` says "a riesz_tmle point fit whose numbers equal
method='tmle'". Since C3 the default `riesz_tmle` fit is direct, and its numbers do not equal
`method="tmle"`, so the exemption keeps the matrix green for a reason that is false. On the direct
ATE fit (`_ate()`), `plotting.overlap` and `plotting.balance` raise `CapabilityError` with
`NATURAL_COURSE_SUPPORT_REFUSAL`: "NaturalCourseMean with missing outcomes fits no treatment
propensity, and a response-only support report is not implemented" (roadmap X63). Both readers
equate `not nuisance.fits_treatment` with a natural-course fit. `learners` and `calibration`
refuse through `nuisance_models` not_applicable, which the `UNSWEPT` reason covers. Under
CLAUDE.md, a refusal must explain what is missing, and this one names the wrong estimand and the
wrong roadmap item.

Smallest fix: in each listed site, branch on a direct Riesz fit before the natural-course record
and raise a record that names the missing piece: "a direct Riesz representer fits no treatment
mechanism, so there is no propensity to tabulate". Point it to the stage tail diagnostics and
roadmap R1, or C6's family. Correct the `NOT_FITS` reason to cover direct fits, or add the
`riesz_point_direct` family to the matrix now.

Pattern search (`not ... fits_treatment` read as natural course): `positivity.py:660`
(positivity report, overlap), `balance.py:515`, `positivity.py:1258` (truncation curve defaults
to the mechanism sweep), `positivity.py:1304` (natural-course `API_REDIRECTION` text),
`positivity.py:1896` (`missingness_at_realised_arm`), `estimators/tmle.py:6476` (skipped for
direct by the `_warn_on_positivity` override, safe today).

### m1 (minor) Docs claim analytic parity without its condition (row check (a))

`docs/user-guide/capabilities.md:150`. The page says `AnalyticRepresenter()` "gives the numbers of
`method="tmle"`". The claim fails on a binary outcome that is constant in an arm. There D8's
clipped guard raises `CleverlyError`, and the shipped fit reports the point estimate with
`constant_arm_cell_plugin`. Run on `test_riesz_targeting._frame()` with `Y = 1` on treated rows:
the shipped ATE is 0.535, the status `constant_arm_cell_plugin`, the fluctuation
`separation_suspected`. The analytic Riesz fit raises (the test pins this). T-PAR-* uses no such
fixture, so this is a designed parity break that T-PAR does not record. The support row is
inherited only on fits that run, so no wrong label results. Fix: add the condition to the
sentence (also when the shipped solve reports `separation_suspected`, `singular_hessian` or
`nonfinite_step`). Add one parity-file test that asserts the shipped status and the Riesz raise
side by side.

### m2 (minor) The tail flag fires on arm prevalence, not on tails

`src/cleverly/riesz/diagnostics.py:98-104`. `ess_share` divides the Kish ESS of `w |omega|` by
all residual rows, and an arm member's `omega` is zero off its arm. A constant representer
`1/pi` on an arm of prevalence `pi < 0.1` therefore reads `extreme=True` with perfect overlap. The
leverage threshold 0.05 also fires whenever the arm has fewer than 20 rows. Fix: compute both on
the member's cell rows (`omega != 0`), or scale the thresholds by the cell share. Add a
perfect-overlap rare-arm control to T-TAIL.

### m3 (minor) The support key's dictionary kind and the status's kind can disagree

`engine.py:236-238` reads `dictionary_kind` on the whole sample. `direct.py:290-292` returns fold
0's kind, and `engine.py:499` withholds on that. A column with three distinct values overall but two
in a fold, or a user `Sieve` whose cover check turns on that column, gets a key and a status
classified on different data. Fix: classify each fold and refuse, or use one kind, when they
differ.

### m4 (minor) The plan's "declared categorical" column rule is not implemented

`dictionary.py:148-172`. Plan 2.4 makes a column categorical when it is declared categorical or
has at most two distinct values. The code honours only the count, so a declared three-level
covariate is cosine-expanded on its ECDF. Fix: pass declared categorical columns into
`history_kinds`, or record the deviation in the plan.

### m5 (minor) Deferred plan items are not recorded in the plan

C2's "stacking" (`FunctionalStack`, plan 1.1 and 3.1) and C3's 6.5 diagnostics (the regression
loss, and the analytic mechanism and truncation share) are deferred in `progress.md` only. Fix:
move them into the plan's C4 and C6 rows so the C6 gate checks them.

### m6 (minor) The label text sends users to a tool that refuses on this method

`riesz/_refusals.py:347-353`. `RIESZ_LABEL_TEXT` tells the reader to check their learner with
`result.diagnostics.nuisance_models()`. On a `riesz_tmle` fit that call raises "not_applicable"
(seen through `plotting.learners`). No registered row carries the text yet, so this is latent.
Fix: make `nuisance_models()` answer for `riesz_tmle` in C6, and add a C6 test that calls every
tool the label names on a Riesz fit.

### n1 (nit) A plain reason overstates

`_inference_status.py:1146`: "too small to approximate any weight". Should read "may not
approximate the weight".

### n2 (nit) The active-set count is not unique

`min_distance.py:431-434`: with the repeated cell column, the `active` count depends on how the
coefficient split between the copies. Say so in the docstring, or count active columns after
merging the duplicate.

### n3 (nit) Unreachable line

`tests/unit/test_riesz_parity.py:115`: `return riesz, shipped` after a return.

## Remediation (r1-fix1 1f100897, on 96464d2d)

| finding | decision | commit |
| --- | --- | --- |
| B1 | Penalty-aware boundedness test before every solve (`min_distance.bounded`: M in range(G), else the LP `min_u max_k \|(M - G u)_k\| / r_k <= 1`). A plain range check was tried first and refused ordinary fits with more columns than cell rows (p = 65, inner cell ~36 rows), where the Lasso is bounded at large c1; the LP matched the solver's non-convergence on all 144 solves of that fit. Unbounded grid values take an infinite inner loss; a fit whose chosen penalty, or whose every grid value, is unbounded is refused naming member, stage and fold. MAX_SWEEPS 100k -> 10k; a sweep-limit solve (inner or outer) warns (ConvergenceWarning via the recorder) and reuses `riesz_score_unsolved`. Empty-level law refused in < 30 s for both tunings. | 1f100897 |
| M1 | T-CF/T-DMAP: zero at other arm states, longhand ATE from stored arrays, two-shift ratio_at, MTP bijection; T-SIGN witness is the ATE Gateaux mismatch (per-arm scores stay solved); T-UNION for ey[0], ey[1], ate. | 1f100897 |
| M2 | DIRECT_NO_PROPENSITY (positivity_report, overlap), DIRECT_BALANCE_PENDING (covariate_balance, balance; R1 gap), DIRECT_NO_BOUND (truncation rule, first). Alternatives point to diagnostics.tails / diagnostics.direct, not nuisance_models()/weights(), which refuse until C6. Plot-matrix exemption text corrected. | 1f100897 |
| m1 | Keep the D8 raise; documented the parity condition in capabilities.md as a separate paragraph (C4 reflow untouched); witness test in test_riesz_parity. | 1f100897 |
| m2 | Tails computed on rows with omega != 0. Rare-arm control test. | 1f100897 |
| m3 | Dictionary kinds read on the whole sample (history_kinds), as the key does. | 1f100897 |
| m4 | No change: no numeric categorical declaration exists; string covariates become binary indicators, which the at-most-two-values rule reads as categorical. | none |
| m5 | Deferred to the parent plan: FunctionalStack/stacking (C2), 6.5 regression loss, analytic mechanism and truncation-share diagnostics, nuisance_models for riesz, evaluate_stored_representer and save/load, representer-weighted balance, plotting.weights for Riesz, T-CF dynamic/SHIFT2 parts (C4/C5). | none |
| m6 | Deferred to C6 (label sends to nuisance_models, which refuses until then). | none |
| n1, n2, n3 | Plain reason softened; `active` docstring notes the split copies; unreachable return removed. | 1f100897 |
| CI 96464d2d | riesz warnings through `cleverly._warnings.warn`; seeding site and penalty quantile classified with reasons; RieszResult summary fixture added, which found and fixed a dataclass repr dump, "submodel" in the method line, and other-method option names in the nearest-row reason; six notebooks re-executed (identify now lists riesz_tmle, "7 other methods"); quickstart and point-treatment-tmle prose say five methods. | 1f100897 |
