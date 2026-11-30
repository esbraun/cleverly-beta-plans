# Fix-18 default-change plan: a dose second-order candidate in the classifier ratio route's default

Rev 3, 2026-11-29: the decision rule is re-scoped (below, **Decision**). Rev 2, 2026-11-28, answering `default-change-review.md` (revise: 2 blockers, 7 major, 3 minor, 1
nit) and its re-review (revise, minor: 3 major, 2 minor, 2 nits, answered in place). Eric's decision (thread, 2026-11-28 23:07Z): take the targeted second-order candidate
forward as the default, with the n = 2,000 remainder check rewritten as a rate check declared
before the registered study runs. Evidence so far: `plan.md` Stage 4 reading,
`stage4-feasibility-review.md`. Code base: cleverly-tmle main.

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
- **Docs.** The law H paragraphs of `mtp-density-tails.md` and `longitudinal-tmle.md` (#903,
  #907) read a learner's accuracy as evidence about the default. They are cut back to the
  route's construction and its guard, in the same cleverly-tmle PR.

## The change

**What.** When the classifier ratio route at a continuous, vector or mixed node resolves its
classifier from the package default (a `SuperLearner` whose `library` is `None`, possibly inside a
`ScreenedLearner`), the ensemble holds the default library plus two candidates,
`dose_second_order_c1` and `dose_second_order_c100`: logistic regressions, standardized, ridge
`C = 1` and `C = 100`, `max_iter = 5000`, on

- each continuous dose component a_j, centred at its training mean, and a_j²; for two or more
  continuous components, the pairwise products a_j a_k;
- every other column of the stacked design (atom indicators, one-hots of categorical components,
  step columns, history) as h;
- a_j · h and a_j² · h for every such column except a_j's own atom indicators (a · 1{a = atom}
  is a constant times the indicator).

For a dose whose conditional law is a location-scale family, the stacked label's log odds under an
affine policy have this form: linear in the dose for a shift; quadratic for a scale, with the a²
coefficient moving with the history when the scale does (the a² · h block, review 4). Elsewhere
the candidates are two more members the Super Learner weights by grouped cross-validated log loss.
Two ridge levels are chosen by those grouped folds rather than by an inner CV, which would split a
unit's two stacked copies (review 11). Columns grow as O(d · p).

**Where (review 1 to 3).** `classifier_ratio` and `plan_classifier_ratio` gain a keyword
`dose_columns: tuple[int, ...] = ()`, the positions of the continuous dose components in the
stacked design. Only the continuous and vector point-treatment calls
(`interventions/policy.py` `evaluate_by_classifier` on a continuous treatment, `_evaluate_vector`;
`estimators/_nuisance.py:3358`) and the longitudinal continuous and mixed nodes
(`longitudinal/sequential.py` `_classifier_numerator`, `_classifier_numerators`,
`_mixed_node_ratios`, and `ratio_classifier` at `:1864`) pass it; for a mixed or vector node the
indices come from `component_design`'s layout, so atom indicators and one-hots are never squared.
The discrete-treatment path (`_nuisance.py` ~2784 and its planner at `:3433`) passes nothing and
is unchanged. With non-empty `dose_columns`, `ratio_library(learner, dose_columns)` (new, in
`cleverly.learners.library`) unwraps a `ScreenedLearner`, and if the inner learner is a
`SuperLearner` with `library=None` returns a clone whose library is
`_resolve_library(None, task, random_state=sl.random_state)` plus the two candidates, keeping
`n_folds`, `clip`, `meta_learner` and the seed, then rewraps. Any other learner is returned as is.

`library=None` means "the package default", so a user's `SuperLearner()` also gains the
candidates; the `SuperLearner` and `resolve_learner` docstrings say so. The study's
`default_stack()` (`SuperLearner(random_state=0)`) therefore needs no edit. The
`G_classifier_dr_both_wrong` cell's `WithoutW1(default_stack())` is opaque and does not change;
the plan says so rather than wrapping it.

Unaffected by construction: fold-tuned plans, clusters, weights, pickling and replay (the clone is
an ordinary `SuperLearner`); the solver is deterministic, so no seed moves.

**Lasso inner CV (review 11, re-review 3).** Before implementation, check whether the default
lasso's `LogisticRegressionCV(cv=5)` splits a unit's two stacked copies across its inner folds. If
it does, `ratio_library` replaces that member with a grouped version: a wrapper that receives the
Super Learner's unit groups (the route already passes `groups` to group-aware learners) and hands
`LogisticRegressionCV` explicit `GroupKFold` splits as `cv`. It applies where `dose_columns` is
non-empty, so the discrete `ratio="classifier"` path is unchanged. The PR states it; H1 below is
built without it.

**Planned fits.** `plan_classifier_ratio` counts the two candidates when `dose_columns` is
non-empty. `_planned_fits_support.py:176` pins candidate names; continuous-dose default plans gain
the two names. A shared-test edit, pre-approved; the implementation review confirms it adds only
these fits.

**Audit (review 13).** No other registered study fits the classifier ratio route with the default
learner: `mtp-boundaries` uses `DummyClassifier` and `OracleHazard`; `vector-mtp` and
`longitudinal-mtp` use `OracleLogOdds`; `mtp-pricing`, `mtp-pricing-censored` and
`mtp-policy-variance` use `OracleRatio`; `mtp-tuning` uses its boosted learner;
`hazard-mtp` uses `RatioLogistic`. Only `mtp-density-tails` regenerates. Affected estimators:
`TMLE` and every `fit_nuisances` caller with a continuous or vector policy, `LTMLE`, `SDR`.

## Unit witnesses (fast tier, each under 2 s; review 4 and 5)

1. **Analytic recovery.** On stacked data drawn exactly from a heteroscedastic normal dose
   (A | h ~ N(μ(h), σ(h)²), scale policy), `DoseSecondOrder` at C = 100 and at C = 1 recovers the
   analytic log-odds coefficients within a declared tolerance (C = 1 a wider one, for its
   shrinkage). Mutation: deleting the a² · h block fails it.
2. **Cross term.** For d = 2 correlated normal components under a joint scale, deleting a_1 a_2
   fails the recovery.
3. **Route.** `classifier_ratio` on one node-2 draw of the continuous law (n = 2,000), with the
   base library patched to a cheap two-member library (the `counting_default_library` pattern),
   cuts the fitted ratio's mean squared error against `_node_ratio` in A2 in [3.5, 4.4) by at
   least a factor 2 and gives the candidates positive total weight; with a main-terms basis in
   their place the factor fails.
4. **Scope.** An explicit `SuperLearner(library=[...])`, a bare classifier and the discrete
   `ratio="classifier"` path gain no candidate (fit-plan names); a `ScreenedLearner`-wrapped
   default does.
5. **Near-separable stack.** A step column that is 1 only on λ = 1 rows: finite ratios, no
   `ConvergenceWarning`.
6. **Design.** `test_classifier_policy_steps.py`'s `[dose, atoms, steps, H]` contract holds; on a
   mixed node the squared columns are exactly the continuous indices.

Each tolerance and factor is measured on two seeds and two scikit-learn versions before it is
committed, and set with at least twice the observed headroom (re-review 7). End-to-end variance is
left to the study.

## Law H: a second law the location-scale argument does not match

Its own study, `mtp-ratio-second-order`, with decision readings (not gated grid cells; R = 400 is
sized for the decisions below, and a gated grid cell would need about 2,400 draws). It is
declared and run before the local regeneration, so a failure stops the row before 470 CPU-h.

**The law.** W1 ~ Bernoulli(1/2), W2 ~ N(0, 1), W3 ~ Uniform(0, 1). At each node the dose is a
two-component normal mixture, the mixture as a whole truncated to [0, 6] (one normalizing
constant per history): weight expit(0.5 W1 - 0.8 W3) on N(μ1, σ1²) with
μ1 = 2.0 + 0.8 sin(W2) (+ 0.5 A1 at node 2) and σ1 = exp(-0.2 + 0.3 W3), and the rest on
N(μ2, 0.6²) with μ2 = 3.5 + 0.3 W2² (+ 0.3 A1 at node 2). L2 and Y follow the continuous law's
forms with added 0.3 W2 and -0.4 W3 terms. Plans at node 2: natural, `up` (+0.5, held at its
own dose when the move passes 5.5) and `scale` (× 1.25, same hold), as `_up` and `_scale`; no
atom. The law is skewed, bimodal and heteroscedastic, so the true log odds are not quadratic in
the dose.

**Truth and EIF.** ψ by tensor quadrature: Gauss-Hermite in W2, Gauss-Legendre in W3 and in each
dose, split at the truncation edges and the cap preimages (5.0 for `up`, 4.4 for `scale`), as
`_gauss_legendre` splits at `_BREAKS`; checked by doubling every order (agreement below 1e-10)
and by a 10⁷-draw Monte Carlo within 4 of its standard errors. The EIF uses the exact mixture
ratio and exact regressions (one-dimensional quadrature in A2 per row for the first regression).
An oracle classifier feeds the exact log ratio as `OracleLogOdds` does. Each draw records
`ratio_max` and the effective sample size of the node-2 ratio.

**Pilot, declared.** 50 draws of H1 (correct outcomes, current default stack) and H3 (correct
outcomes, oracle) at both 2,000 and 8,000. The law can see the defect if the old default would
fail reading 3's curve at 8,000 with power at least 0.90 (`lawh-study.md`, "Pilot"); the 2,000
gap (0.08 in earlier revisions) is reported. The pilot sizes each arm pair's R reading by reading, and
margins never change (`lawh-study.md`, "Sizing the full run" and "Pilot", which replace this
plan's earlier "raise R if the family is under 0.90"). If the law cannot see the defect, it is
redesigned once and re-piloted. The law is then frozen.

**Arms**, LTMLE, R = 400 each, own seed root, n = 2,000 and 8,000: H1 correct outcomes, current
default; H2 correct outcomes, new default; H3 correct outcomes, oracle; H4 registered-style
learners (`QuasiBinomialGLM`, `LinearRegression`), new default; H5 the same learners, oracle.
About 90 CPU-h (H1, H2, H4 at 70 s and 200 s per fit; H3, H5 seconds), on two cloud runners.

**Declared readings** (review 6 to 9). For the new default X (H2, and H4 for the user-facing
set) against its oracle O (H3, H5) at the same n, on `scale` and `up`:

The tolerance δ = 0.05 comes from user impact: a net excess δ in the variance gives an SE ratio
of 1/√(1+δ) = 0.976 and coverage of at least 0.945 for a nominal 95% interval. It applies to every
arm, and it was chosen after Stage 4's 4c read +0.032 on the continuous law, which is therefore
not a blind test of it; law H is.

1. *Net remainder at both sizes:* (Var(R_n) + 2Cov(P_n D0, R_n))/V, paired with O by draw,
   exceeds O's by at most δ.
2. *Rate:* Var(R_n)/V at 2,000 divided by that at 8,000 is at least 2, with the 99% bootstrap
   lower bound of the ratio above 1. If the share at 8,000 is within 0.005 of O's, the remainder is
   already negligible and the rate passes (re-review 5).
3. *Curve and interval:* median curve / var(D0) within 0.05 of O's; the SE ratio's
   99% bootstrap interval holds 1. Gated at 8,000 only; at 2,000 the curve is reported (**Decision**).
4. *Efficiency at 8,000:* n·V/var(D0) within 0.10 of O's.
5. *Comparative (the default question):* H2 is non-inferior to H1, paired by draw: net remainder
   no larger by more than 0.02; the 99% bootstrap upper bound of |SE ratio(H2) - SE ratio(O)| -
   |SE ratio(H1) - SE ratio(O)| at most 0.02 (re-review 2); coverage no lower by more than 0.02.
   H1 is the pre-change default built as an explicit list (the old library, the old lasso, no
   candidates), so reading 5 covers every change in this row together.
6. Reported: Stage 4's check 1 (Var(R_n)/V ≤ O's + 0.02 at 8,000), coverage with its 99% binomial
   interval, `ratio_max`, ESS.

**Pass probability on the matched law** (Stage 4's 4a, 4b, 4e, 4g, 2,000 bootstrap resamples of
the draws): reading 1 at 2,000 0.99 and at 8,000 1.00; reading 2 1.00; the old check 1 at 8,000
would have passed with probability 0.61, which is why it is now reported. The gated family and
its sizing, with four SE intervals gated at 8,000, are in `lawh-study.md` ("Sizing the full
run").

**Decision.** On H2: readings 1, 3 and 4 at 8,000, reading 2, and reading 5 at both sizes; on
H4: readings 1, 3 and 4 at 8,000. At 2,000, reading 1 stays a gate (a guard against a remedy that
adds variance) on H2 only; H4's net at 2,000 and reading 3 at 2,000 are reported, not gated.
If all gated readings pass, the default change goes ahead to the regeneration. A failure is written up and returned to Eric, not rerun.

**Why reading 3 is not gated at 2,000 (Eric, 2026-11-29 02:01Z, decision card).** The claim the
default change makes to users is that it helps at large n and is no worse than today's default
at small n. Reading 5 tests the second at 2,000 and readings 1 to 4 test the first at 8,000.
This scope was set **after** H2 draws were seen. The round-1 design review's probes (law H
declaration, "Draws of H2 and H4 made before the freeze") found that at 2,000 the node-2 ensemble
mostly picks the grouped lasso, so H2 sits within 0.01 of H1's curve. Two pre-freeze probes on
the matched law and a lognormal proxy, neither of them law H (`stage5/cvread.log`,
`stage5/calread.log`), found no change to the candidate or its weights that removes this. Under
the declared readings, reading 3 at 2,000 was expected to fail (an inference from about five
draws), and it is reported with that disclosure. No margin changes.

**What users are told.** A pass shows that the scale-policy interval is fixed at n = 8,000 and
that the change is no worse than the old default at 2,000. It does not show a fix at 2,000: there
the scale curve is expected to stay about 0.2 below the oracle's. The study page,
`nuisance-learners.md` and the release notes say so.

## The regeneration (`mtp-density-tails`, local queue)

Same laws, seeds, draws and margins as registered: the point-treatment `G_classifier__*`,
`T_classifier__*`, `S_classifier__reported`, `*_classifier_dr` cells (`G_classifier_dr_both_wrong`
unchanged, its learner is opaque), and the longitudinal `LTMLE` and `SDR` default-route cells;
the pilot-only `classifier_*` readings at n = 2,000. Cost about 470 CPU-h plus the candidates'
share (+5 to 10%), about 30 h on 16 local cores. The study has one n and no oracle, so the
readings above do not apply; every row is read under its registered rule. A gated cell outside
its band follows the red-cell procedure (`guide/studies.md`): diagnose, then decide.

## Order

1. Opus re-review of this plan; remediation.
2. The lasso inner-CV check; `DoseSecondOrder`, `ratio_library`, the `dose_columns` hook, the
   witnesses; law H's module with its truth and EIF tests; branch `claude/fix18-default`;
   implementation review.
3. Opus design review of law H's study (precision, the pilot rule, controls); register it.
4. The law H pilot (cloud runner), its reading, the freeze; then the full law H run on two cloud
   runners; the reading.
5. If law H passes: the regeneration on the local queue; registration; docs; the cleverly-tmle PR
   once the Python studies pass; merge on green CI.

**Docs:** `nuisance-learners.md` (the ratio-route default, with the statement under **What users
are told**), `policies.md`,
`longitudinal-plans.md`, `longitudinal-tmle.md`, `point-treatment-tmle.md`,
`scope-and-refusals.md`, `mtp-density-tails.md`, the new study's page (the same statement), the validation grid,
`docs/api` learners, the `classifier_ratio`, `SuperLearner` and `resolve_learner` docstrings,
release notes (the same statement), and the `tests/docs_map.py` area for any new module.

## Rules

No registered margin changes. The law H readings are new and declared here before any law H draw.
The regenerated `scale` rows stay reported; a proposal to gate them goes to Eric only after both
studies pass. Shared-test edits (planned-fit names, the route guard) are listed in the PR body.
