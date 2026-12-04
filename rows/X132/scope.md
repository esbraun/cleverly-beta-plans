# X132 Inverse-weight calibration and tested balance: scope

Proposed 2026-11-30 by thread "Plan and build nuisance validation tools" from the survey
`guide/learner-assessment/survey.md` (tool T4). Kind: code and statistical. Priority: medium. Unclaimed. The split
reviews are `guide/learner-assessment/split-review*.md`.

## Frame

Eric's principles (`guide/decisions.md`, 2026-11-29 and 2026-11-30 lines): bring your own
nuisance estimator; own its validation; the library provides the tools. A tool of the third kind:
it reports what it found and what it cannot show, never adequacy, and it never recalibrates the
user's weights (that would be an estimator change, survey sec. 4.3). TMLE estimators only (see
"Scope of estimators").

## Why

This is the row's own argument. The inverse weight, not the propensity, is what the clever
covariate divides by. The existing check is a calibration slope of the propensity on the logit
scale; a propensity can be well calibrated on that scale in aggregate while its inverse is
miscalibrated in the strata of small fitted scores, which carry most of the weight. Van der Laan,
Lin, Carone and Luedtke (arXiv 2411.06342v3, sec. 2.2) define calibration of the inverse weight as
balance within strata of the fitted score, the identity tested here; they show this null equals
ordinary propensity calibration, so the test adds power where the weights are large rather than a
new null. Their remark after eq. (2) concerns the `l2` calibration error, not the library's slope
(split review M3). The existing balance tables (`covariate_balance`, `balance_over_time`) print
SMDs with no interval.

## What ships

- **Inverse-weight calibration.** For bins of the out-of-fold fitted score `pi_hat`,
  `m_j = P_n[(1{A = a}/pi_hat - 1) 1{pi_hat in bin j}]`, zero in expectation for every bin when
  the inverse weight is calibrated on those strata (arXiv 2411.06342v3 sec. 2.2). A Wald
  chi-square with the sandwich covariance and the fit's clusters; the paper's chi-square
  calibration error (eq. (1)) as a descriptive size. On a clipped fit the test reads the unclipped
  weight and names the clip.
- **Tested balance.** `P_n[(1{A = a}/pi_hat - 1) h(W)]` for declared functions `h`, with
  intervals and a Bonferroni family, giving `covariate_balance` and `balance_over_time` an interval
  on TMLE fits. The shipped SMD tables keep their reach (`sensitivity/balance.py:649-679`); only
  the new intervals, the family and the inverse-weight test are TMLE-only (split review 3, M1). On a
  non-TMLE fit the table prints its SMDs, leaves the interval columns empty and carries the
  `API_REDIRECTION` record as a note; the standalone inverse-weight test raises (split review 4, m1).
- **Rules stated in the plan:** repeated cross-fitting (all repeats pooled, or the first, as
  `covariate_balance` reads today), and fits with declared `treatment_probabilities` (no learner, so
  the test reads the declaration and says so).
- Joins `nuisance_models()` and, in the matching X130 part, `learners()`. With X130 Part A's outcome
  calibration slope it forms one Bonferroni family, so existing critical values change and the
  release notes say so.
- Not carried: risk against baselines (X130's swaps already include a `GLM` alternative) and the
  held-out Riesz loss (R1 owns it for its route), survey Row 5.

## Parts

Each part starts with a storage check: the record must keep the unclipped out-of-fold score for
every row and mechanism; the part adds what is missing or refuses with that reason.

- **Part A, `point`** (propensity, missingness, intermediate) for TMLE, CV-TMLE, CTMLE and DRTMLE.
- **Part B, `longitudinal`** (per node treatment, censoring and competing mechanisms, and the
  cumulative product) for `LTMLE`, `SurvivalCTMLE`, `SurvivalDRTMLE`, `SDR` and `IPSI`. The cumulative-product identity is not the
  single-score binned identity of sec. 2.2 and is derived in Part B's plan (split review m2).
- **Part C, the rest:** `mediation` (once X5 merges; see "Scope of estimators"), `continuous_survival` (treatment and censoring survival),
  `continuous_longitudinal` (treatment at each visit and censoring; its record keeps no per-row
  probability or weight today, `continuous-time-longitudinal.md` refusal table), and
  `augmented_trial` (participation and arm mechanisms; the plan states what a refit-free check of
  ATMLE's mechanisms reads, given `adaptive-tmle.md:433`).

**Shared null with X130 Part C (2026-12-03; pending Eric's confirmation of X130 plan-C Q1).**
X130 Part C (`guide/learner-assessment/plan-C.md` rev C2, sec. 2.4) ships a per-node history calibration test of
each longitudinal treatment and censoring mechanism: the node residual `A - pi_hat` regressed on a
fixed basis `h(H)` of the history window, with a Bernoulli or Categorical redraw null. Part B's
per-node tested balance here reads the inverse-weighted form of the same moments,
`(A - pi_hat) h(H) / pi_hat`, under the same null. So that two families do not test one null, Part
B reuses Part C's history basis and its family (one multiplicity budget per node), and reports its
balance reading inside that family. What Part B adds is its own: the inverse-weight strata and the
cumulative-product identity. If Eric moves the history test out of X130 Part C, it moves here
whole, basis and family together.

X132's inverse-weighted moments use a **sandwich reference**, not Part C's redraw null. Placing
them inside Part C's family therefore puts one Bonferroni budget across two reference types. That
is valid (Bonferroni needs only each p-value's own validity), and X132's plan must state it, with
the family size counted over both kinds (X130 re-review C2).

**Shared null with X130 Part D (2026-12-03; pending Eric's confirmation of X130 plan-C Q1 and
plan-D Q8).** X130 Part D (`guide/learner-assessment/plan-D.md` rev D2, sec. 2.2) runs the same history test on
the mechanisms X132 Parts A and C read: the point propensity of `TMLE`, `CTMLE` and `DRTMLE` fits
(and the missingness and intermediate mechanisms), the mediation `g`, `h`, `q` and `r`, the
continuous-survival propensity, ATMLE's `g`, `Pi` and `pi`, and the continuous-longitudinal
treatment mechanism per decision visit. By the rule above, X132 Parts A and C reuse Part D's basis
and family for those mechanisms and state their sandwich reference inside it. CTMLE's
collaboratively selected propensity is read with numbers only in both rows (decision 2026-12-03).

## Scope of estimators

TMLE estimators only. The 2026-11-14 decision says no new work extends a non-TMLE estimator (the
SNMM, sequential g-computation, IPW and the parametric g-formula); Eric confirmed on 2026-11-30
that it covers validation tools (`guide/decisions.md`, 2026-11-30). So the new readings refuse on
`AdaptiveIPTW`, `SequentialIPW` and the SNMM with `API_REDIRECTION`. Sequential g-computation keeps
the existing `INVALID_DECLARATION` refusal of `_refuse_sequential`, which fires first because the
fit has no treatment model (split review 4, N2), and `parametric_gformula` is excluded in any case
(fixed nuisances only). Part C's plan places `EPMethod` (`methods.py:1786`, the EP learner of the
`effect_modification` family, a `TMLEMethod` subclass with an out-of-fold treatment model): covered, or refused with its reason, and relayed to Eric if the call
is not clear-cut (split review 4, m3). `MediationTMLE` (row X5, its own `mediation` result family
once X5 merges) is a TMLE and in scope; Part C's plan covers its treatment mechanism `g` and the
IPSI `g_delta`, or refuses with the reason.

## What it cannot show

Printed with every reading: balance on finitely many functions is a necessary condition only, and
a calibrated weight can still be the wrong function of `W`.

## Validation study

Per part, the row's own design. A pilot first checks that the second law below does what it is
built to do (slope near 1, weights miscalibrated in the low-score strata) before the study is
declared (split review 2, m5): a correct logistic law; a law with an omitted interaction and weak
overlap built so that the logit slope stays near 1 while the inverse weights in the low-score
strata are miscalibrated; a mutation control that swaps the weight for `1/(1 - pi_hat)` in one
arm. Cells: false-alarm rate at 5%, detection, the mutation, and the existing slope's reading on
the same laws as a comparison. The verdict cells register rows in the implementation validation
grid.

## Next step

Eric looks at the proposed split. Then a thread claims the row, opens its `docs/roadmap.md`
section in cleverly-tmle with the first PR, and writes Part A's plan.
