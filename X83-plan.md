# X83 plan: DR-TMLE reduced-regression fold leak (rev 2)

Status: rev 2, after the Opus medium review (`X83-plan-review.md`, verdict "fix then implement")
and the prototype probe the review asked for (F4). Owner: cloud aatzp5. X21 (AdaptiveIPTW,
thread cmsg_01SGEzGjUnRawkmyRzYxJfL9TUizRaHsTzcorrmbLWc6BF) uses the same construction in its own
estimator. DR-TMLE builds its slabs on its own `_Companion` carry machinery (review F22), so
neither row waits on the other. Shared code: `InnerDesigns`, `fit_inner_designs`, and the slab
prediction in `reduced.py` (cleverly-tmle branch `claude/project-thread-aatzp5`).

Sources: `X21-red-cell-diagnosis.md` (plans branch `claude/project-thread-alognj`, 20913b87);
cleverly-tmle main 8e5dd02e (`reduced.py`, `_nuisance.py`, `targeting.py`,
`fluctuation/mechanism.py`, `fluctuation/iterative.py`, `drtmle.py`, `composite.py`,
`_support.py`, `_support_rows.py`, `tests/studies/support_cases.py`,
`docs/technical-reference/dr-tmle/targeting.md`); probe code and per-draw outputs in
`reviews/x83/` (`probe.py`, `run*.sh`, `p1/*.csv`, `ident.py`, `exits.py`).

## 1. The defect

Under `cross_fit=True`, fold `k`'s reduced regressions (`qr`, `gr1`, `gr2`) must be functions of
the fold-`k` complement, so that fold `k`'s empirical-process term has conditional mean zero. Two
channels break that in shipped code.

| channel | where (main 8e5dd02e) | what reaches fold `k`'s prediction |
| --- | --- | --- |
| C1 initial designs and targets | `_pooled_column` (`reduced.py:997-1010`), the shipped default `pooled` | fold `k` trains on rows `j` in fold `m != k` at `g^(-m)(W_j)` and `Y_j - Qbar^(-m)(W_j)`. Those models saw fold `k`. |
| C2 tilt covariates | bare carries (`mechanism.py:121-150`, `iterative.py:65-75`), passed at `targeting.py:1935-2141` | the shipped `nested` construction tilts its leave-two-out arrays along the **production** covariate of row `j`, which fold `m`'s reduced models built after training on fold `k`. Three covariates: the priming equation (8) along `1/g*`, equation (10) along `H_2` (`gr1`, `gr2`), equation (9) along `Qr/g*`. |

`nested` closes C1 and leaves C2 open. `pooled` leaves both open.

## 2. Measurements (probe P1)

Law and fit: the registered `canonical-drtmle` ones (`draw_scenario`, `_learners`,
`FixedFoldDRTMLE`, GLM primaries, GLM reduced learners, ten folds, `update_order="drtmle"`,
univariate reduction), paired on the same draws. "In sample" is `cross_fit=False`. With GLM
primaries the in-sample fit has no fold leak and its own `O(p/n)` terms, so it is a reference,
not the truth. Standardized bias is over the construction's own Monte Carlo SD; MC error of a
standardized bias is 0.05 (R = 400) or 0.071 (R = 200); coverage MC error about 0.011 (400) and
0.015 (200). Paired differences are over the in-sample (or the second construction's) SD.

### 2.1 Marginal readings

| scenario, n, R | construction | ate bias | ey0 bias | ey1 bias | ate SE ratio | ate coverage | s per fit |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `treatment_correct`, 2,000, 400 | pooled | +0.339 | -0.247 | +0.216 | 0.947 | 0.915 | 2.8 |
| | nested | +0.125 | -0.091 | +0.083 | 0.975 | 0.943 | 3.5 |
| | foldwise | +0.134 | -0.099 | +0.085 | 0.969 | 0.950 | 3.6 |
| | in sample | +0.049 | -0.023 | +0.044 | 1.023 | 0.960 | 0.4 |
| `outcome_correct`, 2,000, 400 | pooled | +0.116 | -0.060 | +0.093 | 1.027 | 0.950 | 2.0 |
| | nested | +0.028 | -0.010 | +0.026 | 1.034 | 0.955 | 3.4 |
| | foldwise | +0.027 | -0.018 | +0.017 | 1.033 | 0.950 | 2.9 |
| | in sample | -0.012 | +0.012 | -0.004 | 1.044 | 0.948 | 0.4 |
| `treatment_correct`, 8,000, 200 | pooled | +0.108 | +0.001 | +0.140 | 0.975 | 0.945 | 2.6 |
| | foldwise | -0.018 | +0.147 | +0.118 | 0.991 | 0.955 | 5.0 |
| | in sample | -0.034 | +0.165 | +0.124 | 1.096 | 0.955 | 0.7 |

### 2.2 Paired differences (ate, SD units, ± MC error)

| scenario, n | pooled - foldwise | nested - foldwise | foldwise - in sample | pooled - in sample |
| --- | --- | --- | --- | --- |
| `treatment_correct`, 2,000 | +0.227 ± 0.025 | -0.005 ± 0.014 | +0.091 ± 0.018 | +0.326 ± 0.028 |
| `outcome_correct`, 2,000 | +0.091 ± 0.010 | +0.001 ± 0.009 | +0.039 ± 0.011 | +0.129 ± 0.011 |
| `treatment_correct`, 8,000 | +0.130 ± 0.030 | not run | +0.014 ± 0.025 | +0.156 ± 0.039 |

ey0 and ey1 follow the same pattern (`reviews/x83/p1_all.log` and the CSVs).

### 2.3 Reading

1. **C1 is the defect that matters.** On the registered law the shipped default carries a bias
   of +0.33 SD against the in-sample reference at n = 2,000 (`treatment_correct`), and its ate
   coverage is 0.915. The term halves from n = 2,000 to 8,000 in SD units (+0.326, +0.156), so
   the bias is `O(1/n)`: second order, as `targeting.md` argues, and large at the sizes the
   studies use. It contradicts the sentence "at or below what a redrawn fold split moves".
2. **C2 is not measurable on this law.** `nested - foldwise` is -0.005 ± 0.014 and
   +0.001 ± 0.009. Foldwise closes C2 by construction; the plan keeps it for the theory (section
   3.2) and pins it structurally in unit tests (section 6), not in a study.
3. **Foldwise converges to the in-sample reference.** `foldwise - in sample` falls from +0.091
   to +0.014 between n = 2,000 and 8,000. The n = 2,000 gap is consistent with the smaller
   training sets ((K-2)/K for the reduced regressions) and the in-sample fit's own terms.
4. **The registered RM18 red cells.** RM18 read the `canonical-drtmle` one-wrong cells as a bias
   shared with R `drtmle` (`shared` / `mixed`, `tests/diagnostics/rm18_one_sided_bias/readings.csv`).
   R's `cvFolds` is the pooled construction, so a shared bias is what the fold leak predicts.
   The re-read is part of this row (section 7.4).
5. **A degenerate law is not a C2 witness (review F5, tried and rejected).** A data-independent
   wrong `Qbar` with the oracle `g` (`c2only` in `probe.py`) makes `gr2` identically zero, so
   equation (10) is near-singular. There the three constructions differ by about 0.1 SD at both
   n = 2,000 and 8,000, and both cross-fitted ones have SE ratio 0.87 to 0.92. That is the
   near-singular solve the docs already describe, not a leak (`p1/r_c2only_*`, `p1/n8k_c2only_*`).

Convergence: all fits exited on tolerance in the `exits.py` spot check; foldwise takes more
rounds than pooled on some draws (8 to 28 against 7 to 27).

## 3. The construction

### 3.1 Definition (implemented as a prototype on the branch, commit a05f2c1b)

Slab `k` is `InnerDesigns` entry `k`: at fold-`k` rows the production arrays `Qbar^(-k)`,
`g^(-k)`; at rows of fold `m != k` the leave-two-out arrays `Qbar^(-k,-m)`, `g^(-k,-m)`. Every
array in slab `k` comes from a model that never saw fold `k`. In every round:

1. Fold `k`'s reduced regressions train on slab `k`'s training rows (design and target from the
   slab) and predict at every row of slab `k` (`fit_reduced` returns these as one `ReducedSet`
   per fold, `InnerDesigns.reduced`).
2. Each fluctuation solves its pooled `epsilon` on the production rows, unchanged.
3. Every slab is tilted at that `epsilon` along the covariate built from that slab and fold
   `k`'s reduced regressions (`_Companion.slabs_of`, the `_Companion` carries at the fitting
   rows, with the fit's own stratum blocks).

The production arrays equal the own-fold slab rows at every refit (checked to 0 on two draws by
`reviews/x83/ident.py`). So the estimate, the influence curve and every reader keep their shapes.

### 3.2 Argument

Given the history of pooled `epsilon` values `e` (dimension at most `max_outer` x equations x
arms x stratum blocks; the random round count makes the class a finite union), slab `k` and
fold `k`'s reduced regressions are functions of the fold-`k` complement. So term [B] of
`targeting.md` is zero, and condition (S) is not needed. Term [A] then needs:

| condition | content |
| --- | --- |
| (E-eps) | given the complement, the class `{h_k(.; e)}` of fold `k`'s reduced-regression contributions indexed by `e` has bounded entropy at `P_0` |
| (C) | `e_hat = O_p(1)` |
| (L2) | `L_2` consistency of `h_k(., e_hat)` at the targeted state (Theorem 1's premise, stated here) |

With these, the conditional Donsker step (van der Vaart 1998, Lemma 19.24) gives term [A].
(E-eps) follows from (E) by composition with the smooth tilt family, and needs entropy only at
`P_0` because the design map is fixed given the complement. So it is weaker than (E) plus (S).
Learners outside (E), such as forests, stay outside. Zheng and van der Laan (2010) is cited for
the pooled-`epsilon` structure only: there the fold fit is a parametric submodel, here the
covariates are learner refits, and (E-eps) is the extra assumption no cited result proves.

Second-order terms the construction keeps (review F10, F11):

- Fold `k`'s reduced models predict in sample at slab `k`'s training rows (to build the slab
  covariate there) and out of sample at fold-`k` rows. In each one-wrong regime the scores of
  equations (9) and (10) have mean zero at the consistent nuisance, so their `epsilon -> 0`;
  equation (8)'s covariate `1/g` reads leave-two-out primaries only. Second order.
- The `(K-2)/K` against `(K-1)/K` training sizes enter as a difference of two cross-fitted fits of
  one nuisance times the error of the consistent one. Second order. At `K = 3` the leave-two-out
  fits use a third of `n`.

### 3.3 Rejected alternatives

| option | why not |
| --- | --- |
| in-sample slab (`g^(-k)`, `Qbar^(-k)` at every row) | at training rows these are in-sample predictions and `qr`'s target an in-sample residual; for an adaptive learner that is a first-order covariate shift (`InnerDesigns` docstring). X21 also moved to leave-two-out. |
| keep `pooled` and correct the claim only | measured `O(1/n)` bias of 0.33 SD and coverage 0.915 on the registered law at n = 2,000 (section 2) |
| `nested` (C1 only) | equal to foldwise on the registered law, but its slabs carry fold `k`'s data after the first tilt, so the conditional-mean-zero argument fails. Same cost as foldwise. Removed. |
| `targeting_scheme="fold"` | a different estimator, refused for want of a derivation |

### 3.4 Cost

Measured with GLM learners (section 2.1): foldwise 3.6 s and 2.9 s against pooled 2.8 s and
2.0 s at n = 2,000; 5.0 s against 2.6 s at n = 8,000. The initial fit costs `K` times the primary
fitting. Before the PR: time one fit at the default learner library at n = 2,000 per construction
and measure the saved-artifact size (`InnerDesigns` with slabs adds `2K` primary copies plus `K`
reduced sets; review F15). Both numbers go in the docs. Dropping the slabs from the saved result is
not possible without losing `retarget`; the docs state the trade-off.

## 4. API and scope (review F1, F2, F12 to F14, F19 to F21, F23)

| item | decision |
| --- | --- |
| `reduced_crossfit` | `"foldwise"` (default) or `"pooled"`; `"nested"` removed with its tests and docs. `DRTMLEMethod.reduced_crossfit` default flips too, pinned by a signature test (F14). |
| `"pooled"` | kept as the R `drtmle` `cvFolds` parity construction. Rows and docs label it "R `drtmle` `cvFolds` parity; fold leak measured (X83)". No longer called a diagnostic keyword (F19). |
| `cross_fit=False` | single-fold in-sample path, so the keyword has no effect; `DRTMLE._foldwise()` is false and both settings run one path. The default in-sample fit is bit for bit main (F21). |
| in-sample composite and randomized missing-outcome routes | cross-fitting is refused on both before these gates, so the `reduced_crossfit != "pooled"` refusals are removed; only `evaluation=` stays refused (`COMPOSITE_EVALUATION_REFUSAL`, roadmap X50; X62 on the MAR route) (F1). |
| support key | records `"foldwise"` only when a guarded cross-fitted fit builds the slabs, else `"pooled"`, so in-sample rows D06 to D10 keep their keys (F2). |
| truncation curve / retarget | the refusal compares the effective construction with `nuisance.inner is not None` and only for guarded cross-fitted fits, so the default in-sample curve runs (F12). Test that a foldwise retarget stays foldwise. |
| `n_folds < 3` | foldwise refuses before any learner (`CapabilityError`, `INVALID_DECLARATION`), naming `n_folds=3` and `reduced_crossfit="pooled"`. Extend `refuse_untrainable_stratum_folds` to the leave-two-out complements (arms, strata, clusters) (F13). |
| `targeting="one_step"` with a guard, cross-fitted | refused by name, `ONE_STEP_FOLDWISE_REFUSAL`, naming `targeting="iterative"` and `reduced_crossfit="pooled"`; the solver backstop stays (F20). |
| missing-outcome five-regression fit | in-sample only, so C1 does not arise (F23). |
| `evaluation=` companion, strata, clusters, repeats, arms, bivariate reduction, `update_order="benkeser"` | covered by the slab path (strata through the stacked companion design and `_stratified_column`, clusters through `groups=`, each repeat builds its own slabs). Each gets a unit test. |

## 5. Shared construction with X21

X21 adopted leave-two-out training designs plus per-fold tilts (thread message 2026-10-22 04:46Z).
DR-TMLE implements the tilt with `_Companion`, which AdaptiveIPTW does not have; X21 writes its own
slab tilt in `iptw.py` and may reuse `fit_inner_designs` and the slab prediction of
`_nested_column`. Whichever row merges second merges main and resolves.

## 6. Tests (review F7, F16, F17, F24)

| test | what it pins |
| --- | --- |
| production identity | own-fold slab rows equal the production `Qbar*`, `g*`, `qr`, `gr1`, `gr2` at every refit, both update orders, univariate and bivariate, strata and companion fits |
| fold-perturbation witness | perturb fold `k`'s `A` and `Y` (not `W`), replay the recorded `epsilon` history, and compare fold `k`'s fitted reduced functions on a fixed design grid: exact equality. A factored slab-advance function `(slab, fold-k models, epsilon) -> slab` is tested directly. |
| mutation controls, one per covariate | restore the production `1/g*` (priming), `H_2`, `Qr/g*` in turn for the slabs: each fails the witness at the first refit it reaches. Restoring the pooled initial design fails at round 0. |
| C2 non-vacuity | `TestADataIndependentPrimaryLearnerMakesTheTwoConstructionsAgree` flips: with data-independent primaries pooled and foldwise share every initial array, and they must **differ** after the first tilt (C2 is the only difference). |
| refusals | `n_folds < 3`, one-step, composite and MAR `evaluation=` only, by reason code |
| bit for bit | `pooled` reproduces main exactly; default in-sample fits (complete, composite, MAR) reproduce main exactly |
| support key | default cross-fitted guarded fit keys `foldwise`; in-sample keys unchanged |
| existing modules | `test_drtmle_crossfit.py` rewritten for foldwise; `test_drtmle_fit`, `test_fold_policy_rules`, `test_known_treatment_mechanism`, `test_outcome_by_arm`, `test_refusals_before_the_nuisance_fit`, `test_stratified_drtmle_exact`, `test_summary_and_message_accuracy`, `test_support_key`, `test_treatment_covariates`, `test_reduction_alternation`, `test_reduced_regressions`, `test_oracle_reductions` updated |

## 7. Studies (review F3, F17, F18)

### 7.1 What moves (grep of every DR-TMLE fit in `tests/studies/` and `support_cases.py`)

| study | DR-TMLE fit | moves? |
| --- | --- | --- |
| `canonical-drtmle` | pinned `pooled` (`canonical_drtmle.py:380`), R parity | no |
| `canonical-multi-arm-drtmle`, `multi-arm-drtmle-properties` | pinned `pooled` | no |
| `canonical-stratified-drtmle`, `stratified-drtmle-properties` | **not pinned** (`fit_cleverly` passes nothing, F3a) | pin `pooled` first (R parity); then no |
| `clustered-unequal-cvtmle` (D04) | default, `cross_fit=True` | yes |
| `clustered-few-cluster-tmle` (D05, `drtmle_crossfit`, 5 folds) | default | yes |
| `drtmle-one-wrong` cell `q_wrong_g_glm_cf` (second D01 case) | default | yes |
| all in-sample DR-TMLE studies | `cross_fit=False` | no (key only, normalised) |

"Nothing else moves" is shown by the A/B replay (`replay_committed ... compare --rtol 0`) at the
branch head.

### 7.2 Reruns

`clustered-unequal-cvtmle`, `clustered-few-cluster-tmle` and `drtmle-one-wrong` get
`reduced_crossfit` written into their configuration and are rerun at foldwise, each under a fresh
declaration after the pre-queue design review. Support rows D04, D05 and the D01 one-wrong case
then describe the foldwise default.

### 7.3 New study `drtmle-foldwise` (Python only, gating)

Carries the foldwise default for the stacked rows whose registered evidence is pooled R parity
(D01 to D03). Proposed cells, sized at the design review:

| cell | law | role |
| --- | --- | --- |
| `both_correct`, `outcome_correct`, `treatment_correct` at n = 3,000 | Benkeser et al. (2017) Section 5.1 (the `canonical-drtmle` law, draws, folds) | bias, SE ratio, coverage at foldwise (positive) |
| `pooled_minus_foldwise` at n = 2,000, `treatment_correct` | same, paired | **leak control**: gated to exceed a declared margin (P1: +0.23 ± 0.025 SD), so the study fails if foldwise is wired as pooled |
| `multi_arm` | the `canonical-multi-arm-drtmle` law | positive, three arms |
| `stratified` | the `canonical-stratified-drtmle` law | positive, strata |
| `benkeser_order`, `bivariate` | paper law | positive, review F6 |
| `k5` | paper law at `n_folds = 5` | positive, review F11 |
| `adaptive_reduced` | paper law with a capped boosting reduced learner | positive, review F10 |

C2 has no statistical control (section 2.3 (2) and (5)); it is pinned by the unit mutation tests.
Budget from P1 timings: about 3 to 5 s per fit at n = 2,000 to 3,000 with GLMs; the design
review sets R per cell from the pass-probability rule.

### 7.4 Re-read the RM18 cells

Run foldwise on the registered `canonical-drtmle` draws at the registered n (3,000) for both
one-wrong scenarios and for the multi-arm `treatment_correct` cell (inside `drtmle-foldwise`).
Rewrite the RM18 owner text (`red_cells.py:334-346`) and the D01 and D02 limit lines only from
that run, quoting RM18's own wording.

### 7.5 Support rows

D01 to D03 rows keep their pooled evidence with an explicit `reduced_crossfit="pooled"` option
and the limit line "R `drtmle` `cvFolds` parity; fold leak measured (X83)". New foldwise rows
cite `drtmle-foldwise`. D04, D05 and the D01 one-wrong case move with their reruns. The flip,
the new rows and the reruns land in one PR (architecture invariant "Option defaults keep the
shipped code path").

## 8. Documentation

`dr-tmle/targeting.md` "Reduced-regression cross-fitting" (the construction, section 3.2, the
measurements, cost, the removed sentence); the `cvFolds` mapping section (now a non-default
keyword); `drtmle.py`, `reduced.py`, `_nuisance.py`, `methods.py`, `targeting.py`,
`fluctuation/mechanism.py`, `fluctuation/iterative.py` docstrings; `dr-tmle/index.md`,
`supported-estimands.md`, `theorem.md`, `scope-and-refusals.md`, `validation-methods.md`,
`hard-stop-review.md`, `user-guide/results-assessment.md`, `roadmap.md` (F21 entry);
`evidence.md`, the validation grid, the support-row pages. Prose ledger and `nox -s docs`.

## 9. Order of work

1. Plans: this rev and the review commit on the plans branch; plans PR.
2. Code (branch `claude/project-thread-aatzp5`): finish section 4 and section 6, fast suite.
3. Pin the stratified study (`pooled`), write `drtmle-foldwise` and the rerun configurations;
   pre-queue Opus design review; declarations; runner briefs to the coordinator.
4. Runner threads run the studies; this thread reads and registers them, re-reads RM18,
   writes support rows and docs.
5. Opus implementation review, PR, green CI, merge.
