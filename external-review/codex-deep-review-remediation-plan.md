# Codex deep review: remediation plan

- Triage: `external-review/codex-deep-review-triage.md`
- Planner: Opus thread "Fix the Codex review findings", 2026-11-10
- Implementation: one Opus (medium) thread per fix group below. Study runs follow the project's
  study rules (Opus design review first, Sonnet runner thread, results back to the group thread).
- Priority: Eric 2026-11-10, these come before other roadmap work.

## Fix groups and merge order

| group | findings | PRs | files it owns | merge order |
| --- | --- | --- | --- | --- |
| A | CDR-001 | A1 (withhold the wrong intervals now), A2 (targeted tilt with valid intervals, plus a registered study) | `sensitivity/missingness.py`, the `tilt_*` vocabulary entries, the tilt sections of `validation-methods.md`, `results-assessment.md`, `scope-and-refusals.md`, the tilt cells of `plots.ipynb`, `survey-nonresponse.ipynb`, `population-impact.ipynb` | A1 first of all PRs; A2 after A1 |
| B | CDR-005 | B (linked MSM projection by quasi-likelihood) | `msm.py`, `inference/influence.py` MSM parts, `fluctuation/submodel.py` MSM parts, `estimators/targeting.py` `solve_with_projection`, `longitudinal/msm.py`, stratified and SDR projection paths, `msm-projections.md` | independent |
| C | CDR-002, CDR-004, CDR-006, CDR-007, Q1 | C (small correctness fixes) | `learners/super_learner.py`, `estimators/dose_response.py`, `plotting/_sensitivity.py`, `tests/studies/dose_response_law.py` docstring only, learner docs | after A1 (both may touch notebook outputs) |
| D | CDR-003 | D (full competing-risk cells) | `longitudinal/hazard.py`, `tests/unit/test_hazard_full_cells.py`, the full-cell paragraph of `longitudinal-tmle.md` | independent |

Shared files: `src/cleverly/_summary/vocabulary.py` (each group edits only its own entries) and
`tests/prose-report.md` (refresh with `python -m tests.prose --update` after taking main only when
GitHub shows a conflict). The X90 branch `claude/project-thread-if3miw` adds a
`refuse_augmented_trial` line at the top of `missingness_tilt` and `tipping_gamma`; group A takes
it from main if X90 merges first.

Each group thread first reads its section below against the code and reports any disagreement to
the planning thread before writing code. Each PR gets an Opus (medium) implementation review in
its own thread before merge. A2 and B also send their PR to the planning thread for a
statistical-claim review before merge.

## Group A: missingness tilt (CDR-001)

### A1: stop publishing the wrong intervals (fast PR)

Goal: no confidence interval, and no confidence-limit tipping point, is published for any tilted
parameter at gamma != 0 until A2 lands.

1. In `_tilt_payload`, drop the `target.keeps_interval` branch at gamma != 0: every target off
   gamma = 0 publishes its spread through `_plugin_spread` under the `plugin_` names. The
   gamma = 0 row keeps the fit's own names and values.
2. `tipping_interval_refusal` refuses `use_ci=True` for every estimand (an `IMPLEMENTATION_GAP`
   refusal; the sentence says the tilt's off-MAR interval is not yet derived and points to the
   point search). Keep the existing refusal order (fit-wide rules first).
3. Rewrite the false claim wherever it appears: the module docstring caveat (lines 52-57), the
   `tilt_interval` vocabulary entry, the plot footer that quotes it, `validation-methods.md` (the
   tilt section at about lines 2533-2569), `results-assessment.md`, and `scope-and-refusals.md`.
   State plainly: off gamma = 0 the band is the MAR standard error around the tilted point, a
   diagnostic and not a confidence interval, because the tilted parameter has its own sampling
   variance.
4. Tests: the reviewer's CDR-001 law as a regression test that the gamma = 2 row carries
   `plugin_std_err` and no `std_err`/`ci_*` columns; `tipping_gamma(use_ci=True)` refuses for an
   arm mean and for `ate`; the plot draws no `cleverly-interval` artist off gamma = 0. Update the
   existing tests that assert intervals at gamma != 0 for arm means and contrasts (this is a
   contract change, not a weakened test).
5. Rerun the stored outputs of the notebooks that show a tilt (`plots.ipynb`,
   `survey-nonresponse.ipynb`, `population-impact.ipynb`) and run
   `pytest -q tests/unit/test_documentation_runtime.py -k <stem> -m slow` for each.
6. Prose check and ledger per CLAUDE.md, `nox -s docs`, targeted tests, PR, merge on green.

### A2: target the tilted parameter and give it a valid interval

**The functional.** For arm `a`, tilt `gamma_a = gamma * direction[a]`, scaled outcome in [0, 1],
`pi_a(W) = P(Delta = 1 | A = a, W)` (the full-covariate mechanism `tilt_missingness` reads),
`Q_a(W) = E[Y | Delta = 1, A = a, W]`, `h_a = expit(logit Q_a + gamma_a)`:

`psi_gamma(a) = E_W[ m_a(W) ]`, `m_a = pi_a Q_a + (1 - pi_a) h_a`.

**Its influence function.** With `kappa_a = pi_a + (1 - pi_a) h_a (1 - h_a) / (Q_a (1 - Q_a))` and
the residual block

`R_a = Delta kappa_a (Y - Q_a) / pi_a + (Q_a - h_a)(Delta - pi_a)`,

- arm mean: `D_a = m_a(W) - psi + I(A = a) R_a / g(a | W)`;
- linear contrast of arm means: the same combination of `D_a`;
- ATT (conditioning arm `t`, `p = P(A = t)`):
  `D = [ I(A = t)(m_1 - m_0 - psi) + g(t | W) sum_a s_a I(A = a) R_a / g(a | W) ] / p`, with
  `s_1 = 1`, `s_0 = -1`; ATC likewise;
- natural course: `D = m_A(W) - psi + R_A` (received arm, no `1/g`);
- `rr`, `or`: the delta method on the log scale from the arm curves, as the fit's own ratio
  targets do; `par = psi_nc - psi_a`, `paf = 1 - psi_a / psi_nc` likewise.

At gamma = 0, `kappa = 1`, `h = Q`, the mechanism term is zero and every curve is the fit's MAR
curve. The implementer re-derives each line and checks it with an exact-law Gateaux test before
relying on it.

**Robustness (what docs must say).** The tilted parameter is not doubly robust in `Q`: `h` is
nonlinear in `Q`, so the remainder contains `(1 - pi)[h(Q_hat) - h(Q) - h'(Q_hat)(Q_hat - Q)]`,
which is quadratic in the outcome-regression error and does not vanish when `g` and `pi` are
correct, plus cross terms in `(Q_hat - Q)(pi_hat - pi)` and `(Q_hat - Q)(g_hat - g)`. Validity
needs the usual product-rate conditions with `Q` consistent. No "outcome model wrong, mechanisms
right" positive is claimed.

**The estimator (TMLE, per gamma, per cross-fitting draw, per target group).** Start from the
draw's targeted regression of that group (`repeat.fluctuations[group].targeted`), its `pi`, and its
bounded `g`, exactly the arrays the current plug-in reads. Fluctuate jointly, one parameter per arm:

- outcome: `logit Q_a(eps) = logit Q_a + eps_a H_Q,a`, weighted logistic loss on rows with
  `A = a, Delta = 1`, `H_Q,a = c_a(W) kappa_a / (g(a | W) pi_a)`, where `c_a` is the target's arm
  weight (1 for arm means, `g(t | W)` times the sign for ATT, and so on);
- mechanism: `logit pi_a(delta) = logit pi_a + delta_a H_pi,a`, weighted logistic loss on rows
  with `A = a`, `H_pi,a = c_a(W) (Q_a - h_a) / g(a | W)`.

Because `kappa`, `h`, and `H_pi` read `Q`, iterate the two until both relative scores meet the
fit's own stopping rule, and record non-convergence as the fit records it. The tilted estimate is
the weighted plug-in of the updated `m_a`; its curve is the influence function above at the
updated nuisances. Follow the fit's own conventions for cross-fitting (pooled or fold-wise, as the
MAR targeting did), observation weights, clusters (the library's cluster variance), the
combination over repeats (the rule `median_estimates` uses), scaling back to outcome units, and
nuisance bounds. At gamma = 0 the MAR targeted regression already solves the outcome score and the
mechanism covariate is zero, so the row must equal the reported estimate and standard error; test
that to floating tolerance.

Status rules stay: a fit whose inference status supplies no inference (selector-path C-TMLE)
publishes the `plugin_` names. Targets with a valid tilted curve publish `std_err`, `ci_lower`,
`ci_upper` off gamma = 0 and admit `tipping_gamma(use_ci=True)`: arm means, linear contrasts
(ATE, ATT, ATC and multi-arm contrasts), `rr`, `or`, natural course, `par`, `paf`. Regime means and
MSM coefficients keep the `plugin_` diagnostic, as today, and the docs say why (their tilted
curves need a further derivation; they are honest as published, so this is not a defect).

**Tests.**

1. Exact-law Gateaux check of every tilted curve above on a discrete law (follow
   `tests/unit/test_influence_gateaux.py`), at gamma in {-1.5, 0.7, 2}, with arm-specific
   directions.
2. Deliberate-mutation controls: dropping the mechanism term, or setting `kappa = 1`, must fail
   the Gateaux test (the witness that both terms are live at gamma != 0).
3. The reviewer's CDR-001 law: the gamma = 2 standard error equals the delta-method 0.017389 to
   a relative 1e-4.
4. gamma = 0 reproduces the reported row for every target and every inference status.
5. Targeting solves the tilted score: after the update, `|P_n D|` is below the stopping
   tolerance, for a flexible and a misspecified initial `Q`.

**Registered study (Python only, cloud, under 24 hours).** Name it
`missingness_tilt_inference`. The group thread drafts the declaration; an Opus (medium) design
review checks it before any run; a Sonnet runner thread runs it. Starting design for that review:

- Law: `W1 ~ N(0, 1)`, `W2 ~ Bernoulli(0.5)`; `g(1 | W)` logistic in both, bounded in about
  [0.15, 0.85]; `pi_a(W)` logistic in `(A, W)` in about [0.5, 0.95]; binary `Y` logistic in
  `(A, W)` with an interaction. Truth `psi_gamma` by deterministic integration over `W` of the
  known `Q_0`, `pi_0`; no estimator code enters it.
- Cells: gamma in {-1, 1, 2} (gamma = 0 is covered by the MAR studies), targets `ey1`, `ate`,
  `att`, `rr`, `ey_obs` or `par`; learners correct parametric and one cheap flexible library;
  n ladder of at least two sizes, primary n >= 1,000.
- Gates: the project's bias, coverage and SE-ratio instruments on the positive cells.
- Controls with distinct seeds and their own cells: the A1-era interval (MAR standard error
  around the tilted plug-in) at gamma = 2 must fail coverage or the SE ratio; the untargeted
  plug-in with a slowly converging flexible `Q` must show the bias the targeting removes.
- Replicates sized by the arm-pooled predictive rule (smallest multiple of 400 with family-wise
  pass probability >= 0.95).

After the run: register the rows in the implementation validation grid, add the method-evidence
page, and update `validation-methods.md`, `results-assessment.md`, `scope-and-refusals.md`, the
module docstring and the vocabulary entry. Rerun the three notebooks' tilt cells.

## Group B: linked MSM projection (CDR-005)

The least-squares target `argmin E[sum_a h (Q_a - m(beta))^2]` is not convex under a logit or log
link, so a converged root need not be the declared argmin, and no multistart can certify the
global minimum in general. Recommended remedy, put to Eric as a decision (card in the planning
thread, 2026-11-10): define a linked projection by the quasi-likelihood of the GLM family whose
canonical link is the declared link. The identity link keeps least squares, which is the
Gaussian case of the same rule.

- logit: `beta_0 = argmin E[ sum_a h(a, V) { log(1 + e^eta) - Q_a eta } ]`, `eta = beta' phi`;
- log: `beta_0 = argmin E[ sum_a h(a, V) { e^eta - Q_a eta } ]`.

Both objectives are convex in `beta` for any real `Q_a`, and strictly convex with a full-rank
design, so the minimiser is unique when it is finite. This is the working-model loss R `ltmle`
uses: `ltmle.R` fits the MSM with `family = quasibinomial()` (verified first-hand in the package
source, lines 706 and 1018). The group thread asks the coordinator for a first-hand reading of
Rosenblum and van der Laan (2010) and Petersen et al. (2014, JCI) by the local research thread
before the docs cite them.

Consequences the implementation carries through:

1. Score `U(beta) = E[sum_a h phi (Q_a - m)]`; Jacobian `M = E[sum_a h m'(eta) phi phi']`
   (`m' = m(1 - m)` for logit, `m` for log). The curvature term disappears.
2. Influence curve `M^{-1}[ sum_a h phi I(A = a)(Y - Q_a) / g(a | W) + sum_a h phi (Q_a - m_a) ]`.
3. The clever covariate is `h phi / g`, free of `beta`, so a linked fit is one fluctuation, as
   the identity link is. Retire `solve_with_projection`'s alternation, the per-round projection
   trace, and the refusal of a one-shot linked fit; update callers, tests and docs in the same
   change (no compatibility code).
4. `solve_projection` becomes Newton (IRLS) with a line search on the convex objective. A
   projection with no finite minimiser (separation) keeps raising `CapabilityError`.
5. Every path that calls `solve_projection` or builds a linked MSM covariate moves together:
   point MSM, stratified MSM, longitudinal pooled MSM, cross-fitted longitudinal MSM, SDR
   transforms, IPSI MSM, the missingness-tilt MSM sweep, and the study oracles in
   `tests/studies/*msm*`.
6. Remainder: with a correct mechanism the estimating equation is linear in `Q`, so the remainder
   is quadratic in the coefficient error (as `msm-projections.md` already says for links).
   Re-derive and keep that statement exact.

Tests: the reviewer's eight-arm law as a regression test (unique minimiser; the returned `beta`
has a quasi-likelihood objective no larger than any of a grid of starts, and differs from the
least-squares stationary point, which is the mutation control showing the loss is live); Gateaux
checks of the new curves under both links with a misspecified working model; saturated reduction
still reproducing arm means through the link.

Studies: grep every registered study declaration and property module for a non-identity link.
The cross-fitted longitudinal MSM study's logit-link calibration phase is known to use one.
Where the working model is misspecified, the truth changes, so regenerate those phases under the
study rules (Opus design review of the unchanged design is quick; Sonnet runner). Identity-link
phases are untouched and are not rerun.

If Eric instead keeps the least-squares target, group B's design becomes: multistart over a
declared grid plus the zero start, compare the least-squares objective across converged roots,
return the best, and refuse when two distinct roots have objectives within tolerance of each
other. The planning thread will rewrite this section if that is the choice.

## Group C: small correctness fixes (CDR-002, CDR-004, CDR-006, CDR-007, Q1)

1. **CDR-002.** At the start of `SuperLearner.fit`, delete every fitted attribute of both
   branches (`one_vs_rest_`, `classes_by_fit_`, `coef_`, `fitted_learners_`, `cv_risk_`,
   `diagnostics_`, and the rest; collect them by the trailing-underscore convention or list them
   explicitly). Tests: multiclass then binary, binary then multiclass, classification then
   regression; each refit equals a fresh fit.
2. **CDR-007.** Add `meta_learner="cc_ls"` (R's `method.CC_LS`): weighted least squares over the
   simplex (nonnegative, summing to one), solved by a convex QP (SLSQP with the equality
   constraint, or an active-set projection), with a tested fallback to the discrete selector.
   `"auto"` picks `"cc_ls"` for regression. `"nnls"` stays as the named R-compatible heuristic.
   `nnloglik`'s failure fallback becomes `cc_ls`. Rewrite the module and class docstrings: the
   oracle property (van der Laan, Polley and Hubbard 2007, Theorem 2) holds for the CV-risk
   minimisers `cc_ls`, `nnloglik` and `discrete`, and not for normalised `nnls`. Tests: the
   reviewer's two-point law gives `cc_ls` weights (0, 1) and CV risk 0.005, and `nnls` still gives
   (1, 0) (mutation control). Then check what the default change moves: grep studies, examples
   and notebooks for a regression `SuperLearner` with the default meta-learner (for example
   `tests/studies/sequential_baselines_properties.py:359`, used by the registered
   `sequential_baselines_study`). A moved registered study is regenerated under the study rules in
   this PR; report the list to the planning thread before any run.
3. **CDR-004.** `DoseResponseResult.estimate` resolves a pair by exact float equality first,
   then by the declared name `pair_name(h, a0)` (unique by the declaration's own check), and
   raises `KeyError` otherwise. No `np.isclose` with default tolerances. Grep for other pair or
   dose lookups with `isclose` and fix them the same way. Test: the reviewer's probe.
4. **CDR-006.** Sort the selected rows by gamma before building any plotted array in the
   missingness plot, keeping estimates and interval ends paired. Audit the other curve plots that
   use `_points` or a guide line (truncation curve and any other sensitivity sweep) and sort them
   by their own x the same way. Test: the reviewer's probe, guide vertices ordered.
5. **Q1.** Correct the `tests/studies/dose_response_law.py` docstring sentence to say the truth
   module uses the shipped `equivalent_kernel` as the target's definition. Do not change any
   study code. Add a unit test that recomputes the committed dose-response truths with an
   independently written local-linear Epanechnikov kernel and compares them to the artifact to
   1e-12.

## Group D: full competing-risk cells (CDR-003)

1. In `HazardState.from_hazards`, give full cells their own logits:
   `eta_j = log(lam_j) - log(sum_l lam_l)` (any common constant works, because a full cell's
   softmax has no reference category), then clip into `bounds` as now. Keep `empty` holds at
   `-inf`. Non-full cells are unchanged. Check how bounded nodes (`node_bounds`) and full cells
   interact and keep that path exact.
2. Grep the longitudinal code for other conversions from hazards to logits with a no-event
   reference (`log(none)`, `1 - lam.sum`), including the hazard network work of X91 part G if it
   has landed, and fix them the same way.
3. Tests, in `tests/unit/test_hazard_full_cells.py`: round trip `from_hazards` -> `hazards` on a
   two- and three-cause full cell with unequal proportions; the reviewer's one-node law under
   `one_step` and `iterative` returns 0.5 per cause and arm and a zero contrast, with the wrong
   constant treatment mechanism; a mutation control showing the old reference-category formula
   fails the round trip.
4. Measure whether any registered competing-risk study draw contains a multi-cause full cell
   (`eliminated_competing_events`, `lmtp_ltmle_competing`, `lmtp_ltmle_competing_crossfit`,
   `point_survival*`, `survtmle`, `survival_*` and any other with more than one cause): count the
   cells on the declared laws with a cheap instrumented pass, not a rerun. If none, say so in the
   PR. If some, report to the planning thread; those studies are regenerated under the study rules.
5. Update the full-cell paragraph of `longitudinal-tmle.md` (about lines 1224-1242).

## Closing the review

Each merged PR updates its triage row's "fixed by" column through a plans PR. The review closes
when every row names a merged PR.
