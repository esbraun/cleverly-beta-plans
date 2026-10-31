# X11 PR E1 implementation review: fold-evaluated CV-TMLE with baseline strata (X28)

Reviewed: `git -C /home/user/x11-pr-e1 diff 742a171..HEAD` (57908d1 code and tests; 81a8293
docs), against `X11-plan.md` section 2.5 E1, section 3 (X28 row), section 5 decision 6, and rows
8 / R2 / R8 of sections 6 and 7; the X28 roadmap row at `742a171`; `CLAUDE.md`; and
`docs/architecture-invariants.md`. Reviewer: Opus, 2026-10-31.

## Verdict

APPROVE WITH CHANGES. No blocker and no major finding.

The construction matches section 2.5. Each stratum estimate is $V^{-1}\sum_v\psi_{s,v}$, with
$\psi_{s,v}$ the $w$-weighted plug-in over the fold's stratum rows. Each fold curve is the
stratum block's curve on its $n_{v,s}$ rows times $n_v/n_{v,s}$. Under weights this is
$w_i n_v D_i / W_{v,s}$, which is exactly $(w_i/\bar w_v)\,I(S=s)D_i/P^w_{n,v}(S=s)$. The update's
weights make every reported stratum score
$\sum_v W_{v,s}^{-1}\sum_{i\in v,s} w_iH_i(Y_i-\bar Q^*_i)$ the score that the stratum block
solves. The marginal is the share mixture with the correct delta-method curve. With one stratum
the solving weights reduce exactly to the unstratified fold weights $w_i n/(VW_v)$. The default
unstratified fold-evaluated fit and the stacked stratified fit are bit-identical to `742a171` on
every configuration I ran (59 numbers, below). A 500-replication pilot covers at nominal for the
strata and for the marginal, unweighted and weighted. All ten deliberate mutations I ran are
caught by the new tests.

What should change: ratios and MSMs now meet an X28 refusal in front of their own X61 refusal
(finding 1). The docs do not say how the mixture composes with `repeats > 1`, and there it does
not compose (finding 2). The marginal curve is checked only by restating its formula (finding 3).
A few doc statements need precision (finding 4). The new composition opens downstream surfaces
that no test pins (finding 5). The rest are nits.

The PR does not close X28. Its third acceptance item, the registered calibration cell, is pending,
and the roadmap row and the experimental label say so correctly. "Study design inputs" at the end
covers that cell.

### The implementer's choices

| choice | judgment |
| --- | --- |
| solving weights $w_i\,nP_n(S=s)/(VW_{v,s})$ in place of the contract's $w_i/(VW_{v,s})$ | **Agree.** The stratified submodel's block $s$ is zero off stratum $s$, so the joint loss separates into one problem per stratum. A positive constant on one stratum's weights leaves its minimiser unchanged. The relative stopping rule divides each column's score by that column's own $\mathrm{mean}\lvert\omega h\rvert$, so it does not read the scale either, and Newton steps are scale-free. The scale is not inert everywhere, though. Under `targeting="one_step"` and under `step_bound` the solver's path reads it. Contract-scale weights move `ate[S=0]` by $1\times10^{-10}$ (one-step) and by $5\times10^{-7}$ (a 20-step bound that does not converge). The declared rules (`sample_size` with threshold $1/n$, `scaled_var` built from the contribution SDs) compare an absolute score with an absolute threshold. They are calibrated for weights that sum to $n$. The chosen scale sums to $n$, as the unstratified fold weights do, and it reduces to them at one stratum. So the implementer's form is the right one, not just an equivalent one (NIT 7 asks that the docstring say so). |
| marginal $\sum_sP_n(s)\hat\psi_s$, curve $\sum_sP_n(s)\phi_s+(w_i/\bar w)(\hat\psi_{S_i}-\hat\psi)$, variance $n^{-2}\sum\phi^2$ | **Correct, including under weights.** $\hat p_s = \sum_i w_iI(S_i=s)/\sum_iw_i$ has curve $(w_i/\bar w)(I(S_i=s)-p_s)$. Summed against $\psi_s$, that is the share term. On stratum $s$'s rows, $p_s\phi_{s,i} = p_s\,w_i\,n/(VW_{v,s})\,D_i \approx (w_i/\bar w)D_i$. So the curve is the tilted-law gradient $(w_i/\bar w)(D_{S_i,i}+\psi_{S_i}-\psi)$. Fold-local stratum curves are fine: $P_{n,v}(s)\to P(s)$, and the stored $n/(Vn_v)$ scaling makes $n^{-2}\sum_i(p_s\phi_{s,i})^2$ equal $p_s^2$ times the cross-validated display $V^{-2}\sum_v n_v^{-2}\sum_{i\in v}D_{v,i}^2$, at any fold sizes (I checked the algebra and `test_its_variance_is_the_fold_second_moment` checks it at equal sizes). Cross-stratum products vanish because the supports are disjoint. **Mean zero:** the share term sums to zero identically, $\sum_i(w_i/\bar w)\hat\psi_{S_i} = n\hat\psi$. Each $\sum_i\phi_{s,i}$ is $n$ times the solved block score. So the mean is zero to the solver's tolerance, not exactly (finding 4a). Under an unconverged `step_bound` fit it was $-1.7\times10^{-9}$ at contract scale and $2.5\times10^{-13}$ at the shipped scale. |
| `ate_regime` accepted | Agree. It is a linear contrast of regime means, built from the same stratum blocks. The exact test covers three regimes and their contrasts, including the Gateaux check. |
| every arm required in every stratum-fold | Acceptable. It matches the stacked path, whose `absent_arm_error` also requires every arm for every group (`tmle.py:5061`), and the plan's wording "an arm the target reads". The condition is conservative. The reported score sums over folds, so it stays solvable when one fold lacks an arm. A static-regime fit that reads one arm is also refused for a missing arm it never reads. That costs little and keeps one rule. |
| default target list refuses (att/atc) with remedy | Agree. Dropping `att`/`atc` silently would change the request. The remedy names `estimands=('ate', 'ey')`, and `CausalStudy.estimate(ATE(), TMLEMethod(cross_fitting=CrossFitting(fold_evaluation=True)))` with strata fits (probe), because the study requests one target. |
| `id=` refused citing X28 | Agree. The clustered fold variance would need each stratum's cluster totals per fold and a stratum-wise $t$ reference. `architecture-invariants.md` is updated consistently. |
| `intermediate=` refused | Agree. Nothing witnesses the controlled direct effect inside a stratum-fold. |
| retarget guarded | Agree. The guard is placed before the composite route and skips single-fold nuisances. Mutation M6 (guard removed) is caught. |
| learned_rule + strata still cites X11 (m) | Agree. The new text matches decision 6 and the reworded (m) roadmap row. |
| experimental label via nearest-row | Agree. No row matches, so every estimate reads "No registered study covers this configuration". It is pinned. |
| empty stratum-fold `DataError` in `_repeat_draws`, before the first learner, with no redraw suggestion | Agree. The arm-inside-stratum check reads the treatment, so a seed or fold-count retry would select the partition on treatment values. That is the reason `_POST_DRAW_REMEDY` gives. The check runs on drawn and on supplied splits, after the plan verification. |

## What I ran

- New and touched tests: `test_fold_evaluated_strata_exact.py`,
  `test_fold_evaluated_strata_refusals.py`, `test_natural_course_crossfit.py` and
  `test_refusals_before_the_nuisance_fit.py`: 170 passed. Related modules
  (`test_capability_row_predicates`, `test_cv_targeting`, `test_cv_targeting_report`,
  `test_fold_evaluated_cluster_variance`, `test_repeated_crossfit`, `test_stratified_refusals`,
  `test_stratified_targets`, `test_stratified_influence_exact`, `test_simulated_confounding_strata`,
  `test_stratified_alternating_bit_identity`, `test_learned_rule_refusals`): 697 passed.
  `test_capability_row_sweep.py -k "strat or fold_eval or cv"`: 22 passed. Documentation prose,
  links and API, `test_serialization`, `test_study_provenance`: 3,946 passed. Ruff check and
  format are clean over the tree, and mypy is clean on `_strata.py`. The worktree is clean.
- Bit-identity: one script run on `git archive 742a171` and on HEAD, at n = 1,000 with linear
  learners. Every point and variance is identical to the last digit (59 lines) for: unstratified
  fold-evaluated, the same weighted, `repeats=2`, fold targeting, and the stacked stratified fit
  of `ate`/`ey` (unweighted and weighted) and of two static regimes.
- Calibration pilot (500 replications, n = 1,000, V = 5, `outcome_by_arm=True` linear $\bar Q$,
  logistic $g$). Three strata from $W_1$ at shares of about 0.27/0.38/0.34. Effect
  $1+1.5W_1$, so the stratum ATEs are -0.82, 0.86 and 2.60. Coverage, unweighted: marginal
  0.948, strata 0.956/0.970/0.956. Weighted ($w = 1+2\cdot1\{W_2>0\}$): 0.952,
  0.954/0.942/0.950. The mean SE is within 4% of the MC SD in every cell. Removing the share term
  would cut the marginal variance by about $\sum_sp_s(\psi_s-\psi)^2/n \approx 1.8\times10^{-3}$
  of $6.8\times10^{-3}$, an SE of 0.071 against 0.083, so nominal coverage of roughly 0.92.
- Scale probe (binary outcome, `DummyClassifier` outcome, n = 2,000), shipped scale against the
  contract scale under `relative`, weighted `relative`, `sample_size`, `scaled_var`, weighted
  `scaled_var`, `one_step` and `step_bound=0.05`. Identical to $10^{-10}$ except one-step
  ($10^{-10}$) and the unconverged step bound ($5\times10^{-7}$). See the choices table.
- Mutations, each in a `git archive` copy, against the three refusal and exact modules. All are
  caught.

  | mutation | failures |
  | --- | --- |
  | M1 share term removed from the mixture curve | 3 |
  | M2 share term unweighted ($w_i/\bar w\to1$) | 1 |
  | M3 global share $n/n_s$ in the fold curve | 14 |
  | M4 arm-inside-stratum split check removed | 1 |
  | M5 solving weights by row count, not weight mass | 3 |
  | M6 retarget guard removed | 1 |
  | M7 unweighted stratum shares in the mixture | 1 |
  | M8 fold-varying factor on one stratum's solving weights | 11 |
  | M9 empty-stratum split check removed | 1 |
  | M10 mixture variance ×1.05 | 3 |

  M2 and M7 are caught only by the restated formula (finding 3). Contract-scale weights (M0)
  fail nothing, as expected.
- Downstream probe on a fold-evaluated stratified fit: `summary()`, `save()`/`cleverly.load()`
  (bit-equal), `diagnostics.score_equations()` (all 13 rows pass, the largest curve mean
  $1.9\times10^{-12}$), `truncation_curve()`, `validate()`, `assess()`, `retarget` at new
  `g_bounds`, `simultaneous=True` (the default), three arms (20 estimates, every mixture
  built), and `sensitivity.omitted_confounding("ate")` and `robustness_value("ate")`, which
  return limits (finding 5). `ey_obs`, `par`, `paf`, `rr`, `or` and `att` refuse with the X28
  text.
- Unequal folds: the exact module passes unchanged at `N_FOLDS = 3` (sizes 334/333/333). At the
  shipped `N_FOLDS = 4` every fold has 250 rows (NIT 8).

## Findings

### 1. MINOR: ratios and MSMs now meet an X28 refusal in front of their X61 one

Location: `estimators/tmle.py::_preflight_fit_configuration` (the new
`fold_evaluated_strata_refusal` call at line 1826) runs before the `cv_evaluation`
`{"rr", "or", "msm"}` refusal at line 1874, which cites X61. Docs: the X28 roadmap row ("Every
other target group refuses with this item's id: ... ratios, ... MSM targets"),
`point-treatment-tmle.md` and `scope-and-refusals.md`.

Why: `rr`, `or` and an MSM are refused under `cv_evaluation=True` with or without strata,
because no fold-evaluated construction exists for a nonlinear aggregate (X61). With strata the
user now reads that the stratified form "needs its own fold-evaluated stratum construction ...
(X28)". After dropping `strata=`, the same request meets X61. The root gap is X61, and X28 cannot
deliver it on its own. Section 2.5 says the nonlinear aggregates are "already refused under
`cv_evaluation=True`". That wording permits the current routing but does not require it. A refusal
should name the item that has to land first.

Fix: drop `rr`, `or` and `msm` stems from the X28 `other` list. Equivalently, let the X61 ratio
and MSM refusal run first. Keep the X28 refusal for `att`, `atc`, `ey_obs`, `par`, `paf`, ipsi,
policies and natural course. Update the `REFUSED["an MSM"]` fragment to X61. In the three docs,
write "ratios and MSM coefficients keep their X61 refusal under `cv_evaluation=True`".

### 2. MINOR: under `repeats > 1` the marginal is not the mixture of the reported strata

Location: `_cv_detail` / `_combine_repeats` take `median_estimates` name by name. Docs:
`cv-tmle.md` ("The marginal estimate is $\hat\psi = \sum_s P_n(S=s)\hat\psi_s$"),
`point-treatment-tmle.md` and the roadmap row.

Why: with $R$ draws, the reported marginal is $\mathrm{median}_r\sum_sP_n(s)\hat\psi_{s,r}$, and
the reported stratum estimate is $\mathrm{median}_r\hat\psi_{s,r}$. The median does not commute with
the mixture. On my probe (n = 1,000, R = 3), `ate` = 1.4828 and $\sum_sP_n(s)\,$`ate[S=s]` =
1.4945, a gap of 0.18 SE. This is the same non-composition that `ate` against `ey[1] - ey[0]`
already has under the median (0.0029 on the same fit), so the behavior is consistent with the
package. But the docs state the mixture identity unconditionally, and
`test_repeated_splits_fit` checks only that the names exist.

Fix: add one sentence to the `cv-tmle.md` paragraph: "With `repeats > 1` each estimate,
marginal and stratum, is the median over draws of its own value, so the reported marginal is the
median of the draws' mixtures and need not equal the mixture of the reported stratum medians."
Extend `test_repeated_splits_fit` to assert, for each draw in `result.repeats` (or whatever holds
the per-draw reports), that the marginal is that draw's mixture.

### 3. MINOR: the marginal curve has only a restated check

Location: `tests/unit/test_fold_evaluated_strata_exact.py::TestTheMarginalEstimate::test_it_is_the_share_mixture_of_the_strata`.

Why: the stratum curves are checked against an independent complex-step Gateaux derivative. The
marginal curve is checked against the same expression the code uses, retyped. M2 (unweighted share
term) and M7 (unweighted shares) are caught only because the test retypes the weighted form. A
shared misreading, for example $w_i$ in place of $w_i/\bar w$ in both places, would pass. The
weighted share term is the one new derivation in the marginal.

Fix: add an independent check of the share term on the discrete law. Hold the reported
$\hat\psi_s$ fixed as $c_s$. Take the contamination derivative (`law.contamination_eif`) of
$\Psi(P) = \sum_sP_w(S=s)\,c_s$ under the covariate tilt `COVARIATE_WEIGHT`, at the global
empirical law. Assert that the marginal curve minus $\sum_sP_n(s)\phi_s$ equals that derivative
cell by cell. That needs no new machinery.

### 4. MINOR: doc precision on the curve, its mean, its variance and the weights

Location: `docs/technical-reference/cv-tmle.md`, the new "Fold evaluation with baseline strata"
paragraphs, and the `stratum_mixture` docstring.

Why and fix, one item each:

- (a) "That curve has mean zero because each stratum score is solved." The share term sums to
  zero identically. The stratum part sums to $n$ times the solved block score, so the mean is zero
  to the solver's tolerance. Under a declared stopping rule or a step bound it is only as small
  as that rule allows. Write: "The share term sums to zero exactly, and each stratum part to the
  solver's tolerance, because each stratum score is solved."
- (b) "Fold $v$'s stratum curve is $I(S=s)D_{s,v}/P_{n,v}(S=s)$". Under weights the curve also
  carries $w_i/\bar w_v$, and the code's form is $w_in_vD_i/W_{v,s}$. Add the weight factor, or
  say "with $D_{s,v}$ carrying the fold-normalised weight $w_i/\bar w_v$".
- (c) The page never states the marginal's variance rule. Add: "Its variance is
  $n^{-2}\sum_i\phi_i^2$. On each stratum part this equals the cross-validated display above,
  since $\phi_s$ is stored as $n/(Vn_v)$ times the fold curve." The `stratum_mixture` docstring
  says it, and the statistician reads the page.
- (d) "Inside a stratum that weight is $w_i/(VW_{v,s})$ times a constant, which moves no root".
  This is true. Add why the constant is $nP_n(S=s)$ and not 1: the weights then sum to $n$ and,
  at one stratum, equal the unstratified fold weights, so the declared stopping thresholds,
  one-step walks and step bounds read the same scale as the unstratified fit.

### 5. MINOR: downstream surfaces newly reachable on this fit, with nothing pinned

Location: `sensitivity.omitted_confounding`, `robustness_value`, `diagnostics.truncation_curve`,
and simultaneous bands (`simultaneous=True`, the default; every new test passes
`simultaneous=False`).

Why: before this PR a fold-evaluated stratified fit could not exist, so none of these ran on one.
Now `omitted_confounding("ate")` returns confidence limits with `limit_reading=None`, built from
the mixture estimate and its curve. The reasoning plausibly holds: the mixture's Riesz
representer equals the marginal one, $\sum_sp_s\,I(S=s)H/p_s = H$, and the bias is linear. But
no witness covers the composition, and the bound does not visibly carry the experimental status
of its input. The band reads the joint covariance of the fold-scaled stratum curves and the
mixture curve, which is also untested. The CLAUDE.md rule is to refuse an unsupported but
well-posed composition explicitly, or to cover it.

Fix (either): add a smoke test that fits with the default `simultaneous=True` and calls
`omitted_confounding("ate")` and `truncation_curve()`, and asserts finite output and that the
bound's support reads experimental. Or refuse the part G bound on a fold-evaluated stratified
fit with `IMPLEMENTATION_GAP` and `roadmap="X28"` until the registered cell exists. I prefer the
smoke test plus one sentence in the X28 row.

### 6. NIT: the drop-and-warn path that `_fold_evaluated_strata` describes cannot run

Location: `estimators/tmle.py::_fold_evaluated_strata`. The docstring says "A stratum estimate
that some fold cannot evaluate is dropped with the warning of `_average_over_folds`", and the
mixture loop has `if not all(name in stratum_report ...): continue`.

Why: `_estimates_for` is called without `drop_undefined=True`, and no whitelisted target
declares `undefined_when`. A fold that could not evaluate a stratum would therefore raise, and the
`continue` is dead. If the drop path were ever reached, a marginal would vanish from the report
silently, with only the stratum warning.

Fix: delete the docstring sentence, and replace the `continue` with a `RuntimeError` naming the
missing stratum estimate.

### 7. NIT: state where the solving-weight scale matters

Location: `_strata.py::fold_evaluated_stratum_weights` docstring ("it moves no root").

Why: see the choices table. The roots are identical, but the one-step walk and a step-bounded
walk read the scale.

Fix: add "The one-step walk, a step bound and the declared stopping thresholds read the scale,
and this one matches the unstratified fold weights (it equals them at one stratum)."

### 8. NIT: the exact module uses equal folds only

Location: `tests/unit/test_fold_evaluated_strata_exact.py`, `N_FOLDS = 4` with N = 1,000.

Why: every fold has 250 rows, so the $n/(Vn_v)$ factor in the stored stratum curves, and in the
mixture that reads them, is 1 throughout. The module passes unchanged at `N_FOLDS = 3`
(334/333/333), so the change is free.

Fix: set `N_FOLDS = 3`, or assert in `TestThePremises` that the fold sizes differ.

### 9. NIT: the missing-treatment branch of the X28 refusal is unreachable and unwitnessed

Location: `_strata.py::fold_evaluated_strata_refusal`, the `has_missing_treatment` branch. The
refusals test pins the X53 composite refusal instead.

Why: the X53 refusal comes first on every cross-fitted fit, and `cv_evaluation` needs
cross-fitting. When X53 part (c) lands, this branch goes live with no test.

Fix: call `fold_evaluated_strata_refusal(CausalData(...missing treatment...), ("ate",))`
directly in the refusals module, and assert the X28 text.

## Study design inputs (X28 calibration cell)

- **Law.** Reuse the `_learned_rule_law.py` family as section 3 requires, with a fixed, known
  target (no learned rule in E1), so truth is a grid integral of $\bar Q_0$ over $W\mid S=s$
  and needs no refit. Cut $S$ from $W_1$ into 3 strata at unequal shares (about 0.2/0.35/0.45).
  Unequal shares are what make the fold-local and the global share differ. Use a strongly
  heterogeneous stratum effect, so that the share term carries real variance. In my pilot it was
  about 25% of the marginal variance.
- **Primary cells.** `estimands=("ate", "ey")` with 3 strata, n = 1,000, V = 5, unweighted. A
  weighted cell with $w$ varying *within* strata (on $W_2$, not $W_1$), because a weight that
  is constant within strata does not exercise $W_{v,s}$ against $n_{v,s}$. Optional: a regime
  cell (`ate_regime` with one stochastic regime), and one cell at V = 10 to stress the
  stratum-fold-arm cells.
- **Claims per cell.** Coverage of each stratum `ate[S=s]` and of the marginal `ate`, as one
  family under the arm-pooled predictive rule. The budget comes from pilots at declared size. My
  linear-learner pilot ran at about 0.1 s per fit and covered 0.94 to 0.97 in 500 replications,
  so a few thousand replications per cell is cheap with explicit learners.
- **Controls that must fail.** (i) The plan's invalid-inference control, the stratum curve
  without $1/P_{n,v}(S=s)$. It shrinks the stratum SE by a factor of about $p_s$ (0.2 to 0.45),
  so it fails by a wide margin and is a weak discriminator. (ii) I recommend adding the marginal
  curve without the share term. It under-covers modestly (about 0.92 in my pilot), and it is the
  one control that tests the new marginal derivation. (iii) The plan's targeting control is the
  untargeted stratum plug-in with `drop_w1_learner()`. $S$ is a step function of $W_1$ and is an
  adjustment column, so the learner still sees $S$, and part of the $W_1$ misspecification is
  repaired. Confirm in the pilot that the untargeted plug-in's stratum bias is at least about
  1 SE at n = 1,000. If it is not, drop $W_1$ and $S$ from the outcome learner's design, or make
  the within-stratum $W_1$ slope steeper.
- **Pilot measurements.** The rate of the new empty stratum-fold and arm-in-stratum `DataError`
  at each declared n and V (the smallest stratum × arm × fold cell). The fluctuation's convergence
  rate. The gap between the stacked stratified report and the fold-evaluated report, as a
  descriptive row only, never as a comparator.
- **Repeats.** Keep R = 1 for the calibration claim. Under R > 1 the median does not compose
  with the mixture (finding 2), so any R > 1 row is descriptive.
- **Out of scope.** The learned rule with 3 strata belongs to E2's cell. Clusters, missing
  outcomes and the ATT/ATC stay refused, so they get no cell.
