# Fix-18 ratio-fix plan: a second-order curve and a density-linked ratio member

Rev 1, 2026-11-29. Planning only, written under the project's Fable exception after three
Fix-18 fixes failed (dose second-order candidates on law H, a CV-penalized second-order
candidate, Riesz-loss weights with isotonic calibration). The Fix-18 thread ("Diagnose Fix-18
variance defect") reviews it on Opus, then implements it and runs its studies. Code base:
cleverly-tmle `claude/fix18-lawh` at `161647e` (on `claude/fix18-default` `b28b848`).

It stands beside `default-change-plan.md` and replaces only that plan's learner
("The change") and its order of work from step 4 on. Law H, its readings and its margins
(`lawh-study.md`) are unchanged.

## Summary

1. **The law H pilots did not measure the shipped route.** The study's ensemble logger hides the
   unit groups from the Super Learner, so every H1, H2 and H4 fit ran with inner folds that
   split a unit's two stacked copies. Section 1 has the proof and the fix. With grouped folds
   the b28b848 default does better on law H but still falls well short of the oracle (four
   fits, section 1).
2. **A better ratio learner alone does not close the gap.** The fitted curve's error is first
   order in the ratio's error, and the ensemble's log-loss weights dilute any member that gets
   the large ratios right. On four stand-in laws no learner tried brings the ensemble's
   second moment near the truth when ratios are heavy tailed (section 2).
3. **The plan has three parts**, in order of measured effect:
   - **A.** Fix the harness and add a route guard so hidden groups cannot recur.
   - **B.** A second-order curve: the influence-curve variance plus twice a balance term that
     removes the first-order error in the ratio. The point estimate is unchanged.
   - **C.** A density-linked member of the ratio library: one conditional log-density sieve per
     node, fitted by penalized likelihood, with the ratio taken from the policy's own change
     of variables (Equation (3) of Díaz et al. 2023).
4. **Studies are declared before any run** (section 6): a ratio-only screen on laws other than
   law H, a fit-level pilot on the matched law, then law H's pilot on the fixed harness. Each
   has a stop rule. No law H draw is fitted with part B or C until both are frozen.

## 0. Sources

| source | locator | status | what it gives |
| --- | --- | --- | --- |
| Díaz, Williams, Hoffman and Schenck (2023), *JASA* 118(542) | Equation (3); Section 5.4; Theorem 3 | read by the row (`research-alternatives.md`, `density_ratio.py` docstring) | the ratio of a piecewise smooth invertible policy; stacked classification; the product-rate condition |
| Hines and Miles, arXiv:2510.16127v2 | Sections 2.2 to 2.5, Table 1 | read by the row's research memo | log loss weights a ratio error by 1/(r(1 + r)) |
| cleverly-tmle `docs/technical-reference/longitudinal-tmle.md` | "`variance="policy_weighted"`" | read here at `161647e` | the change-of-measure identity and the shipped policy-weighted recursion that part B reuses |
| Kooperberg and Stone (logspline density estimation); Stone, Hansen, Kooperberg and Truong (1997), polynomial splines in extended linear modeling | not read | **to be read locally before the plan review ends** | consistency and rates of a log-density sieve fitted by likelihood (part C's claim) |
| a source for one-step estimation of a quadratic functional of a Riesz representer (for example Chernozhukov, Newey and Singh on automatic debiased machine learning) | not read | **to be read locally before the plan review ends** | a citation for part B's correction; until then part B stands on the derivation in section 3, which the reviewer checks line by line |

The two unread rows are requested from the local research thread through the coordinator. No
claim below cites them. Text marked **[derivation]** is this plan's own algebra. Text marked
**[probe]** is from the exploratory runs in `stage6/` (section 2), which are not declared
studies and decide nothing by themselves.

## 1. Part A: the law H harness hid the unit groups

**The defect.** `tests/studies/mtp_ratio_second_order_run.py:179-206` (`ensemble_log`)
replaces `SuperLearner.fit` with `logged(self, X, y, *args, **kwargs)`. The route offers unit
groups only to a learner whose `fit` names `groups`
(`src/cleverly/learners/_fitting.py:216-235`, `accepts_groups`, which by design does not count
`**kwargs`). Inside the logger the signature no longer names it, so
`classifier_ratio` (`src/cleverly/learners/density_ratio.py:228`) passes no groups, the Super
Learner's inner folds split a unit's observed and policy rows, and
`UnitGroupedLogisticCV` receives none either.

**Evidence.**

- `accepts_groups(ratio_library(SuperLearner(), (0,)))` is `True` outside the logger and
  `False` inside it (checked at `161647e`).
- Signature in the committed pilot files: over 500 node-2 ensembles per size in
  `lawh/remedy-pilot/H2_n*.jsonl`, boosting and the forest get zero weight in every one, with
  cross-validated risks of 0.679 and 0.687 at n = 8,000 against the lasso's 0.652 (0.768 and
  0.692 against 0.654 at 2,000). A held-out row whose twin is in the training fold is
  predicted towards the twin's label, which is the opposite label.
- **[probe]** The same signature appears on two stand-in laws when groups are withheld from
  the shipped learner, and goes away when they are passed (boosting and the forest then take
  0.43 to 0.50 of the weight).
- Four H2 fits at n = 8,000 on pilot replicates 0 to 3 with a logger that keeps `groups`
  (`stage6/hfix.py`, files in `stage6/h/`). Every ensemble reports grouped folds; boosting and
  the forest take about half the weight:

  | replicate | scale curve / var(D0): pilot H2 | grouped H2 | oracle H3 | ratio MSE: pilot | grouped |
  | --- | --- | --- | --- | --- | --- |
  | 0 | 0.628 | 0.685 | 0.876 | 0.247 | 0.153 |
  | 1 | 0.513 | 0.580 | 1.063 | 0.307 | 0.191 |
  | 2 | 0.581 | 0.646 | 0.995 | 0.253 | 0.146 |
  | 3 | 0.610 | 0.707 | 0.946 | 0.234 | 0.123 |

  These fits are the declared arm H2 on draws already read. No new candidate has touched a law
  H draw.

**What it voids.** Every H1, H2 and H4 number of `lawh/pilot` and `lawh/remedy-pilot`, the
sizing and the "sees the defect" decision read from them, and the pre-freeze probes that found
the lasso taking most of the weight at n = 2,000 (the reason reading 3 was re-scoped to 8,000
only; that re-scope is Eric's and stays until he changes it). The oracle arms H3 and H5 fit no
Super Learner and stand. Stage 4, the Stage 5 probes and every registered study do not use the
logger (`grep "SuperLearner.fit = "` finds only this file).

**What it does not change.** The recorded result that b28b848 fails law H probably stands:
on the four grouped fits the scale curve is 0.19 to 0.48 below the oracle's, against a margin
of 0.05.

**The fix.**

1. `ensemble_log` wraps with the real signature
   (`logged(self, X, y, sample_weight=None, *, groups=None)`), records `grouped` per ensemble,
   and `check_ensembles` refuses a node-2 ensemble that was not grouped.
2. A fast test asserts `accepts_groups` on the route's resolved learner inside the logger, and
   that a small H2 fit logs only grouped ensembles. Mutation: restore the `*args, **kwargs`
   wrapper and the test fails.
3. **Route guard, in `classifier_ratio`.** When the resolved learner is, or wraps, a
   `SuperLearner` and `accepts_groups` is false, raise a `DataError` naming the learner. A
   stacked fit whose inner folds split a unit is never what a caller wants, and the package's
   own learners always name `groups`. Witness: a subclass whose `fit` drops the name is
   refused. A plain scikit-learn classifier with no inner folds is not affected.

## 2. What the probes show

`stage6/probe.py` fits only the node-2 ratio, as `stage5/calprobe.py` did, with the route's two
step columns, five unit folds, and the members' held-out probabilities combined by log loss on
the simplex. Laws, none of them law H or a normal mixture: P (the lognormal proxy of Stage 5);
B (a scaled beta dose); G (a gamma dose); and K, J and L, a lognormal plus left-skewed Gumbel
mixture truncated to [0, 6] at three settings (K: E[r²] 3.8, largest ratio 50 to 120 at
n = 8,000; J: 2.2 and 20 to 36, the closest to law H's; L: 1.3, with 30% of doses in the held
band). The policy is `scale` (× 1.25, held past 5.5). Q is the plug-in second moment
E_n[r̂²] / E_n[r²] on the observed rows, the quantity the curve's variance reads.

Counts are small (3 to 8 draws per cell) and the reading is exploratory. Full tables:
`stage6/final.log`, `stage6/members.log`.

| law, n | arm | ratio MSE | Q plug-in (range) | Q second-order (range) |
| --- | --- | --- | --- | --- |
| K, 8,000 | b28b848 stack | 0.76 | 0.62 (0.30, 0.76) | 0.86 (0.34, 1.21) |
| K, 8,000 | stack + density sieve | 0.73 | 0.65 (0.37, 0.83) | 0.88 (0.34, 1.25) |
| K, 8,000 | density sieve alone, 7 knots / 10 knots | 1.14 / 1.47 | 0.80 / 1.00 | 0.82 / 0.77 |
| J, 8,000 | b28b848 stack | 0.22 | 0.87 (0.72, 0.95) | 0.95 (0.78, 1.08) |
| J, 8,000 | stack + density sieve | 0.21 | 0.89 (0.75, 0.95) | 0.98 (0.81, 1.09) |
| J, 8,000 | density sieve alone | 0.25 | 0.93 (0.79, 1.00) | 0.97 (0.81, 1.11) |
| J, 2,000 | b28b848 stack / + sieve | 0.28 / 0.26 | 0.83 / 0.82 | 0.85 / 0.87 |
| L, 8,000 | b28b848 stack / + sieve | 0.038 / 0.036 | 0.95 / 0.95 | 0.95 / 0.95 |
| P, 8,000 | b28b848 stack / + stacked-loss sieve | 0.034 / 0.018 | 0.97 / 0.96 | not saved |

Readings:

1. **Heavy-tailed ratios are the hard case, and law H is one.** On K and J the b28b848 stack's
   Q sits at 0.62 and 0.87 and does not improve from 2,000 to 8,000 on K. Law H's grouped fits
   read a curve of 0.58 to 0.71. On B, G, L and P every stack is within a few percent of 1.
2. **The plug-in curve is first order in the ratio error [derivation].**
   E[r̂²f] − E[r²f] = 2E[r(r̂ − r)f] + E[(r̂ − r)²f]. A ratio shrunk by a factor c where it is
   large costs the curve c², and nothing in the fit removes that term. The second-order column
   (section 3) recovers 0.08 to 0.24 of Q on K and J at 8,000 with the library unchanged, and
   nothing where the stack was already right.
3. **Log-loss weights dilute a member that gets large ratios right.** The density sieve alone
   reads Q 0.80 to 1.00 on K and 0.93 on J, with the best or near-best cross-validated risk,
   but the risk differences are of order 10⁻³ or less and it takes 0.2 to 0.5 of the weight, so the
   ensemble moves by 0.02 to 0.03. Combining on the logit scale changes Q by at most 0.01
   (`stage6/meta.py`).
4. **Not carried forward.** Boosting with iterations chosen on unit-grouped folds beats the
   default boosting's risk everywhere and lowers ratio MSE by 2 to 7% on B and P, but it
   shrinks large ratios more (Q falls 0.01 to 0.02 on K and J). Isotonic calibration of the
   pooled score gives odds of 199 in the top block on J (Q 3.5 to 11). The sieve fitted by the
   stacked log loss instead of the likelihood overshoots on K at 8,000 (Q 2.4). A richer
   history basis for the sieve lowers its risk further but one draw of four overshoots
   (Q 3.1); it goes to the declared screen as a candidate setting, not as the default.

## 3. Part B: a second-order curve

**Estimand and estimator are unchanged.** Part B changes only the variance the Wald interval
reads on a continuous-dose node of the classifier route.

**Derivation [derivation].** At a node with ratio r, residual e (conditional mean zero at the
truth) and S(a, h) = E[e² | A = a, H = h], the node's variance term is θ = E[r(A, H)² S(A, H)].
The change of measure the package already uses for `variance="policy_weighted"` gives, for any
integrable φ, E[r(A, H) φ(A, H)] = E[φ(A^d, H)], with A^d the policy dose. For fitted r̂ and Ŝ
held fixed, define

    θ̂ = P_n[r̂² e²] + 2 { P_n[r̂(A^d, H) Ŝ(A^d, H)] − P_n[r̂(A, H)² Ŝ(A, H)] }.

Its mean is E[r̂²S] + 2E[r r̂ Ŝ] − 2E[r̂² Ŝ], so

    θ − E θ̂ = E[(r − r̂)² S] + 2 E[r̂ (r − r̂)(S − Ŝ)].

Both terms are products of two errors. The first term of θ̂ is the influence-curve term as
shipped. The bracket is the ratio's balance defect for the test function φ = r̂Ŝ: zero in
expectation when r̂ = r, whatever Ŝ is. So θ̂ is consistent under the conditions the shipped
curve needs, loses the first-order term 2E[r(r̂ − r)S] the shipped curve carries, and does not
need Ŝ to be right when the ratio is.

**Form in the package.** The shipped recursion for σ²_pw already regresses e_t² (and the
carried term) on (A_t, H_t) and evaluates it at the policy dose. The second-order variance of
an estimate is

    σ̂²_so = σ̂²_IC + 2 (σ̂²_pw-part − σ̂²_fitted-part),

where the two parts are the policy-dose and observed-dose means of r̂Ŝ and r̂²Ŝ for the moving
node. For a contrast the residual product replaces e², as in the shipped recursion.

**Scope, with refusals.**

- Ships for a plan that moves **one** continuous-dose node (every other node's ratio is
  identically 1), and for the point-treatment classifier route. That covers `scale at 2`, law
  H and the `mtp-density-tails` cells.
- A plan that moves two or more nodes keeps the influence-curve variance in this row. The
  correction for a product of cumulative ratios needs its own derivation (cross terms between
  nodes); the option is refused there with that reason, not approximated.
- It needs the variance regression under cross-fitting, which `variance="policy_weighted"`
  refuses today because no study measured it. Part B fits Ŝ on each outer fold's training
  units with the fit's own cross-fitted Q and r, and predicts on the held-out units. The
  shipped `policy_weighted` option itself is not changed.
- A non-finite or non-positive σ̂²_so falls back to σ̂²_IC, and `variance_source` records it.
- Whether σ̂²_so becomes the default on these fits, or an option, is Eric's decision after the
  studies (section 9). Until then it is computed and recorded beside the default in every
  study fit, which costs one regression per node.

**What it cannot fix.** The estimator's own spread. With a shrunk ratio and a correct outcome
regression the estimator can spread below the efficiency bound (law H's old default:
efficiency 0.48), and a curve that estimates var(D0) then over-covers. Law H's reading 4
(efficiency within 0.10 of the oracle) needs the ratio itself, which is part C's job.

## 4. Part C: a density-linked member of the ratio library

**Idea.** Every member today learns the ratio as a free function of (a, h), with jumps where
the policy's pieces meet. But the ratio of a deterministic piecewise smooth invertible policy
is a known functional of one conditional density (Equation (3)):

    r(a, h) = Σ_k s_k(a, h) g(b_k(a, h) | h) |b_k′(a, h)| / g(a | h) + Σ_j t_j(a, h),

with b_k the inverse of smooth piece k, and s_k, t_j the step indicators the route already
builds (`src/cleverly/interventions/policy.py:1561`, `_policy_steps`). The density is smooth
where the ratio jumps, the held pieces contribute exactly 1, the normalizing constant of g
cancels, and one fitted density serves every plan at the node.

**The member.** `DoseDensitySieve` (in `cleverly.learners.library`):

- Model: log g(a | h) = c(h) + b(a)ᵀ Θ z(h). b(a) is a cubic B-spline basis on knots at
  quantiles of the training doses, extended linearly beyond the 1% and 99% quantiles, plus the
  centred dose and its square, with the constant column dropped (it cancels). z(h) is 1, the
  standardized history columns, and the squares of the non-binary ones. Settings to be chosen
  by the screen: 7 or 10 knots; squares or additive cubic splines (4 knots) in the history.
- Fit: penalized conditional likelihood on the **observed** rows of the training units,
  −Σ w_i [f(a_i, h_i) − log ∫ exp f(u, h_i) du] + λ‖Θ‖², the integral by a fixed
  Gauss-Legendre rule over the declared support, or the training dose range when none is
  declared. λ is chosen from five values on unit-grouped folds. The stacked log loss is not
  used to fit it (reading 4 of section 2).
- Prediction: r̂ from the display above through the policy's lowered map
  (`policy.py:1495`, `LoweredMap`, whose density-route ratio already implements the display),
  returned as the probability r̂ / (1 + r̂) so the member is a classifier like the others.
- Solver: Newton or L-BFGS with warm starts along the λ path. Budget, checked in a smoke
  before any study: a fit of the new default at n = 8,000 on the matched law costs at most
  1.5 times b28b848's CPU. The probe's unoptimized version costs 175 CPU-s per five folds.

**Where it enters.** `ratio_library` adds it when the node is one continuous dose column with
no declared atom and the policy is deterministic with every smooth piece's inverse and slope
available. It needs the pieces, so `classifier_ratio` gains a `links=` callable beside
`steps=`, built from the same lowered maps, that gives per smooth piece the inverse dose and
the log absolute slope. Only a member that sets `policy_links = "read"` receives those columns;
every other member reads exactly today's design (test: their held-out predictions are
unchanged to 1e-12 with and without the plumbing). On a randomized policy, an atom, a vector
or mixed node, or a tuned cap, the member is not added and the library is b28b848's. The
planner counts it (`plan_classifier_ratio`, `_planned_fits_support.py`).

**How it is combined.** Two arms go to the screen, and the declared rule in section 6 picks
one:

- *member*: one more candidate in the Super Learner, weighted by grouped log loss;
- *selected*: where the member is available the node's ratio is the member's, and the
  ensemble is the fallback elsewhere.

The *member* arm keeps the oracle inequality and is preferred unless the screen shows the
dilution of reading 3 costs more than the declared amount.

**Theory.** The TMLE and its remainder are as shipped: the ratio enters as a nuisance, the
remainder is the product of the ratio error and the outcome-regression error, and nothing
conditions on an estimated index. **Linear-remainder check:** not of that form; the documented
non-claim (a learned ratio with a wrong outcome regression is consistent but not calibrated)
is unchanged. The member is consistent where the log density is smooth and its history
dependence is in the sieve's span as the sieve grows; the rate claim waits for the sources in
section 0 and is not made in docs before they are read. It is one more candidate, so a law
outside its span costs the *member* arm nothing asymptotically.

## 5. Tests (fast tier)

1. Part A's three tests (section 1).
2. **Second-order curve, exact law.** On a point-treatment normal law with the analytic ratio
   r and a deliberately shrunk r̂ = r^0.8 (renormalized), and the exact S: the plug-in term is
   low by the analytic first-order amount, and θ̂ is within the analytic second-order term of
   θ at n = 200,000. Mutation controls: drop the factor 2; evaluate the bracket's first mean
   at the observed dose. Each fails the test. With r̂ = r and Ŝ = 0.5 S, θ̂ stays within Monte
   Carlo error of θ (the bracket has mean zero whatever Ŝ is).
3. **Second-order curve, scope.** A plan moving two nodes is refused with the reason text; a
   single-moving-node fit under cross-fitting reports `variance_source` and both variances.
4. **Sieve recovery.** On a heteroscedastic normal dose the fitted log-density differences
   match the analytic ones at interior doses within a declared tolerance; on a two-component
   mixture that is not law H the fitted ratio's mean squared error is below the dose
   second-order candidate's by a declared factor. Mutation: fit with the squared history
   columns removed on a law whose mean moves with a squared covariate.
5. **Equation (3) wiring.** With an oracle log density in place of the fit, the member's ratio
   equals `node_ratio`-style closed forms for `up` and `scale` with a hold, including the held
   band (the "+ 1") and the band past the cap (exactly 1). Mutations: drop the slope; drop the
   held indicator.
6. **Links plumbing.** Members without `policy_links` see today's design; a policy outside the
   member's scope gets b28b848's library (fit-plan names).

Each tolerance is measured on two seeds and two scikit-learn versions and set with at least
twice the observed headroom.

## 6. Studies, declared before any run

Each study gets its Opus design review before it runs. Margins below are fixed here; the
review may tighten the design but any margin change returns to Eric.

### S1. Ratio-only screen (no law H)

- **Purpose.** Choose the sieve's settings and the combination arm, and decide whether parts B
  and C are worth a law H pilot.
- **Laws.** M (matched continuous law, Stage 4's 4b and 4a seeds), P, K, J and L as defined in
  `stage6/probe.py`, on a fresh seed root (replicate indices from 1,000, disjoint from the
  probe's). The screen's driver is `probe.py` rewritten to call the shipped `SuperLearner`
  with unit groups, so the weights are the route's.
- **Arms.** A0 b28b848's library; A1 to A4 the *member* arm at the four sieve settings; the
  *selected* arm of each setting comes free from the same fits. Every arm also records the
  second-order quantity with Ŝ ≡ 1.
- **Sizes.** n = 2,000 and 8,000; R = 24 draws per law and size, and 48 on K, whose Q ranges
  widely between draws. R is provisional: the design review computes each go rule's pass
  probability from the probe files' paired differences and raises R where it is below 0.90
  for an arm that truly meets the rule.
- **Cost.** After the solver work, about 20 CPU-h (240 draws at 8,000 near 4 CPU-min and 264
  at 2,000 near 1). One cloud runner.
- **Readings.** Per law and size: median Q, median Q second-order, median ratio MSE, each
  paired with A0.
  1. *Setting.* The setting with the smallest sum over K, J and L at 8,000 of |log median Q|
     in the *selected* arm, among settings whose median ratio MSE on M and on P is at most
     1.10 times A0's at both sizes. Ties go to fewer parameters.
  2. *Arm.* *member* unless *selected* is closer to 1 in |log median Q| by more than 0.05 on at
     least two of K, J, L at 8,000 and passes the same no-harm rule.
  3. *Go for part C.* On K and on J at 8,000 the chosen arm's median Q is at least 0.05 above
     A0's, and on no law at either size is it more than 0.03 further from 1 than A0's.
  4. *Go for part B.* On K and on J at 8,000 the median second-order Q of the chosen library
     (A0 if part C fails) is within 0.10 of 1, and on M, P and L at both sizes it is no
     further from 1 than the plug-in Q by more than 0.02.
- **Stop.** If neither go passes, nothing proceeds to law H; the result returns to Eric with
  the options in section 9. If one passes, only that part goes on.
- **Expected outcome, from the probe.** Part B's go is likely (K 0.86 to 0.88, J 0.95 to 0.98;
  K is the risk). Part C's go is likely only in the *selected* arm.

### S2. Fit-level pilot on the matched law

- **Purpose.** Check on real LTMLE fits that the chosen changes do no harm where b28b848
  already passes, and measure σ̂²_so against the oracle's curve.
- **Arms and draws.** Stage 4's 4a (n = 8,000) and 4b (n = 2,000) configurations on their
  first 100 seeds, with the new library; paired with the committed 4a, 4b, 4e and 4g rows.
  `up` is recorded on 4c's configuration (100 draws).
- **Readings.** Stage 4's checks 2 to 4 on the new library (band ratio, curve within 0.05 of
  the oracle's median, SE ratio's 99% interval holds 1), each also read with σ̂²_so; and on
  `up`, σ̂²_so's SE ratio at least 0.93. A failure of a check that b28b848 passed stops the
  row for diagnosis.
- **Cost.** About 100 × (150 + 45 + 70) CPU-s × 1.5, near 11 CPU-h. One cloud runner.

### S3. Law H pilot on the fixed harness

- **Freeze first.** The library, the variance and the reader are committed and reviewed
  before the first fit.
- **Arms.** H1 (old default), H2 and H4 (new library), 50 draws each at 2,000 and 8,000 on the
  pilot's seeds; H3 and H5 are reused from `lawh/pilot` and `lawh/remedy-pilot` if the reader
  accepts their commit, else rerun (seconds per fit).
- **Readings.** `lawh-study.md`'s pilot and remedy rules as written: whether the law sees the
  old default's defect, the sizing, and the declared stop. Each curve and SE-ratio reading is
  computed twice, with σ̂²_IC and with σ̂²_so; which one gates is fixed by Eric's answer to
  question 1 of section 9 before the run.
- **Cost.** About 15 CPU-h plus the member's share. Two cloud runners.
- **Then** the full law H run at the pilot's sizes and the `mtp-density-tails` regeneration,
  as `default-change-plan.md` orders them, only if the pilot does not stop.

### Controls

- S1: the oracle ratio as an arm reads Q = 1 exactly and a second-order Q within Monte Carlo
  error of 1. A ratio shrunk to r^0.8 as an arm must read a plug-in Q below A0's go margin and
  a second-order Q closer to 1 than its plug-in Q on every law, which shows that each reading
  can see shrinkage.
- S2 and S3: Stage 4's mutation control (the old default's rows fail checks 1, 3 and 4) and
  law H's oracle check 0 run first, as declared.

## 7. Plots, assessment and docs

Parts A and C add no estimator, target or result class; plots and refutations read the same
fields. Part B adds a variance source: `variance_source` gains `"second_order"`, and
`covariance()` and `simultaneous_bands()` follow the rule Eric's decision sets (if it is the
default, the correction is added to the covariance's diagonal blocks of the moving node; if an
option, it is refused for bands as `policy_weighted` is, with its own text). The capability
sweep gains the kind only in the second case.

Docs: `nuisance-learners.md` (the ratio library and the density-linked member, with its
scope), `longitudinal-tmle.md` (the second-order variance beside `policy_weighted`, with the
derivation and the one-node scope), `policies.md`, `scope-and-refusals.md` (the two-node
refusal), `mtp-density-tails.md`, the law H study page, the `classifier_ratio`,
`ratio_library` and `SuperLearner` docstrings, release notes, and `tests/docs_map.py` for any
new module.

## 8. Order of work

1. Part A (logger, test, guard) on `claude/fix18-lawh`; implementation review.
2. Local reads of the section 0 sources, through the coordinator.
3. Opus review of this plan; remediation.
4. Parts B and C on the branch, behind the library and a recorded second variance, with the
   section 5 tests; implementation review.
5. S1 (design review, runner, reading). Apply its rules; freeze.
6. S2, then S3, each after its design review.
7. Eric's decision on the default (section 9), the full law H run, the regeneration, docs, the
   cleverly-tmle PR.

## 9. Open questions for Eric, with recommendations

1. **Should σ̂²_so become the default variance on single-moving-node continuous plans of the
   classifier route, or an option?** Recommended: the default there, if S1's go 4 and S2 pass,
   because the shipped curve's first-order error is what users hit and an option leaves the
   default interval narrow. This must be answered before S3, since it sets which variance
   law H's readings gate.
2. **If part C passes only in the *selected* arm**, the density-linked member replaces the
   ensemble where it applies. Recommended: accept it, with the ensemble's cross-validated risk
   reported beside the member's in the fit's diagnostics.
3. **If S1 stops both parts**, the remaining choices are to state the limit (scale-policy
   intervals on the classifier route stay experimental where the ratio's effective sample
   size is low, with a warning from the fitted ratio) or to fund a structured density route.
   Recommended: state the limit; no source read so far shows a learned ratio reaching the
   oracle on a law like H at these sizes.

## Not in scope

- A second-order variance for plans that move several nodes.
- The point-treatment classifier cells' margins, law H's margins, and the 2,000 re-scope.
- `variance="policy_weighted"` as shipped.
