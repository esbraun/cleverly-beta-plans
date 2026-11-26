# Review of X120 plan (a): `longitudinal-survival`

Reviewer: independent plan review, 2026-11-26. Code read at cleverly-tmle `origin/main`
`e671bb7c5`. The eight commits after the plan's `f430d8f1a` touch only `sequential-pricing` and its
tests, with no `src/` change (`git diff --stat f430d8f1a origin/main -- src` is empty). Probes ran
on the local `f430d8f1a` tree with `PYTHONPATH=src`, using the page's own data, design and learners.

## Verdict

**Approve with changes.** The re-check of the findings holds up, N1 is a real defect, and the plan
is sized right. Four findings block: one false method-evidence sentence, one check that cannot
fail, and two gaps in the design and tests of N1. Fix them in the plan before implementation.

## What I confirmed

- **Main-path words.** `scripts/render_for_reader_review.py` gives "PASS; 1974 main-path words of
  2000". It counts markdown prose only, not dropdowns or code (`render_for_reader_review.py:406-424`).
- **LS-S2, code part fixed.** `inference/sparse.py:405-410` (`_IN_SAMPLE_ADVICE`) names
  `Inference(n_bootstrap=199, bootstrap_interval='bca') on a method object`, and
  `methods.py:946` has `bootstrap_interval: Literal["percentile", "bca"]`.
- **LS-U1.** My probe matches the plan to five decimals. `result.contrast` and `RegimeContrast` give
  the same psi, SE and CI for all four differences. Readmission at t=2 is 0.0223, SE 0.0181, CI
  (-0.01367, 0.05732). `result.contrast` reads `experimental`; `RegimeContrast` reads `supported`
  with row `G13.in_sample`.
- **N1.** It reproduces. The `RegimeContrast` fit warns with the same text as the `RegimeMean` fit
  and names `cif_regimen[always, death @ t=1]`. That fit's `estimates` hold only the four
  `ate_regimen` rows, and `diagnostics.influence()` shows them at relative SD 0.043 to 0.092, none
  flagged. The cause is as the plan states. `LTMLE.fit` warns over every estimate it built
  (`longitudinal/estimator.py:6670-6692`). `_estimate_longitudinal` narrows by prefix only
  afterwards (`study.py:8157-8166`). The MOVER link is real: `with_components` is attached at
  `estimator.py:4951-4953` and `:5164`.
- **Other notebooks.** Only `longitudinal-survival.ipynb` stores the warning text in an output. In
  `discharge-to-readmission`, `separable-effects` and `sequential-pricing`, the name
  `SparseInfluenceWarning` appears in source only, in cells that silence the warning. The pricing
  callback counts warnings by category, not by text (`tutorial_semantics/sequential_pricing.py:959`,
  `:1110`). Its "82 of 200" and the other counts stay true under a wording-only change.
- **Roadmap anchors.** F13, F16 and X82 exist (`docs/roadmap.md:2151`, `:2230`, `:1612`). The
  refusals match the code. The simulated-confounding replay refusal cites F13
  (`sensitivity/_simulated_confounding_longitudinal.py:50-86`). The E-value refusal cites F16
  (`sensitivity/evalue.py:676-686`). The eliminated fit's E-value refusal also cites F16
  (`evalue.py:654-665`).
- **Dispositions.** LS-P1 is fixed by the guide change: `example-notebooks.md:116` and `:132` now
  let "Try to break the result" open Go deeper (the plan cites :119 and :135). LS-U2 is fixed: the
  `balance` cell prints `covariate_balance(...).average(over="history")`. LS-S3, S4, S6, P2, P3 and
  P4 are unchanged on main, as the plan says.
- **LS-S5.** The remaining collisions are `technical-reference/longitudinal-tmle.md:47` and `:264`,
  and `discharge-to-readmission.ipynb:1851`. The other uses are descriptive, so the plan's split is
  right.
- **Rule truth, numerically.** I ran a 4,000,000-draw Monte Carlo of the competing law with
  `d2 = 1{L2 > 0}`. Readmission ("relapse") at t=2 under the rule is 0.25245 (MC SE 0.00006). The
  static truths are `always` 0.24669, `(1,0)` 0.28037 and `never` 0.24434. So the rule-minus-never
  difference is +0.81 per 100 (the plan's estimate is +1.8, SE 1.8). For death at t=2 the rule gives
  0.07635 against `never` 0.21085, a difference of -13.4 per 100 (estimate -13.0). These figures
  support the "interval covers truth" narration.

## Findings

### 1. BLOCKING: the method-evidence gap sentence is false for the `eliminate=` study

The plan's text is at `plan-a.md:292-293`: "every study gives the method the exact offer and
enrollment probabilities and none fits them from data as this page does". That holds for the
ordinary and cross-fitted competing-risk studies. Each lists "exact treatment and censoring
probabilities" in "What was compared"
(`method-evidence/ordinary-competing-risk-longitudinal-tmle.md:20`,
`cross-fitted-competing-risk-longitudinal-tmle.md:26`). The eliminated study fits every nuisance:
"Every nuisance is a saturated cell mean, the nonparametric model on these supports"
(`method-evidence/eliminated-competing-events.md:28-30`, and `_support_rows.py:6357-6362`, "Every
nuisance in the study is a saturated cell mean on a discrete law, n = 16,000").

Fix: write the gap per row. The two competing-risk studies use exact mechanisms. The eliminated
study fits saturated cell means on a discrete law at n = 16,000, so it does not cover logistic
models on continuous covariates at n = 4,000 (`_support_rows.py:6359`: "a flexible learner, a
continuous covariate and another n rest on the theory alone"). The table row at `plan-a.md:289`
already says this, so the gap sentence must not contradict it.

### 2. BLOCKING: LS-U3's in-sample calibration slopes are 1 by construction

The four mechanism models are logistic regressions fitted on all rows. For an unpenalized logistic
MLE, the score equations Σ(y − p̂)x = 0 make the recalibration fit of y on logit(p̂) return
intercept 0 and slope 1 exactly. That follows from Σ(y − p̂)·x'β̂ = β̂'Σ(y − p̂)x = 0. The probe values
of 1.0006, 1.0050, 1.0015 and 1.0082 differ from 1 only through sklearn's default L2 penalty
(C=1.0). `mean_predicted` and `mean_observed` agree to 1e-5 for the same reason.

As a result:
- The planned callback assertion "each slope within 0.05 of 1" (`plan-a.md:333-335`) cannot fail.
  It is the kind of check CLAUDE.md "Scientific changes" warns against: blind to the thing it claims
  to test.
- The reading "a slope near 1 means predicted chances match observed rates on average"
  (`plan-a.md:213-216`) is true as a definition. On this fit, though, it tells the reader nothing,
  so printing it as a check misleads. `example-notebooks.md:277` already warns that an in-sample
  slope near 1 does not show a model is correct. Here it does not even show calibration.

Fix: waive LS-U3 on the main path with that reason, and keep the 40 words. If the model checks
matter, print them in the `crossfit` lesson instead. There `CrossFitting()` fits the offer and
enrollment models out of fold, so `report("nuisance_models")` rows with `evaluation` `out_of_fold`
are informative. Assert there that `evaluation` is `out_of_fold`. If the main-path print is kept
anyway, the reading must say the slope is 1 by construction for a logistic model fitted on these
rows.

### 3. BLOCKING: N1 must draw readers from `components` only, and must cover the mirror case

The plan says readers come from "the reported contrasts whose `components` (or contributors)
include it" (`plan-a.md:69-70`). It renders them as "whose interval ate_regimen[...] reads". Only
a bounded contrast's interval reads its levels, through MOVER on the attached components
(`estimator.py:4950-4953`). An unbounded contrast carries no components, and its interval comes
from its own curve. Naming a reader from `contributors` there would put a false sentence into a
library message.

Required changes:
- Readers come from `estimate.components` only.
- A flagged unreported row with no reader says only that the fit does not report it.

Two unreported-row cases are left open by the plan:
- **The mirror case.** A `RegimeMean` study fit also builds the unreported `ate_regimen` rows (the
  plan's own side note at `plan-a.md:93-95`: "cover all 12 rows"). A flagged contrast there has no
  reported reader, and today's text names it unchanged.
- **The restricted-horizon filter.** `_estimate_longitudinal` also drops risks at grid times added
  only for restricted means (`study.py:8167-8174`). Passing only the target's "prefixes"
  (`plan-a.md:71-73`) does not tell the engine those rows are unreported.

Pass the engine the reported-name set, or a predicate the study computes, not the prefixes.
Alternatively, have the study emit the warning after narrowing. An engine attribute fits the
existing pattern: `_record_support` and `_frozen_folds` are private attributes that
`_refit_template()` copies (`estimator.py:8704-8717`). State what refits made through
`contrast_fit.diagnostics.refute` print.

Tests (`plan-a.md:83-89`) need three additions to meet the nonzero-witness rule:
- (1) must also assert that the text does **not** name the three other contrasts, the readmission
  rows and death at t=2. Otherwise an implementation that lists every contrast as a reader passes.
- A unit case on `warn_sparse_influence` with a synthetic report where a **reported** row is
  flagged. It renders as today, with no "does not report".
- A case with an unbounded, continuous-outcome contrast. A flagged level is named as unreported and
  no reader is claimed. This is the mutation control for "components, not contributors".

Also name `tests/unit/_longitudinal_repeats_golden.py:159,238,287,366` and
`test_longitudinal_repeats.py` as the regression evidence for the direct-`LTMLE` path (test 3).
Those goldens hold today's exact warning texts from direct `LTMLE(...).fit` calls
(`_longitudinal_repeats_support.py:89-370`), so they must not change.

### 4. BLOCKING: the new Go-deeper fits will print the warning, and the plan does not say what happens to it

The `crossfit` and `rule` fits both include the `always` regimen, so the flagged
`cif_regimen[always, death @ t=1]` level is very likely flagged again. The cross-fitted fit would
print `_CROSS_FITTED_ADVICE` (`sparse.py:419-424`). After N1, both print the new text to stderr in
stored outputs, which the freshness test compares. The plan silences the warning in `contrasts`
with a comment (`plan-a.md:170-172`), but says nothing for these two cells. Decide per cell:
silence it with a one-line comment, as `contrasts` does, or read it. The cross-fitted advice says
no validated interval exists for this regime, so it needs a reading if left visible.

### 5. NON-BLOCKING: keep the survival-curve study in the method-evidence table

The current `method-evidence` cell links `ordinary-survival-curve-longitudinal-tmle.md`. That
study runs on this page's hazards with both events merged. Its dynamic plan is "continue after
initial treatment when L2 is positive" (`ordinary-survival-curve-longitudinal-tmle.md:17`), the
same rule as the new needs lesson. The plan's three-row table (`plan-a.md:286-290`) drops it
without a reason. `example-notebooks.md:137-138` says to drop a claim only when it is redundant or
false, and to record why.

Keep it as the row "same law, events merged, same L2 > 0 rule". It is the closest evidence the
rule lesson has. It also gives a free independent test of the new truth: `competing_rule_truth`
for relapse plus that for death must equal `dynamic_survival_truth()`
(`tests/studies/canonical_ltmle_survival.py:197`) to about 1e-10. The two laws share hazards
(`datasets/longitudinal.py:787-789`). This is stronger than the "strictly between" witness. My
Monte Carlo shows the sign of the a2 effect on the readmission integrand flips on about 3% of the
mass, so "strictly between" holds here only numerically, not by theory. Say so in the test
comment.

### 6. NON-BLOCKING: the bootstrap lesson should bootstrap the reported contrast

The plan refits the `RegimeMean` and reads the BCa interval of the flagged level
(`plan-a.md:274-282`). The level is not in the conclusion. What the flag can move is the interval of
`ate_regimen[always vs never, death @ t=1]`, through MOVER. Refitting the `RegimeContrast` with
`Inference(n_bootstrap=199, bootstrap_interval="bca")` would give a reading that adds to the
conclusion: whether the day-30 death difference stays away from zero under BCa. That meets the
checks rule (`example-notebooks.md:333-335`). Probe that it runs and its time before committing to
it.

For the label, borrow from `user-guide/longitudinal.md` "Bootstrap for sparse regimens" (`:619-662`;
BCa is `supported` only for `G46` rows at three to five decisions) and link it. Do not restate it.

### 7. NON-BLOCKING: the 2,000-word arithmetic adds up but leaves about 10 words of slack

The additions (+150) and trims (-135) give about 1,990, which matches. Three cautions:
- The `estimate-heading` "-40 (the learner list)" trim must keep "`pseudo_learner` ... must be a
  regression model". That is a requirement the reader needs for their own data (R7; the guide's "a
  limit that the reading must name").
- `identify-reading` -25 must keep all four conditions.
- With finding 2, LS-U3's +40 goes away, which is the real margin.

Name a second fallback cut besides the `failure-reading` clause, for example a shorter
`contrasts-reading` "Every interval contains its true value" sentence. The estimates of ±10 words
per cell can easily total more than 10.

### 8. NON-BLOCKING: the "Where to go next" section names must exist

`user-guide/longitudinal.md` has no heading "Longitudinal MSM projections" (`plan-a.md:159`, carried
over from the review). The trend-line section is "Summarize several plans with a trend line"
(`user-guide/longitudinal.md:1167`). For time-to-event curves it is "Summarize the risk curves with a
trend line" in `survival.md`, which that section links. Use real headings: rule R14 names sections
in words, and readers will search for them.

### 9. NON-BLOCKING: write the rule in plain code in the notebook

`rule_arm_at_node_two` (`plan-a.md:243`) is a dataset-internal helper documented for
`make_longitudinal`'s `RULE_LABEL` (`datasets/longitudinal.py:124-137`). A reader copying the cell
should see `lambda history: (history["identified_needs"] > 0).astype(float)`. The callback and the
truth test can still use the helper.

### 10. NON-BLOCKING: the cross-fitted lesson must follow the comparison rule and name the fold gap

Under `example-notebooks.md` "Comparisons" (`:163-173`), name the mechanism before the output. Here
it is whether a more flexible outcome model moves the estimate when the offer and enrollment models
are already right. The reading must not suggest one draw shows the method's property.

The `G13.cross_fitted` study used five folds, intercept-only working regressions and exact
mechanisms (`cross-fitted-competing-risk-longitudinal-tmle.md:21-27`). The page uses ten folds,
spline learners and estimated mechanisms. Put that gap in the method-evidence row, not just
"another law".

### 11. NON-BLOCKING: the docs-impact routing list is incomplete

`plan-a.md:377-379` expects study.py, inference/ and datasets/. `tests/docs_map.py` also routes:
- `longitudinal/estimator.py` to the area "longitudinal TMLE", which owns
  `technical-reference/longitudinal-tmle.md` and `user-guide/longitudinal.md` (`docs_map.py:436-457`).
  Check "Bootstrap for sparse regimens" there, which describes when the warning fires.
- `datasets/__init__.py` (the new export) to "subpackage exports", with `docs/api/index.md` and the
  guard `tests/unit/test_documentation_api.py` (`docs_map.py:199-204`).
- `inference/*` to "inference statuses and intervals" (`technical-reference/inference.md`,
  `docs_map.py:283-289`).
- `datasets/longitudinal.py` to "survival and longitudinal laws", whose `see` is this notebook.

`user-guide/assessment.md:266-267` also mentions the warning. Add `pytest -q
tests/unit/test_docs_map.py tests/unit/test_documentation_api.py
tests/unit/test_longitudinal_repeats.py` to the targeted checks. `PRELUDES` does not apply:
tutorials are excluded (`test_documentation_runtime.py:373`).

### 12. NON-BLOCKING: provenance

No study is regenerated, which is right. N1 changes text only and `competing_rule_truth` is new and
unused by any study. Python module hashes in manifests are not gated (CLAUDE.md "Tests and
tooling"), and no container or R-runner file changes. Say in the PR body that no
`provenance-revisions.md` entry is needed and why. `tests/canonical/point_survival_curve/run.log`
holds old warning texts; it is a run record, not a gate, so leave it.

### 13. NON-BLOCKING: a guide rule now conflicts with the headline route

`example-notebooks.md:279` says "Compare two estimates from one fit with `result.contrast(...)`".
LS-U1, and SE-S5 in part (c), deliberately move headline differences to `RegimeContrast` because
`result.contrast` reads `experimental` ("Row G13.in_sample licenses no derived estimate"). Report
this to the coordinator with the other two side notes. The rule should say: use a typed contrast
estimand when one exists, and `result.contrast` for combinations no estimand holds.

### 14. NON-BLOCKING: small corrections

- The rationale for the `sensitivity-heading` sentence should match the code. The E-value and
  bound refusal is "no longitudinal sensitivity derivation ... per-period latent law for a
  sequential g-formula target" (`evalue.py:676-681`). "No derivation covers a fit with two
  decisions" is an acceptable plain gloss. The F13 replay reason for this fit is the covariate
  measured after the first node (`_simulated_confounding_longitudinal.py:64-69`). "Needs one
  decision held over time" is fine.
- The rule lesson's "share of offers saved": in the simulation about 78% of patients offered at
  discharge have needs above zero (my Monte Carlo, `L2 > 0` under `a1 = 1`). The rule withholds the
  day-31 offer from only about a fifth. Make the printed observed share say that plainly. It is
  the number a manager reads.

## The plan's open questions

1. **N1 scope.** Wording only, as recommended, with the changes in finding 3: readers from
   `components`, the mirror case, and the reported set rather than prefixes. Leave a follow-up for
   flagging by the contrast's own curve.
2. **Bootstrap lesson or one sentence.** Keep the lesson, but bootstrap the `RegimeContrast` and
   read the day-30 death difference (finding 6). If that does not run cleanly, use one sentence
   naming the runnable refit.
3. **Rule truth.** Agree on a standalone `competing_rule_truth`. Add the identity test against
   `dynamic_survival_truth()` (finding 5).
4. **Cross-fitted learners.** Agree on splines (deterministic, about 1.4 s, no
   `HARDWARE_SENSITIVE_CELLS`). Use this lesson for the out-of-fold model checks (finding 2), and
   decide what to do with its warning (finding 4).
5. **LS-S5 in `discharge-to-readmission.ipynb:1851`.** Agree: hand it to part (b).
6. **Side notes.** Agree: route them to the coordinator, and add finding 13. The band-block defect
   (`study.py:3742`, `_narrow_bootstrap`, `_narrow_bands`) is the same "unreported engine rows"
   root as N1. If the coordinator assigns it here, fix it in the same commit as N1, which then
   computes the reported set anyway.
