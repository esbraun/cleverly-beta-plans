# X11 PR E2 implementation notes: the learned-rule value inside baseline strata (part (m))

Branch `x11-pr-e2` (worktree `/home/user/x11-pr-e2`), on top of E1 (`2e6a983`). Plan:
`X11-plan.md` section 2.5 E2, section 3 row "X28 / strata (PR E1, E2)", section 5 decision 6.
No study is declared or run here; this note proposes the cell.

## What was built

`TMLE(learned_rule=LearnedRule(), cross_fit=True, cv_evaluation=True)` fitted with `strata=`
now reports `ey_learned_rule[<rule>]` (marginal) and `ey_learned_rule[<rule>][<stratum>]` for
every stratum. One rule per fold (decision 6): fold `v`'s frozen rule `d_v` is the fold-local
one-hot regime density of fold `v`'s validation rows, so stratum `s` of fold `v` evaluates
`Psi_{s,d_v}(P) = E_P[Qbar(d_v(W), W) | S = s]`. The construction is E1's, unchanged:

- stratum estimate `V^-1 sum_v psi*_{s,v}`, `psi*_{s,v}` the weighted mean of
  `Qbar*_v(d_i, W_i)` over fold-`v` validation rows with `S = s`;
- fold curve `I(S=s) D_{s,v} / P_{n,v}(S=s)` (fold-local share);
- pooled stratified fluctuation, one coefficient per stratum, row weights
  `w_i n P_n(S=s) / (V W_{v,s})`, each reported stratum score solved exactly;
- marginal = `sum_s P_n(S=s) psi_s` with the delta-method curve (share term); its own score is not
  solved exactly.

Code changes:

| file | change |
| --- | --- |
| `interventions/learned.py` | the `strata=` data refusal (old row 8, X11 (m)) is deleted. New data row 8: `strata=` with `id=` refuses, citing X28, remedy "without strata= or without id=". Table/docstrings renumbered |
| `estimators/_strata.py` | `ey_learned_rule` joins `FOLD_EVALUATED_STRATA_TARGETS`; the X28 refusal text names it; `refuse_empty_stratum_folds(..., learned_rule=)` gives a remedy without the stacked report (a learned-rule fit has none, X11 (e)) |
| `estimators/tmle.py` | the learned-rule record reads the marginal name (`parameter_name("ey_learned_rule", arm=rule.name)`) instead of unpacking a single fold-estimate key; its fold estimates are the share mixtures. The repeated-fit band refusal (written for the median) is skipped for a learned-rule fit, which reports the linear mean; with strata such a fit has several estimates and met it after the full fit with a median text. Docstring of `learned_rule` |
| `sensitivity/omitted_variable.py` | `_refuse_learned_rule_bound` refuses a stratified learned-rule fit (IMPLEMENTATION_GAP, X11 (n2)) |
| `sensitivity/_simulated_confounding_learned.py` | bug fix: a stratum alias was checked against itself as the marginal alias, so a stratum request raised "inconsistent learned-rule parameter metadata"; it now composes from `parameter_name("ey_learned_rule", arm=rule.name)` |

## Supported and refused compositions

| with `strata=` | decision | reason |
| --- | --- | --- |
| plug-in rule, rows, pooled targeting | supported, experimental | E1's construction with the fold one-hot rule as the regime; exact-law witnesses below |
| known `weights=` | supported, experimental | E1's weighted solving weights and curves; the rule is the weighted plug-in, as in PR A |
| `LearnedRule(loss="blip"/"weighted_classification")` | supported, experimental | PR C changes only how `d_v` is learned from `T_v`; the outer construction does not read it |
| `repeats > 1` (mean over splits) | supported, experimental | each stratum target is linear per split (PR B argument per stratum); `P_n(S=s)` does not depend on the split, so the mean of the splits' mixtures equals the mixture of the stratum means exactly (unlike E1's median, review finding 2). Tested bit for bit against single-split fits |
| simultaneous band (default `simultaneous=True`), any `repeats` | supported, experimental | multiplier band on the (mean) curves; the median-only refusal no longer fires for the learned rule |
| `id=` | refused before any learner (learned-rule data row 8, X28) | clustered stratum fold variance and its t reference unchecked (E1's X28 cluster refusal); a learned-rule-specific text because E1's remedy (the stacked report) is refused for a learned rule |
| `targeting_scheme="fold"` | refused (X61 (b)), unchanged | shared preflight refusal of strata with fold targeting |
| omitted-variable bound (marginal or stratum), and so robustness value | refused, IMPLEMENTATION_GAP, X11 (n2) (row widened to "the strata of the bound") | a stratum bound needs the combined representer restricted to each fold's stratum rows; the marginal would read the share mixture, whose bias equals `E[dQ dalpha]` only up to fold-vs-global share terms, and W-n2 has no stratified witness. Remedy: fit without `strata=` |
| empty stratum or arm-in-stratum in a validation fold | `DataError` before any learner | E1 check; remedy now "declare fewer strata or fit without strata=" |
| freeze / frozen-rule replay, `simulated_confounding` (marginal and stratum), `refute` rule-holding tests | supported on one split | replay with the frozen realized rules and the same strata reproduces every stratum bit for bit; simconf stratum alias bug fixed |
| missing outcomes, intermediate, estimated weights, continuous / multi-arm treatment | unchanged learned-rule refusals, before E1's | |

## Witnesses (`tests/unit/test_learned_rule_strata.py`, 33 tests; commit 9b95076)

Exact discrete law (`tests/discrete_law.py` support, `Q = [[.4,.7],[.5,.5+1/60],[.8,.6]]`,
`S = 1{W=2}`, V = 3 unequal folds, seed 9), outcome learner = training-fold cell means shrunk to
1/2, so the plug-in rules are genuinely learned per fold and fold 2 disagrees at `W = 1`:

- premise: each stored fold rule equals the sign of its training cell means (independent
  recomputation), and the folds disagree (nonzero witness for "fold rule, not pooled rule");
- every fluctuation block moves; fold stratum shares differ; fold sizes differ;
- stratum estimate = fold average of the stratum plug-ins at the fold rules (and the stored fold
  values), unweighted and weighted;
- each fold's stratum curve = complex-step Gateaux derivative of `Psi_{s,d_v}` at the fold law
  (fold covariate shares, oracle g, fold `Qbar*_v`), unweighted and covariate-weighted;
- each reported stratum score solved (< 1e-9) while every fold's own score is not (> 1e-3);
- marginal = share mixture with the delta-method curve; record fold estimates = mixtures.

Controls that fail: another fold's rule in the derivative (gap > 1e-2); deliberate mutation of
the fit (monkeypatched `learned_rule_treat` returning the full-sample rule for every fold) moves
a stratum estimate off the fold-rule plug-in average (> 1e-4); global share in the curve leaves a
nonzero curve mean (> 1e-4, the plan's unit witness); curve without the stratum share is not the
derivative. I also ran two library mutations by hand: E1's global-share curve and unstratified
solving weights each fail 3 to 4 tests of the new module.

Support law (RM30 `non_exceptional`, n = 400, V = 5, three strata from W1): fold-average
identity and experimental label for rows / weights / blip learner; the weights move every stratum;
W-i1 per stratum under `repeats=3` (point bit for bit, curve exact, variance rebuilt, splits
distinct) and the mixture identity of the mean; band built under `repeats=2`; study fit equals
engine fit with stratum parameter keys; refusals (clusters at engine and `identify`, fold
targeting, OVB for every name, empty stratum-fold remedy) with NeverFit learners; cluster and
bound remedies fit as written; save/load and dumps/loads bit-equal; frozen replay bit-equal;
`refute(random_common_cause)` and `simulated_confounding` on a stratum alias.

## Proposed study cell (not declared)

Name suggestion: `learned-rule-strata` (or a cell family inside the X28 study's successor; the
E1 study `fold-evaluated-strata` is running and is not touched).

- Law: reuse E1's law module `tests/studies/_fold_evaluated_strata_law.py` read-only (import
  `draw`, `stratum_of`, `EDGES`/`SHARES` 0.2/0.35/0.45, `outcome_learner`, `drop_w1_learner`,
  `learner_of`, `q_bounds_of`). Binary settings use RM30's logistic learner, whose plug-in rule
  is the rule the RM30 harness refits. Prefer the binary outcome with a blip that changes sign
  inside a stratum but meets C3 (not exceptional): E1's `binary` blip `0.1 - 0.3 W1` is zero
  at `W1 = 1/3`, inside stratum 2 `[0.1, 1]`, so stratum 2 holds the rule's boundary and
  strata 0 and 1 are (asymptotically) treat-everyone; the bounded beta law (`0.1 + 1.5 W1`, zero
  at `W1 = -1/15`, inside stratum 1) puts the boundary in stratum 1. Use both settings so each of
  two strata holds the boundary once. Confirm with a pilot that the boundary stratum's coverage is
  not depressed by weak-margin behaviour (cf. the RM30 `weak_blip` under-coverage).
- Fit: `TMLE(learned_rule=LearnedRule(), cross_fit=True, n_folds=5, cv_evaluation=True,
  targeting_scheme="pooled", simultaneous=False)` with `strata=["S"]`, covariates
  `(W1, W2, S)`, `repeats=1`, rows, unweighted; one weighted cell `w = 1 + 1.5 W2` (varies inside
  strata) as in E1. n = 1,000 primary (E1's pilots recorded no fit failures at V = 5; re-pilot the DataError rate for the
  learned rule because the arm-in-stratum check is the same).
- Truth: data-adaptive, per replicate: `V^-1 sum_v Psi_{s,d_v}(P_0)` with `d_v` refit on the
  fold's training rows (RM30 `_learned_rule_law.fold_rule`, rule L4 check against the fit's
  rule on every validation row), then E1's per-stratum trapezoid quadrature of `Qbar0(d_v(W), W)`
  over `W1` in the stratum interval for each `W2` (weighted by `w(W2)` when weighted). The refit
  design must append `S = stratum_of(W1)` to the grid covariates. Marginal truth = share mixture
  (shares are the interval lengths; weights on W2 leave them unchanged).
- Claims: coverage and SE ratio of the 3 stratum values and the marginal, as one family under
  the arm-pooled predictive rule; budget from pilots at declared n.
- Controls (plan section 3): (i) targeting necessity: untargeted fold-averaged stratum plug-in
  with `drop_w1_learner()` (A and W2 only), which also changes the learned rule; E1 found the
  stratum-blind learner's untargeted biases 2.4 to 27.8 SE, so it will fail; note it measures
  repair of a stratum-blind initial fit. With `drop_w1_learner()` the rule is a function of W2
  only, so the truth harness must refit with that learner (the target moves with the rule).
  (ii) invalid inference: the stratum curve without `1/P_{n,v}(S=s)` (SE shrinks by about the
  share, 0.2 to 0.45), below-band; reuse E1's `unnormalised_se`. (iii) Optional, as in E1: the
  marginal curve without the share term (`share_dropped_se`), only on the bounded law where it
  has power. The global-share mutation stays a unit witness (about 1/n in the curve mean).
- Pilot measurements: rule-L4 refusal rate; DataError rate; rule disagreement across folds in
  the boundary stratum (descriptive); fluctuation convergence.

## Unsure about

- The OVB bound: I refused it on any stratified learned-rule fit rather than admit the marginal
  bound with E1's `fold_evaluated_strata` feature. The marginal point bound is plausibly right
  (the mixture's representer equals the combined one at global shares), but W-n2 has no
  stratified witness, and the stratum bound would need a new restriction. Easy to relax later
  with a witness.
- Lifting the band refusal for learned-rule `repeats > 1`: justified by linearity (the docs
  already said joint operations read the mean curve), but no band study covers it; it reads
  experimental. If the coordinator prefers, it can instead refuse before any learner.
- Stratum display order follows the stratum codes (order of first appearance in the data), e.g.
  `S=1, S=2, S=0`; that is E1's behaviour, not changed here.
- `LearnedRuleRecord.describe()` and `treated_shares` are unchanged (marginal only); per-stratum
  treated shares are not recorded.
