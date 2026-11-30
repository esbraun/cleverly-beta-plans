# Fix-18 ratio-fix plan: a one-step variance and a screened density-linked ratio member

Rev 3, 2026-11-29. Planning only, written under the project's Fable exception. The Fix-18 thread
("Diagnose Fix-18 variance defect") reviews it on Opus, then implements it and runs its studies.
Code base: cleverly-tmle `claude/fix18-lawh` at `19a0852` (the logger fix), on
`claude/fix18-default` `b28b848`. Review of rev 1: `ratio-fix-plan-review.md`; what rev 2 did with each finding:
`ratio-fix-plan-remediation.md`. Re-review of rev 2: `ratio-fix-plan-rereview.md`; rev 3 applies
every finding in it, and the table at the end of `ratio-fix-plan-remediation.md` maps each one.

It stands beside `default-change-plan.md`. Law H, its readings and its margins
(`lawh-study.md`) are unchanged.

## Policy of 2026-11-30: the library does not track nuisance estimators

Eric (2026-11-30): "we just dont want to have the library track nuisance estimators- its not a
library functionality. only fundamental parts of estimators or estimators that dont accept
arbitrary nuisances should be tracked". This overrides the sections below wherever they differ.

- **Kept, an estimator part.** Part A. The stacked observed and policy rows and the
  unit-grouped inner folds are part of the classifier ratio construction, so the route's refusal
  of an ungrouped Super Learner and its warning for ungrouped inner cross-validation ship, with
  their fast tests (cleverly-tmle `claude/fix18-lawh`).
- **Kept, untracked.** b28b848's default library: the dose second-order candidates and the
  unit-grouped lasso. It is a learner choice, so it ships as the default with unit tests of its
  code. No registered study gates it, no support row names it, and no doc cites a study as
  validating it.
- **Dropped.** S3 and the law H study as a gate on the library. The re-run pilot is stopped and
  its partial lines stay as recorded. The waiver card is moot. `default-change-plan.md`'s law H
  section and its `mtp-density-tails` regeneration are dropped too: the regeneration existed
  only to measure the new default.
- **Registered studies stay put.** A registered study that fits the classifier route with the
  default learner declares the pre-change library explicitly, a result-neutral edit, so the
  default change moves no committed row and nothing is regenerated.
- **Already shelved or stopped.** Part B, the one-step variance (Eric, 2026-11-29), and part C,
  the density-linked member (its pilot stopped it). Both stay recorded in `s1/`.
- **Eric, 2026-11-30 ("Apply to both").** Law H claim 1, "the shipped curve gates the
  library", is dropped: the default ratio stack can still be improved, but nothing gates or labels
  it. The classifier route's scale-policy shortfall (SE ratio 0.955 to 0.972 at n = 2,000) is
  recorded as a limit of the route in `mtp-density-tails.md` and `longitudinal-tmle.md`. Claim 2,
  the one-step variance, keeps its gate if part B is ever taken up again.
- **Docs.** The law H paragraphs of `mtp-density-tails.md` and `longitudinal-tmle.md` (#903,
  #907) read a learner's accuracy as evidence about the default. They are cut back to the
  route's construction and its guard, in the same cleverly-tmle PR.

## Summary

1. **The law H pilots did not measure the shipped route** (part A, section 1). The logger is
   fixed on the branch. Every H1, H2 and H4 number read so far is void, including the old
   default's. What either default does on law H with grouped folds is known only from four H2
   fits.
2. **No learner screened so far gets the ratio right on heavy-tailed laws.** On the stand-in
   laws the b28b848 ensemble's relative ratio error, E_n[(r̂ − r)²] / E_n[r²], is 0.25 on K and
   0.11 on J at n = 8,000, and a density-linked member lowers it by 4 to 8% (section 2). Law H's
   reading 3 needs the plug-in curve within 0.05 of the oracle's. This plan does not expect any
   library change in it to pass that reading, and says so before any run.
3. **What the plan proposes.**
   - **Part B, the lead.** A one-step variance: the shipped curve plus a correction that removes
     the term first order in the ratio's error. It is a finite-sample bias reduction with the
     same asymptotic conditions as the shipped curve, it stays biased low by the ratio's
     weighted squared error, and it is proposed as an option recorded beside the default, not
     as the default.
   - **Part C, screened before it is built.** A density-linked member of the ratio library. It
     enters only as one more ensemble candidate, and is implemented in the library only if a
     ratio-only screen shows a declared gain in ratio error.
4. **Law H keeps two separate claims** (section 6, S3). The library is gated by law H's readings
   exactly as written, on the shipped curve. The one-step variance is gated only on its own
   interval. The variance change cannot pass the ratio's detector.
5. **Three questions for Eric** are in section 9. The first two shape what runs.

## 0. Sources

| source | locator | status | what it gives |
| --- | --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | Equation (3); Section 5.4; Theorem 3 | read by the row | the ratio of a piecewise smooth invertible policy; stacked classification; the product-rate condition |
| Hines and Miles, arXiv:2510.16127v2 | Sections 2.2 to 2.5, Table 1 | read by the row's research memo | log loss weights a ratio error by 1/(r(1 + r)) |
| cleverly-tmle `docs/technical-reference/longitudinal-tmle.md` | "`variance="policy_weighted"`" | read at `161647e` | the change-of-measure identity and the recursion for S_t that part B reuses |
| Robins, Li, Tchetgen Tchetgen and van der Vaart (2008); Rotnitzky et al. (mixed bias); Chernozhukov, Cinelli et al. (the ν² score) | `sources-ratio-fix.md` (plans #1053) | read by the local research thread | part B is the one-step EIF estimator of E[r²S]; with S = 1 it is the published ν² score; Robins et al. give the E[b²] analogue and its remainder. No source covers the weighted form with an estimated S, which stays **[derivation]**. Tran et al. is not a source for the correction. |
| Stone (1994), Theorem 2.2 and Corollary 2.1 | `sources-ratio-fix.md` (plans #1053) | read by the local research thread | log-spline rates need an unpenalized MLE with knot counts growing in the dose and every history column, density bounded below on a compact box. Part C (fixed knots and z(h), ridge, CV λ, quantile knots) is **not covered** by it. |

No claim below cites an unread source. **[derivation]** marks this plan's own algebra, which the
review checked for a single level and which `stage6/so_contrast_check.py` checks for contrasts.
**[probe]** marks the exploratory runs of `stage6/`, which decide nothing. Their per-draw
summaries are in `stage6/perdraw.csv` (written by `perdraw.py` from held-out predictions that
are not committed), with `members.log`, `final.log`, `calibration_and_selection.log` and
`logit_scale.log`.

## 1. Part A: the law H harness hid the unit groups

**The defect.** At `161647e`, `ensemble_log` in `tests/studies/mtp_ratio_second_order_run.py`
replaced `SuperLearner.fit` with `logged(self, X, y, *args, **kwargs)`. The route offers unit
groups only to a learner whose `fit` names `groups`
(`src/cleverly/learners/_fitting.py:216-235`), so inside the logger the Super Learner's inner
folds split a unit's observed and policy rows, and `UnitGroupedLogisticCV` received no groups.

**Evidence.** `accepts_groups` on the route's resolved learner is `True` outside the logger and
`False` inside it. In `lawh/remedy-pilot/H2_n*.jsonl`, boosting and the forest get zero weight in
all 1,000 logged node-2 ensembles, with cross-validated risks above the lasso's by 0.03 at
n = 8,000. Four H2 fits at n = 8,000 on pilot replicates 0 to 3 with a logger that keeps
`groups` (`stage6/h/`):

| replicate | scale curve / var(D0): pilot H2 | grouped H2 | oracle H3 | ratio MSE: pilot | grouped |
| --- | --- | --- | --- | --- | --- |
| 0 | 0.628 | 0.685 | 0.876 | 0.247 | 0.153 |
| 1 | 0.513 | 0.580 | 1.063 | 0.307 | 0.191 |
| 2 | 0.581 | 0.646 | 0.995 | 0.253 | 0.146 |
| 3 | 0.610 | 0.707 | 0.946 | 0.234 | 0.123 |

**What is void.** Every H1, H2 and H4 number of `lawh/pilot` and `lawh/remedy-pilot`, the sizing
and the "sees the defect" decision read from them, and the pre-freeze probes behind the
re-scope of reading 3 to 8,000 (the re-scope is Eric's and stays until he changes it). That
includes the old default's SE ratio and coverage on law H: nothing in this plan leans on them.
The oracle arms H3 and H5 fit no Super Learner and stand.

**What is likely still true.** On the four grouped fits the per-draw gap between H2's scale
curve and the oracle's is 0.19 to 0.48. The declared margin is 0.05 on medians.

**Done on the branch** (`39d4dfe`, `19a0852`): the logger keeps the signature and
`check_ensembles` refuses an ungrouped node-2 ensemble.

**Still to do.**

1. `SuperLearner` records `diagnostics_.grouped`: whether its inner folds kept every group
   whole. `classifier_ratio` asserts it after a fit of a learner that is, or wraps, a
   `SuperLearner`, and raises a `DataError` otherwise. A name check alone would pass a `fit`
   that names `groups` and drops them.
2. The harness checks that the codes pair the stacked copies (as many distinct codes as units),
   so `np.arange(2n)` is refused.
3. A fast route-level test: a small H2 fit through `classifier_ratio` logs only grouped
   ensembles. Mutations: the `*args, **kwargs` wrapper; codes of `np.arange(2n)`.
4. A warning when a user's classifier has inner cross-validation and no `groups`
   (`LogisticRegressionCV`, `GridSearchCV`, `CalibratedClassifierCV`), since its folds split a
   unit's copies.

## 2. What the probes show [probe]

`stage6/probe.py` fits only the node-2 ratio with the route's step columns, five unit folds, and
log-loss weights on the simplex. Laws, none of them law H or a normal mixture: P (lognormal), B
(scaled beta), G (gamma), and K, J and L, one family (a lognormal plus left-skewed Gumbel
mixture, truncated to [0, 6]) at three settings. The policy is `scale` (× 1.25, held past 5.5).
Counts are 3 to 8 draws per cell.

Relative MSE is E_n[(r̂ − r)²] / E_n[r²]. Q is E_n[r̂²] / E_n[r²]. The one-step Q is section 3's
estimator with S ≡ 1. All are medians over draws.

| law, n | arm | relative MSE | plug-in Q | one-step Q (10th percentile) |
| --- | --- | --- | --- | --- |
| K, 8,000 | b28b848 stack | 0.247 | 0.62 | 0.86 (0.49) |
| K, 8,000 | stack + sieve, 7 knots | 0.237 | 0.65 | 0.88 (0.50) |
| K, 8,000 | sieve alone, 7 / 10 knots | 0.397 / 0.514 | 0.80 / 1.00 | 0.82 / 0.77 |
| J, 8,000 | b28b848 stack | 0.112 | 0.87 | 0.95 (0.81) |
| J, 8,000 | stack + sieve | 0.103 | 0.89 | 0.98 (0.83) |
| J, 8,000 | sieve alone | 0.125 | 0.93 | 0.97 (0.83) |
| J, 2,000 | b28b848 stack / + sieve | 0.136 / 0.128 | 0.83 / 0.82 | 0.85 / 0.87 |
| L, 8,000 | b28b848 stack / + sieve | 0.029 / 0.027 | 0.95 / 0.95 | 0.95 / 0.95 |

Readings:

1. **Heavy-tailed ratios are the hard case.** On K and J the stack's relative MSE is 0.25 and
   0.11 and its plug-in Q is 0.62 and 0.87. On G, L and P every stack's Q is within 6% of 1; on
   B it is 0.93 at 8,000 and 0.88 on the one draw at 2,000 (`members.log`).
2. **The plug-in curve is first order in the ratio error [derivation].**
   E[r̂²S] − E[r²S] = 2E[r(r̂ − r)S] + E[(r̂ − r)²S]. The one-step form removes the first term.
   What is left is the weighted squared error, so its expected shortfall is the relative MSE:
   about 0.25 on K and 0.11 on J. It recovers most of the plug-in's gap but does not reach 1.
3. **A plug-in Q near 1 does not mean a good ratio.** The 10-knot sieve alone reads Q = 1.00 on
   K with twice the stack's relative MSE, because overshoot in one region cancels shrinkage in
   another. Rev 1 would have selected it. Every reading below is on ratio error.
4. **The density sieve helps a little as a member and hurts alone.** As one more candidate it
   lowers relative MSE by 4% (K), 8% (J) and 7% (L). Alone its error is above the stack's on K
   and J.
5. **Not carried forward.** Boosting with iterations chosen on grouped folds (ratio MSE 2 to 7%
   lower on B and P, no better on K and J); isotonic calibration of the pooled score (odds of
   199 in the top block on J, `calibration_and_selection.log`); combining on the logit scale
   (Q moves by at most 0.01, `logit_scale.log`); fitting the sieve by the stacked log loss
   (overshoots on K, `members.log`).

## 3. Part B: a one-step variance

**Estimand and estimator are unchanged.** Part B changes only a variance the fit can report.

**The functional.** At the moving node k let r_j be plan j's ratio, e_j its residual in the
efficient influence curve, and T_jl = e_j e_l plus the carried terms of the shipped recursion
(the products of later nodes' residuals; later ratios are identically 1). Write
S_jl(a, h) = E[T_jl | A_k = a, H_k = h], the recursion's S_k. The node's block of the
covariance of the levels is

    θ_jl = E[ r_j(A, H) r_l(A, H) S_jl(A, H) ].

**One-step estimator [derivation].** With A^{d_j} plan j's policy dose, the change of measure
gives E[r_j(A, H) φ(A, H)] = E[φ(A^{d_j}, H)] for integrable φ. For fitted r̂ and Ŝ held fixed,

    θ̂_jl = P_n[ r̂_j r̂_l T_jl ]
           + { P_n[ (r̂_l Ŝ_jl)(A^{d_j}, H) ] − P_n[ r̂_j r̂_l Ŝ_jl ] }
           + { P_n[ (r̂_j Ŝ_jl)(A^{d_l}, H) ] − P_n[ r̂_j r̂_l Ŝ_jl ] }.

Its mean is E[r̂_j r̂_l S] + E[r_j r̂_l Ŝ] + E[r_l r̂_j Ŝ] − 2E[r̂_j r̂_l Ŝ]. Using
r_j r_l − r̂_j r̂_l = (r_j − r̂_j)(r_l − r̂_l) + r̂_l(r_j − r̂_j) + r̂_j(r_l − r̂_l),

    θ_jl − E θ̂_jl = E[(r_j − r̂_j)(r_l − r̂_l) S_jl]
                    + E[r̂_l (r_j − r̂_j)(S_jl − Ŝ_jl)] + E[r̂_j (r_l − r̂_l)(S_jl − Ŝ_jl)].

T is built from residuals of the cross-fitted Q̂, so E[T_jl | A, H] = S_jl + (Q − Q̂)_j(Q − Q̂)_l
(the cross term vanishes only because Q̂ is fitted on other units; at node k, Q − Q̂ is Q̂_k's
error against the regression of the estimated pseudo-outcome, and the same holds for the carried
terms). The plug-in term P_n[r̂_j r̂_l T_jl] therefore carries one more second-order term; the
brackets use Ŝ, which absorbs the same product through the (S − Ŝ) term at higher order. The
term is −E[r̂_j r̂_l (Q − Q̂)_j (Q − Q̂)_l]
(for a level, −E[r̂²(Q − Q̂)²]; `sources-ratio-fix.md`). It vanishes when Q̂ = Q, so S2's 4a
arms with the correct outcome regression cannot see it; 4c with registered outcome learners
can, and test 2 adds a Q̂ ≠ Q case with that term in the analytic remainder.

Every term is a product of two errors. For j = l this is the single-level form the review
verified. Each bracket needs plan l's fitted ratio at plan j's policy dose, with plan l's step
columns evaluated at that dose, and the reverse. A plan whose ratio is known to be 1 (`natural`)
has r̂ = 1 exactly and its bracket is identically zero.

**The variance.** Σ̂_os is the shipped covariance of the levels with the moving node's block
replaced by θ̂. A linear functional λ reads λᵀ Σ̂_os λ, so contrasts and joint covariance are
defined. For a contrast of plan j with `natural`, the total correction is
2{P_n[φ(A^{d_j}, H)] − P_n[r̂_j φ]} with φ = r̂_j Ŝ_jj − Ŝ_jn. It is not φ = r̂_j Ŝ_c on the
contrast's own residual, which drops the cross term.

**Check.** `stage6/so_contrast_check.py` (4·10⁶ draws, bounded ratios, three plans with
plan-specific correlated residuals, r̂ = r^0.8, Ŝ = S and Ŝ = 0.5 S). For a level, two contrasts
with `natural` and a contrast of two moving plans, truth minus one-step equals the analytic
remainder to within about one Monte Carlo SE (gaps 0.0002 to 0.0016 over seeds 7 and 11; for
example +0.0211 against +0.0221), while the plug-in is 13 to 17% low. The gap is noise, not a
tolerance, so the fast test uses a computed SE.

**What it is and is not.**

- It is the one-step (von Mises) estimator of a quadratic functional of the ratio, with S a
  nuisance. It removes the term first order in the ratio error.
- With Ŝ near S the remaining bias is −E[(r − r̂)²S] on a level: **biased low, not
  conservative**.
- It is consistent under the same conditions as the shipped curve. It does not give an
  asymptotically valid interval where the shipped curve has none, and no doc may say so.
- Where the ratio does not converge, neither variance estimates the estimator's own spread,
  which is then not var(D0). With a correct low-dimensional outcome model the estimator can
  spread below the nonparametric bound, and a variance that tracks var(D0) then over-covers.
  Whether that happens on law H with grouped folds is not measured.
- θ̂ needs E[r⁴S²] finite to be √n-stable. A scale policy on an unbounded normal dose fails
  that; bounded doses pass, but per-draw values still range widely.

**Ŝ.** The shipped policy-weighted recursion's learner: a boosted-tree regression of depth 5 of
T_jl on (A_k, H_k), here fitted on each outer fold's training units and predicted on the held-out
units at the observed dose and at each plan's policy dose. Ŝ_jj is floored at zero. The
residuals that train fold f's Ŝ come from cross-fitted Q and r, some of which were fitted on
fold f's units; that departs from "held fixed" at second order and is measured in S2.

**Scope, with refusals.**

- Requires `cross_fit=True`; without it the option is refused, since in-sample residuals
  shrink T and push the variance low.
- Offered for plans that move **one** continuous-dose node, and on the point-treatment
  classifier route. A fit with a plan that moves two or more nodes refuses the option: the
  product of cumulative ratios needs cross terms between nodes that are not derived here.
- Refused when the moving dose sits on a coarse lattice: when the modal spacing between
  distinct off-atom dose values is at least a quarter of the median |d(a) − a| over moved rows,
  the intervened law may be singular to the observed one, the ratio and the change of measure
  do not exist, and the option is refused with that reason. A finer grid (a dose recorded to
  0.01 on [0, 6]) is treated as continuous. The default classifier route on the same data
  warns with the same reason text and is not refused, since refusing it would move every
  registered study.
- A non-positive λᵀ Σ̂_os λ reports the shipped variance with a warning, and
  `variance_source` records it. Studies record the fallback rate and stop above 1%. It is not
  combined with the shipped curve by a maximum, as `policy_weighted` is: a maximum would hide a
  ratio that overshoots.
- Name: `variance="one_step"`, `variance_source = "one_step"`. `policy_weighted` is unchanged.
- **Not the default in this row** (section 9, question 1). The default path and every
  registered study are untouched. Making it a default later would move every classifier-route
  study with a single continuous moving node (`git grep 'ratio="classifier"' tests/studies`),
  and those rows must be listed and costed before that question is asked.

## 4. Part C: a density-linked member, screened before it is built

**Idea.** The ratio of a deterministic piecewise smooth invertible policy is a functional of one
conditional density (Equation (3)):

    r(a, h) = Σ_p s_p(a, h) g(b_p(a, h) | h) |b_p′(a, h)| / g(a | h) + Σ_q t_q(a, h),

with b_p the inverse of smooth piece p and s_p, t_q the step indicators the route builds
(`src/cleverly/interventions/policy.py:1561`). The held pieces contribute exactly 1, the
normalizing constant cancels, and one density serves every plan at the node.

**The working model.** log g(a | h) = c(h) + b(a)ᵀ Θ z(h), fitted by penalized conditional
likelihood on the observed rows, the penalty chosen on unit-grouped folds. b(a) is a cubic
B-spline basis with linear extension beyond the 1% and 99% quantiles plus the centred dose and
its square. Two settings go to the screen:

- *fixed*: 7 dose knots; z(h) = (1, h, squares of the non-binary columns);
- *growing*: ⌈n^{1/5}⌉ + 4 dose knots; z(h) = (1, additive cubic splines of each non-binary
  column with ⌈n^{1/5}⌉ knots, binary columns).

**What is claimed.** Nothing about consistency across laws. Stone (1994, Theorem 2.2) covers
an unpenalized log-spline MLE whose knots grow in the dose and in every history column; this
member fixes its knots and z(h) and adds ridge, a CV λ and data-quantile knots, so no theorem
covers it and none is cited for it. Neither setting has interactions
between history columns, and the *fixed* setting does not grow in h at all, so a
heteroscedastic normal with a log-linear SD is already outside it. The member is a working
model whose tails are parametric (linear spline extension plus a quadratic), which is where a
scale policy's large ratios live. It enters **only as one more candidate** of the Super
Learner, so the oracle inequality covers the ensemble and a law outside the model costs
nothing asymptotically. Rev 1's arm that replaced the ensemble with the member is withdrawn.

**Linear-remainder check.** Not of that form: the ratio is a nuisance fitted on (a, h), nothing
conditions on an estimated index, and the documented non-claim is unchanged.

**Built only if S1 says so.** S1 uses the probe's own implementation (`stage6/dens.py`), fitted
outside the package. Only on S1's go does the member enter the library:

- `DoseDensitySieve` in `cleverly.learners.library`, added by `ratio_library` for one
  continuous dose column with no declared atom, a deterministic policy whose smooth pieces give
  an inverse and a slope, and a dose that passes section 3's lattice check. Otherwise the
  library is b28b848's.
- `classifier_ratio` gains `links=` beside `steps=`, giving each smooth piece's inverse dose
  and log absolute slope to a member that sets `policy_links = "read"`. Every other member
  reads today's design (test: held-out predictions unchanged to 1e-12).
- A pre-image outside the declared or quadrature support contributes zero, as the step columns
  already say.
- Cost stop: a fit of the new default at n = 8,000 on the matched law costs at most 1.5 times
  b28b848's CPU, measured in a smoke before S2. Above that the member does not ship.

## 5. Tests (fast tier)

1. Part A's remaining tests (section 1).
2. **One-step variance, exact law.** A shift policy on a truncated normal dose, analytic r,
   r̂ = r^0.8 renormalized, Ŝ = 0.5 S, so both remainder terms are nonzero, and a second case
   with Q̂ = Q + 0.3·A, an error that depends on the dose, so the outcome-error term is nonzero
   too. Assert
   |θ − θ̂ − remainder| ≤ 4 × the computed Monte Carlo SE of θ̂, for a level, a contrast with
   `natural` and a contrast of two moving plans, on a shift and on a `scale` plan. Mutations, each failing: one bracket in place
   of two; the single-level bracket reused on a two-plan contrast; r̂ in place of r̂_j r̂_l in the
   subtracted mean; the policy-dose mean taken at the observed dose; the carried term dropped.
   Each mutation moves θ̂ by more than 10 SE. With r̂ = r and Ŝ = 0.5 S the brackets are
   within 4 SE of zero.
3. **Carried term.** Two nodes, the moving node first and a nonzero residual variance at the
   second: θ̂ matches the analytic value only with the carried term.
4. **Scope.** A plan moving two nodes, and a lattice dose, are refused with their reason texts;
   a single-moving-node cross-fitted fit reports both variances and `variance_source`.
5. **Member (only if built).** Equation (3) wiring with an oracle log density, including the
   held band and the band past the cap; mutations dropping the slope and the held indicator.
   Recovery on an in-model law. An **out-of-span witness**, fitting the member alone (no
   Super Learner, with λ and the basis fixed so it fits the fast tier) against an analytic ratio on a law whose dose-by-history interaction is
   outside the model: its error at n = 32,000 is at least 0.5 × its error at 2,000. S1's law O
   is the fit-level witness.

Each tolerance is measured on two seeds and two scikit-learn versions with at least twice the
observed headroom.

## 6. Studies, declared before any run

Each study has its Opus design review before it runs. Margins are fixed here; a margin change
returns to Eric.

### S1. Ratio-only screen (no law H)

- **Purpose.** Decide whether part C is built, and whether part B is worth fit-level studies.
- **Laws.** M (matched continuous law), P, B, G, K, J, L as in `stage6/probe.py`, and O, a new
  out-of-span law: a normal dose truncated to [0, 6] like K, J and L, whose mean reads the
  product of two history columns and whose log SD reads the sine of a third. Truncation keeps
  E[r⁴S²] finite under × 1.25, which an unbounded normal dose does not (E[r^k] is finite only for
  k < 2.78). The driver calls the shipped `SuperLearner` with unit
  groups.
- **A synthetic residual variance.** Each law carries S(a, h) = 0.1 + 0.15 expit(a − 3 + w),
  with w the first history column, and T = S χ²₁ drawn per row. Ŝ is section 3's learner.
- **Arms.** A0 b28b848's library; A1 and A2 with the *fixed* and *growing* member. Controls:
  the oracle ratio; r^0.8; r^1.2 (each renormalized); and a positive control
  r̂_A0 + ½(r − r̂_A0), whose relative-MSE ratio to A0 is 0.25 on every draw.
- **Two seed blocks.** *Selection*: replicates 1,000 to 1,023 per law and size, used only to
  choose between A1 and A2. *Confirmation*: replicates from 2,000, where the go rules are read
  on the chosen arm. R on the confirmation block is a floor of 40, and 80 on K. `perdraw.csv`
  has 3 to 8 draws a cell, no M, P, B, G or O rows and only S ≡ 1, so the design review sizes R
  from the cost smoke's draws on the synthetic S: an arm that truly meets a rule passes it with
  probability at least 0.90, and R never falls below the floor.
- **Readings**, per law and size, paired by draw with A0:
  - primary: the S-weighted relative MSE, E_n[(r̂ − r)²S] / E_n[r²S];
  - the same in the top 5% of true ratios;
  - the one-step Q, read against the oracle arm's own median, with its 10th percentile;
  - the fallback rate.
- **Selection rule.** The setting with the smaller sum over K, J and L at 8,000 of the median
  paired ratio of relative MSE to A0's, among settings whose median ratio is at most 1.10 on
  every law and size. If neither qualifies, part C stops.
- **Go for part C** (confirmation block). The median paired ratio of relative MSE to A0's is at
  most 0.75 on K and on J at 8,000, and at most 1.10 on every law and size. The 0.75 is a screen
  margin chosen so a gain is unmistakable at this R; it does not claim that a 25% gain passes
  law H's reading 3, which only S3 measures.
- **Go for part B** (confirmation block, on A0, or on the chosen arm if part C passes). On K and
  on J at 8,000 the median one-step Q is within 0.10 of the oracle arm's median and closer to
  it than the plug-in Q; on every other law and size it is no further from the oracle's than
  the plug-in by more than 0.02; the fallback rate is at most 1%. The 0.10 is a screen margin;
  S3's margins bind.
- **Controls.** The oracle arm's one-step Q has a mean over draws within Monte Carlo error of
  1, and its relative MSE is zero; its median stays the reference for the readings. r^0.8 must
  read a plug-in Q below the oracle's by more than 0.10 and a one-step Q closer. r^1.2 must
  fail part C's go. The positive control must pass part C's go. A failed control stops S1
  before any arm is read.
- **Cost.** The probe's sieve costs 150 to 535 CPU-s per draw at 8,000. A smoke of two draws
  per law and size prices the screen first; above 40 CPU-h the *growing* setting is dropped
  and the selection block with it. Two cloud runners.
- **Expected outcome [probe].** Part C's go probably fails: the probe's gains are 4 to 8%
  against a required 25%. Part B's go is likely on J (0.95 to 0.98) and uncertain on K (0.86).

### S2. Fit-level study on the matched law (part B, and part C if built)

- **Purpose.** Measure the one-step variance on real LTMLE fits, with correct and with learned
  outcome regressions, where Stage 4 gives a reference.
- **Arms.** Stage 4's 4a (n = 8,000), 4b (2,000) and 4c (2,000, registered outcome learners)
  with their oracle arms 4e, 4g and Stage 1b's, all refitted on the **same 400 seeds each**, at
  the branch's library, recording both variances. The determinism control is an A/B replay in
  one environment: b28b848 and the branch run side by side on the same seeds, and the shipped
  estimates and standard errors must agree with `--rtol 0` when part C was not built (the
  branch then differs only by the option). S2's readings pair with that base run. Drift
  against the committed 4a to 4c rows is reported, not gated, since library versions float.
- **Readings for the library** (only if part C is built): Stage 4's checks 1 to 4 and 6 as
  written, on the shipped curve.
- **Readings for the one-step variance**, per arm, on `scale at 2`, and on `up` in 4c:
  1. the SE ratio's 99% bootstrap interval holds 1;
  2. the median of the one-step curve over var(D0) is within 0.05 of the oracle arm's own
     one-step median;
  3. coverage with its 99% binomial interval, reported;
  4. the fallback rate is at most 1%.
  An SE ratio whose interval lies above 1 fails reading 1 like one that lies below.
  `covariance()` under the option checks that Σ̂_os is positive semidefinite and refuses with
  reason text when it is not; S2 records that rate beside the fallback rate.
- **Pass probability.** Stage 4's SE-ratio precision at R = 400 is 0.03, so a truly calibrated
  arm passes reading 1 with probability 0.99; the design review computes reading 2's from the
  first 50 draws' paired spread before the rest run.
- **Decision for the option.** It ships in this row only if readings 1, 2 and 4 pass on every
  arm. It is then labelled `experimental` on this route unless S3's claim 2 also gates and
  passes. If S3's full run does not happen, it stays `experimental` and the docs name S2 as its
  only evidence. A failure in S2 means the option is not shipped in this row, and part B's code
  leaves the branch.
- **Cost.** About 44 CPU-h with the oracle arms refitted (4a 148 s, 4b 41 s, 4c 67 s per fit,
  plus the variance regressions); the A/B base run adds about 30 CPU-h. When the branch
  library is b28b848's, the option's run records both variances and the `--rtol 0` check still
  needs a separate b28b848 run of at least the invariant's 20-replicate replay.
  Two cloud runners.

### S3. Law H on the fixed harness

- **Freeze first.** The library, the option and the reader are committed and reviewed before
  the first fit.
- **Pilot arms.** H1 (old default), H2 and H4 (the branch's library), 50 draws each at 2,000
  and 8,000 on pilot replicates 50 to 99, which no fit has read; H3 and H5 on the same
  replicates. **To do before S3:** record in `lawh-study.md` that replicates 0 to 3 were read
  under the grouped harness (`stage6/h`).
- **Claim 1, the library.** Readings 1 to 5 of `lawh-study.md` and its pilot and stop rules,
  exactly as written, on the shipped curve, with the full run sized by rev 7's remedy-noise rule
  (Eric's choice, "Size from an H2/H4 pilot") on these pilot draws. The one-step variance plays no part in
  them.
- **Claim 2, the interval option.** At 8,000 on H2 and H4, for `scale` and `up`: the one-step
  SE ratio's 99% bootstrap interval holds 1, and coverage is reported with its 99% binomial
  interval. An interval above 1 is a failure of the label "calibrated", not a pass. At pilot
  size this is reported; it gates at the full run's R. If the full run does not happen, claim 2
  never gates and the option keeps S2's label (`experimental`).
- **Cost.** About 15 CPU-h for the pilot. The full run and the `mtp-density-tails`
  regeneration follow `default-change-plan.md` only if the pilot does not stop.
- **Expected outcome.** Claim 1's reading 3 probably fails for b28b848 (section 1's four fits),
  and for part C if it is built. Whether S3 runs at all in that case is question 2.

## 7. Plots, assessment and docs

No estimator, target or result class is added. `variance="one_step"` is a new value of an
existing option: the capability sweep gains the kind; `covariance()` reads Σ̂_os;
`simultaneous_bands()` is refused under it with its own text until a study measures bands;
plots and refutations read the reported standard error and are unchanged.

Docs: `longitudinal-tmle.md` (the option beside `policy_weighted`, with the derivation, the
sentence "removes the term first order in the ratio error; the remaining bias is
−E[(r − r̂)²S]; asymptotic validity needs the same conditions as the shipped curve; not
conservative", the one-node scope and the lattice refusal), `scope-and-refusals.md`,
`policies.md`, `nuisance-learners.md` (the grouped-folds guard and warning; the member only if
built), the study pages, the `classifier_ratio`, `ratio_library` and `SuperLearner`
docstrings, release notes, and `tests/docs_map.py` for any new module.

## 8. Order of work

1. Part A's remaining items; implementation review.
2. Re-review of this plan; remediation.
3. S1: driver, design review, smoke for cost, run, reading.
4. Eric's answers to questions 1 and 2.
5. Part B in the library with section 5's tests (and part C if S1 passed it); implementation
   review.
6. S2, then S3 if question 2 says so, each after its design review.
7. Docs and the cleverly-tmle PR.

## 9. Open questions for Eric, with recommendations

1. **Is the one-step variance an option or the default?** Recommended: an option, recorded
   beside the default in every study fit. Its theory is a bias reduction, not a new validity
   result; it stays biased low by the ratio's squared error; no committed evidence measures its
   coverage with learned outcome regressions; and as a default it would move many registered
   studies. Revisit only after S2 and S3 show its SE ratio and coverage pass with learned
   outcome regressions and the moved studies are listed and costed.
2. **If S1 stops part C, what happens to the default change and law H?** No library in this
   plan is then expected to pass law H's reading 3. A pilot can size the full run and can stop
   it; it cannot answer a gated reading. The choices:
   (a) two steps. First run S3's pilot on the fixed harness (H1 to H5, replicates 50 to 99,
   about 15 CPU-h) to replace the void numbers, re-read whether the readings see the defect,
   and size the full run. Then put an explicit waiver card to Eric: ship b28b848 with reading 3
   (and 4 if it fails) waived for a stated reason, still gated on readings 1, 2 and 5 at the
   sized R; or stop the default change.
   (b) stop the default change now, without the pilot.
   Recommended: (a). b28b848 fixes the matched law at 8,000, the only law where a narrow
   interval is measured, and any decision on law H should rest on valid numbers, which do not
   exist yet. The waiver, if it comes, is Eric's and is asked separately with the pilot's
   numbers in hand.
3. **Do you accept the two-claim gating of S3** (the shipped curve gates the library; the
   one-step variance gates only its own interval, and S2's decision rule sets its label when
   S3's full run does not happen)? Recommended: yes. It is what keeps the variance option from
   passing the ratio's detector.

## Not in scope

- A one-step variance for plans that move several nodes, and any change to the default
  variance.
- A structured density route. It would need a conditional log-density sieve with a growing
  history basis and a theory plan written before any study.
- Law H's margins, the 2,000 re-scope, and `variance="policy_weighted"` as shipped.
