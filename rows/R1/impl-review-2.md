# R1 implementation review 2: fixes to review 1, and stage C4

Range: (A) r1-fix1 `git diff 96464d2d 1f100897`, merged in e81051e1; (B) C4
`git diff 96464d2d 8df81843`. Plan rev 6. Read-only review. Runs were made in a scratch worktree
at e81051e1 (`PYTHONPATH=src`, import checked to resolve to the worktree).

**Verdict: merge after fixes** (no blocker or major; the minors can land with C5 or C6).

Counts: 0 blocker, 0 major, 5 minor, 2 nit.

## Verified, no finding

- **B1 fix.** `min_distance.bounded` is the right test. `f(rho) = 1/2 rho'G rho - M'rho + r'|rho|`
  with `G` PSD is bounded below iff `M' v <= r'|v|` for every `v` in `null(G)`, iff
  `M in range(G) + box(r)`, which is the LP `min_u max_k |(M - G u)_k| / r_k <= 1`. A bounded
  piecewise-quadratic problem attains its minimum, so a passed test means that a minimizer
  exists. The test runs on the scaled `G`, `M` that the solver reads (`_path`). A zero column
  keeps scale 1 and is caught. The theorem tuning's `break` is valid because a uniform `r`
  makes the box shrink monotonically with `c1`. The appendix tuning's per-pass `continue` is
  conservative. Function checks: the review's two `G` cases give False at `r = 0.1`. The
  repeated case flips to True at `r = 0.2`, and the recession-zero edge `r = 0.15` gives True.
  On the default dictionary the repeated cell column leaves `M` in `range(G)`, so ordinary fits
  with `p` below the cell rows never reach the LP.
- Check (d), part 1: an unbounded grid value takes an infinite loss and is never chosen. This
  does not bias `c1` in the sense the theory needs. 2.4's finite-union step gives the selected
  fit the largest candidate rate under any data-dependent rule over the grid. Excluding the
  small penalties that some inner fold cannot bound moves the choice toward more shrinkage,
  still inside the grid. A chosen penalty that the outer fold cannot bound is refused, never
  silently replaced.
- B1 tests: both two-column cases on each side of the edge, solver against test
  (`test_riesz_direct.py:1250`); a dictionary wider than the cell (`:1275`); an empty level
  refused in under 30 s for both tunings; the sweep cap warns and withholds. 11 selected tests
  pass.
- **M1 fix.** Zero at other arm states, longhand ATE from stored arrays, and the `cell_at -> 1`
  mutation (`test_riesz_direct.py`, and again on MAR in `test_riesz_mar.py:405-434`).
- **M2 fix.** Ran on a direct MAR ATE fit: `overlap` raises `DIRECT_NO_PROPENSITY`, `balance`
  raises `DIRECT_BALANCE_PENDING`, and the truncation rule raises `DIRECT_NO_BOUND` first.
  `DIRECT_NO_BOUND` is 6.2's text. The alternative paths `stacks[0][k].diagnostics.tails` and
  `.direct.balance` exist. The `NOT_FITS` reason now names both routes and C6.
- m2 (tails on `omega != 0`), m3 (whole-sample kinds feed `fit_dictionary`, so the key and the
  status read one classification), n1 to n3: as stated in the remediation table.
- **C4 plan conformance.** `ComposedRepresenter` products match 2.1 literally: `omega_plugin`
  stars only stage `j`. `target_member` follows 2.6. The covariate is `omega_observed` on
  `R_j`, the plug-in moves with `omega_plugin` at each term, and `P*_j` is `Z*_{j+1}`.
  `stack_curve` is 2.3. The four new `NestedFunctional.validate` conditions (nested histories,
  outermost `A = every row`, `R_j` inside `A_{j-1}`, states keep the outer regressors) are what
  the storage-order identity needs, and each has a refusal test. Every C4 gate test exists:
  T-PAR-MAR, NESTED3 and SHIFT2 (T-GATEAUX, T-REMAINDER), T-MASK, T-ORDER, T-STAR,
  T-STAR-INERT (with its non-vacuity check), and T-DMAP-ROWS (MAR stage and NESTED3 node 2,
  both with the `R_j` mutation). `test_riesz_nested.py` and `test_riesz_mar.py`: 42 pass.
- **NESTED3 trace.** At the exact law the estimate is the truth to 1e-12, and the curve is the
  complex-step EIF. I also drew 20 samples of n = 4,000 from `NESTED_PROBS`, cross-fitted with
  5 random folds, used gradient-boosted stage regressions and the true composed representer:
  mean 0.67233 against truth 0.67503 (bias 0.08 SD), SD 0.0320, mean SE 0.0294, coverage
  19/20. No defect.
- **MAR direct trace** (cell `1(C=1)1(A=a)`, no missingness model). `point_history` sets the
  observed cell to `(A == a) * seen`, the state cell to 1 (`cell_at`), and the moment rows to
  every training row. `M = E[q(W)]` and `G = E[1(C=1)1(A=a) q q']`, so the population solution
  is `1(C=1)1(A=a)/(g pi)` (2.2). `nuisance.missingness is None` and no planned
  missingness role exists. `alpha = 0` and `alpha_star != 0` on `C = 0`. On the exact MAR law
  with the oracle outcome, the 5-fold direct ATE is 0.21008 against truth 0.21.
- Analytic components: both use `self.nuisance_bound`, and `build_submodel` bounds `g` and `pi`
  separately. So `treatment(missingness=1) x 1(C=1)/pi_b` equals the shipped covariate
  exactly, including where a bound binds, not only on the fixtures. The MTP column map
  (`pi[:, 0]` observed, `pi[:, column + 1]` assigned) has a source mutation that is caught.
- **Row check (a).** The plan's theory supports cross-fitted analytic MTP with a missing
  outcome, and it need not refuse. One stage of 2.2's MAR form with the MTP map gives
  `alpha = 1(C=1) g^d/(g pi)`. That is the indicator reduction with `(A, C)` as the exposure,
  the same step roadmap X53(d) grades "natural extension" (Díaz et al. 2023, Theorem 3).
  Cross-fitting is the standing assumption of Remark 2. The architecture rule blocks only
  missing fundamental theory. X53(d) stays open for the shipped TMLE for want of evidence, not
  theory, so experimental is the correct label. The cross-fitted pieces (out-of-fold `pi` at
  shifted doses through `_mechanism_designs`, and the joint MTP columns) are the ones T-PAR-MTP
  (cross-fit) and T-PAR-MAR (cross-fit) already test. A run on `_dose_effect()` at 5 folds sits
  -0.11 and -0.001 SE from the in-sample shipped fit. See m3 for the wording.
- **Row check (b): consistent with 6.4.** 6.4 lists "MTP with a missing outcome under direct"
  as experimental. Direct arm MAR is the `riesz-direct` DL-mar cell (5.3), so it has no reason
  of its own.
- **Row check (c): no shipped path changes.** `fit_missingness` defaults to True in
  `fit_nuisances`, `plan_nuisances` and `TMLE._fit_nuisances`. Every shipped caller omits it.
  The learner-resolution change is `(has_missing_outcome and True) or has_missing_treatment`.
  Only `RieszTMLE._nuisances` and `_plan_flags` (direct) pass False. A declared
  `missingness_learner` on a direct fit is refused by R-D3. R-G8 keeps a missing treatment
  away, so the mixed branch cannot be reached.
- X129: the new reason "no registered study covers a direct modified treatment policy with a
  missing outcome." certifies no learner.
- Project rules: no compatibility code. `itertools.pairwise` exists from 3.10. Exact-law
  checks pin `rtol` 1e-12 or 1e-8 on enumerated quantities, and parity uses
  `np.array_equal`. No version-sensitive float pins.
- Plots and assessment: C4 adds no exemption, and the fix's `NOT_FITS` text names C6 under R1.
  `AVERAGE_MAP_REFUSAL` (IMPLEMENTATION_GAP, R2) is internal until C6's public custom entry.

## Findings

### m1 (minor) The boundedness LP costs minutes per solve when the dictionary is wider than the cell

`src/cleverly/riesz/min_distance.py:233-272`, called at `:590` and `:606` for every grid value,
every appendix pass and every inner fold.

When `p` exceeds the member's cell rows, `G` is rank-deficient, so `M` leaves its range and the
LP runs on each solve. Timed on random rank-deficient `G` (rows < `p`): `p = 256`, 0.2 s;
`p = 1,024`, 12-15 s; `p = 2,048`, 100-127 s per call. A theorem-tuned ATE with 5 outer folds
and 5 inner folds makes about 6 x 6 x 5 x 2 = 360 calls. The default dictionary reaches
`p = 1,025` with five continuous columns at any `n_train` below 3,125, where the treated cell
always has fewer rows than `p`. That adds 1-2 CPU-h per fit. At `p = 2,048` it adds about 12 h,
inside the 4,096 columns that R-D4 accepts and the support text advertises. Correctness is
unaffected.

Second part: `program.status != 0` (HiGHS iteration limit or numerical trouble) returns False.
`unbounded_error` then tells the user that the loss is unbounded, which nobody showed.

Smallest fix: under the theorem tuning `r` is uniform, so `t(r) = t_1 / r` with one LP per `(G, M)`
(`t_1 = min_u ||M - G u||_inf`), and every grid value is decided from `t_1`: one LP per path
instead of six. Raise a solver error, not the unbounded refusal, when the status is not 0. Record
the cost for wide dictionaries in the R-D4 or `DirectRiesz` docstring.

### m2 (minor) A sweep-limit solve outside the chosen fit withholds the interval with a reason that is false for it (row check (d))

`min_distance.py:724, 740`; `direct.py:488-495`; `_inference_status.py:1184-1190`.

`DirectFit.converged` also reads every inner-fold solve and the unchosen outer grid values. When
one of those reaches `MAX_SWEEPS` and the chosen outer solve converges, three things happen:
- the fit is stamped `riesz_score_unsolved`;
- the warning says "on outer fold(s) [k]";
- the status reason says the curve "reads a representer that is not the minimizer the rate
  theorem reads".

All three are false there. The representer is the exact minimizer at a grid value, and by the
finite-union step a selection read from a non-converged inner loss still inherits the
candidates' rate. Withholding when the chosen outer solve stops at the cap is right: its
`rho` is not the minimizer.

Smallest fix: keep the withholding for the chosen outer solve only. For an inner or unchosen
non-converged solve, warn with "inner fold" wording and keep the interval. If the cautious
behaviour is kept instead, make the warning name the fold kind and the reason say "or a
penalty-selection solve stopped at its sweep limit". Add a test that caps one inner solve only.

### m3 (minor) The docs and the plan state parity and "no source open" for a configuration that `method="tmle"` refuses

`docs/user-guide/capabilities.md:148-151`; plan `1.2` line 182; `tests/unit/test_riesz_mar.py:159-169`.

The page now says that `riesz_tmle` fits a modified treatment policy effect "with the outcome
recorded on every row or missing at random". It also says that `AnalyticRepresenter()` "gives
the numbers of `method="tmle"`". On a cross-fitted policy with a missing outcome,
`method="tmle"` refuses (X53(d), run: "both apply to a discrete treatment only"), so there are no
numbers to equal. The fit reads experimental with the generic "No registered study covers this
configuration". Plan 1.2 says "no source records it open", but roadmap X53(d) records this
composition as open for TMLE.

Smallest fix: condition the sentence ("...the numbers of `method="tmle"` wherever that method
fits the effect; a cross-fitted policy with a missing outcome, which `method="tmle"` refuses
(roadmap X53), runs and reads experimental"). Amend plan 1.2 to cite X53(d) as the natural
extension that R1 covers experimentally.

### m4 (minor) The cross-fitted arm-MAR minimum-content preflight is skipped for `riesz_tmle`

`src/cleverly/estimators/tmle.py:4904` (`self._assessment_method == "tmle"`).

The stacked arm-indexed contract's other checks reach `RieszTMLE`, but its
`_preflight_arm_indexed_folds` does not. That preflight requires two respondents, two
nonrespondents and two respondents per arm, checked before any learner. Run: an ATE on
`_mar_frame()` with one respondent in arm 1, 5 folds.
- `method="tmle"`: `DataError` before learners, naming the count and the remedy.
- Riesz analytic: `CleverlyError` from the guard after all learners ("no root inside the clip").
- Riesz direct: `CleverlyError` from B1 ("no minimum-distance solution ... on some inner fold").

Neither Riesz route is silent, but each refuses late and names a symptom, not the cause.

Smallest fix: run the preflight for `riesz_tmle` as well (`_assessment_method in ("tmle",
"riesz_tmle")`), and for the direct route drop the missingness-learner part of it. Add a refusal
test on that fixture.

### m5 (minor) No test exercises the analytic fit's guard against an observation bound that binds

`src/cleverly/riesz/engine.py:579-640` (`_components`); `test_riesz_mar.py:94-104`.

`_assert_components` checks `prod(components) == alpha` on fixtures where the missingness bound
never binds. The identity holds by construction today, because `build_submodel` bounds `pi` and
`g` separately at `self.nuisance_bound`. Nothing pins that: if the builder ever bounds the joint
`g pi` (its docstring at `submodel.py:435-438` names the joint as a propensity input), the
recorded components would diverge silently from the stored `alpha`.

Smallest fix: one T-PAR-MAR case with `nuisance_bound` set above the smallest fitted `pi`,
asserting the component product against the stored `alpha` and `alpha_star`.

### n1 (nit) A branch marked unreachable is now reached

`src/cleverly/sensitivity/missingness.py:690` (`# pragma: no cover - guarded above`). On a
direct MAR fit, `missingness_tilt` reaches it and raises "missingness_tilt requires a fitted
missingness mechanism" with no alternative. 6.2's direct record (INVALID_DECLARATION, no
missingness model) is C6. Until then, drop the pragma or point the comment at C6's T-REF.

### n2 (nit) `RieszStageFit.components` documents a type the package does not export

`result.py` documents `components : tuple of Component`, while `Component` and
`ComposedRepresenter` stay out of `cleverly.riesz`. Say "internal" in the field doc until C6
decides.

## Remediation (r1-fix2 228742c1, on e81051e1)

| finding | decision | commit |
| --- | --- | --- |
| m1 | `min_distance.Boundedness`: one eigendecomposition of G per training set; exact certificates first (M in range; `\|M_N\| <= r` bounded via least squares; `\|M_N\|^2 > r'\|M_N\|` unbounded along `v = M_N`); otherwise the LP over the rank(G) range basis (highs-ipm with crossover), and under the theorem tuning one program `t_1` per path read as `t_1 / r`. Timing at p=2,048, rank 600: the program takes ~8 s, against 100-127 s for the old full program; eigh takes ~1 s; at most one program per path. A solver status other than 0 raises a CleverlyError saying the test did not finish. Cost documented in `DirectRiesz` Notes. Tests: at most one LP per theorem path on a wide problem; reduced program and certificates agree with the full p-column LP on both sides; failed program raises. | 228742c1 |
| m2 | Took the reviewer's first option: `DirectFit.converged` is the chosen outer solve only; the new `selection_converged` covers inner solves. Only the chosen solve at the cap withholds (warning says "at the chosen penalty"). A search-only cap warns ("penalty search ... inner fold ... the interval stands") and keeps the status. Status reason and inference.md row say "at the chosen penalty". Test caps the inner paths only. | 228742c1 |
| m3 | capabilities.md: the analytic route gives `method="tmle"`'s numbers "where `method="tmle"` fits the effect"; a new paragraph says a cross-fitted MTP with a missing outcome is refused by `method="tmle"` (X53 open for want of a study), runs under `riesz_tmle` with either representer by the missing-outcome representer theory, and reads experimental. Plan correction for the parent, plan 1.2 line 182: replace "no source records it open" with "roadmap X53(d) records the cross-fitted composition as open for the shipped TMLE, as a natural extension without a study; R1 covers it experimentally". | 228742c1 (docs); plan text to the parent |
| m4 | `_preflight_missing_outcome_folds` runs the arm-indexed preflight for `riesz_tmle` too, with its plan flags: the direct route (no response or treatment model) skips the nonrespondent count, the response support and the response/treatment Super Learner roles. Shipped TMLE is unchanged (default flags). Test: one respondent in arm 1, 5 folds, learners that fail on fit; both routes raise DataError naming the count before any learner. | 228742c1 |
| m5 | Test on a law with observation `expit(2 - 5 z)`, where over 2% of fitted pi fall below the default bound of 0.01. Asserts the component product equals the stored alpha and alpha_star, and that the factor's maximum is 1/bound. It passes on the base too, as a pin should. | 228742c1 |
| n1 | Removed the pragma. The message names the cause (a direct representer learns no missingness model), the alternative is AnalyticRepresenter (checked: the tilt runs there) or method="tmle", and a comment points to C6's 6.2 record. Test added. | 228742c1 |
| n2 | `components` field doc says `Component` is internal until C6's public custom entry. | 228742c1 |
