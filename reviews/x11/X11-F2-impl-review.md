# X11 PR F2 implementation review: one learned rule fitted on all rows (part (a))

Reviewed: `git -C /home/user/x11-pr-f2 diff ae3088a 4efc9e3` (commit 4efc9e3 on branch
`x11-pr-f2`, on F1 at ae3088a), against `X11-wave2-plan.md` rev 2.1 section 3 and sections 9 to
11, the plan review (finding 4, Q4, R1 and R2), `CLAUDE.md`, and the implementer's notes
`X11-F2-impl-notes.md`. Reviewer: Opus, 2026-11-01.

## Verdict

APPROVE WITH CHANGES. No blocker. The construction, the target, the variance rule, the scheme
selection and the option C key are right, and the cross-fitted keys and behaviour are unchanged.
The should-fix findings are about remedies and texts that the new scheme makes inaccurate:
the arm-minimum remedy now offers only the target change, and its test runs that remedy on a
fit that does not converge (finding 1). Three learned-rule refusal texts still describe fold
rules on an in-sample fit (finding 2). The user guide states the Donsker condition as "only
when", omits the rule-convergence condition, and contradicts its own example's learner
(finding 3). The rest are coverage and wording.

The construction is right. With `cross_fit=False`, `Folds.single(n)` gives one pseudo-fold
whose iteration yields an empty training set and every row as test. The plug-in path reads the
in-sample outcome regression fitted on all rows (W-a2 rebuilds it exactly). `rule_learner_treat`
now uses every row when `folds.is_single` (`_rule_learners.py:424`), and W-a2 reproduces the
rule exactly with `fit_fold_rule(np.arange(n), seed=inner_seed(seed, 0))`. The fit is then the
shipped in-sample regime TMLE at $d=d_n$, with $d_n$ held fixed. That TMLE solves
$P_nD^*(d_n,\bar Q^*_n,g_n)=0$ and reports the plug-in. The data-adaptive target
$\Psi_{d_n}(P_0)$ then has the expansion of JCI Theorem 5:
$\hat\psi-\Psi_{d_n}(P_0)=(P_n-P_0)D^*_n+R_1(d_n)$. The empirical-process term is
$(P_n-P_0)D^*_1+o_P(n^{-1/2})$ under C5a and the $L^2$ part of C3a, and $R_1$ is the
double-robust product, which is 0 at known $g$. No term from learning the rule appears,
because the target is indexed by the realized rule. The variance is the influence variance of
the regime report, which is the right rule for this target. The `cv_evaluation=True,
cross_fit=False` combination is refused at construction (`tmle.py:1199`), so the
`"fold_evaluated" if cv_evaluation else "stacked" if cross_fit else "in_sample"` selection
(`tmle.py:2174`) cannot mislabel an in-sample fit. The key's scheme comes from the same
switch (`_support.py:648`).

Checks I ran (`PYTHONPATH=src:. pytest -q -p no:cacheprovider`):

- `test_learned_rule_in_sample.py` and `test_learned_rule_refusals.py` (`-n 2`): 110 passed.
  The run printed a `PositivityWarning` (100% of units outside the bounds) and a
  `ConvergenceWarning` ("epsilon ran away ... no finite fluctuation solves the score
  equation") from `test_the_arm_minimum`'s in-sample remedy fit (finding 1).
- All `tests/unit/test_learned_rule*.py`, `test_support_key.py`,
  `test_datasets_treatment_rules.py`, `test_capability_row_predicates.py`,
  `test_refute_learned_rule.py` and `test_simulated_confounding_learned_rule.py` (`-n 2`,
  beside the sweep): 1,040 passed in 10 min 54 s.
- `test_capability_row_sweep.py` with `-n 4` (`nproc --all` is 4 here), in the background:
  see the addendum.
- Scratch probes of an in-sample fit of `_learned_rule_support.law_frame(400)`, not committed:
  - key `splitting=('in_sample',)` with options `outcome_learner_family='adaptive'` and
    `treatment_learner_family='parametric'`, one `INFERENCE_GAP` condition, one recorded
    `UserWarning`, and the label experimental;
  - `freeze_learned_rule`, `refute` (`random_common_cause`, `subset`, `placebo`),
    `simulated_confounding` through `CausalStudy` (the zero cell moves by +0),
    `truncation_curve`, the summary and `omitted_variable_bounds` all run;
  - the sensitivity capability rows read `omitted_confounding`, `robustness_value`,
    `elements`, `contour` and `simulated_confounding` available, and `benchmark`, `evalue`,
    `missingness` and `tipping_gamma` unavailable, with the texts of finding 2;
  - the engine and method fold-policy messages, printed in full: each in-sample offer to a
    learned-rule caller names "a different target from the cross-fitted learned-rule value".
    `CrossFitting(n_folds=1)`, `CrossFitting(enabled=False, repeats=2)` and
    `CrossFitting(stratify_by="treatment")` end with the new clause.

### Construction checks

| item | judgment |
| --- | --- |
| target $\Psi_{d_n}(P_0)$ | **Correct.** One rule from all rows: the plug-in of the full-sample regression (W-a2, exact) or the rule learner on all rows with its inner cross-fit over all rows (W-a2, exact, with a half-sample mutation that fails) |
| score solving | **Correct.** The shipped regime fluctuation at $H=1\{A=d_n\}/g_n$. W-a1 matches the known-rule in-sample fit to 1e-12 at $\lvert\varepsilon\rvert>10^{-2}$. W-a4 rebuilds $H$ at the supplied $g_0$ and finds the score below 1e-9 with $\lvert\varepsilon\rvert>10^{-2}$. Because the check reads the stored propensity and the targeted $\bar Q^*$, a fit that targeted along an estimated $g$ while storing $g_0$ would fail it |
| variance rule | **Correct, with the documented $n/(n-1)$.** `influence_variance` of the centred curve, checked against $\{n(n-1)\}^{-1}\sum(\phi-\bar\phi)^2$ at rel 1e-12. At n = 400 the factor 1.0025 separates it from the fold-evaluated $\sum\phi^2/n^2$, so the test would catch a wrong variance function |
| record | one pseudo-fold, `fold_weights == (1.0,)`, `fold_estimates == (psi,)`, `inner_seeds == (inner_seed(seed, 0),)`; the round trip and `retarget` are tested (F1 finding 3 is not repeated here) |
| truth helper | **Correct.** `learned_rule_truth` refits on every row when `folds.is_single` and checks every row (`treatment_rules.py:297`), tested against an independent sklearn refit to 1e-12, with a half-sample rule 1e-4 away |
| refusal table | Row 9 is gone, and rows 10 to 12 are renumbered in the code, `point-treatment-tmle.md` and `cv-tmle.md`. `cross_fit=True, n_folds=1` and `cross_fit=False, repeats>1` now meet the shared fold-policy refusals (`MethodConfigurationError`), and each in-sample offer names the target change. Row 8 (strata with `id=`) and row 10 (bootstrap) are tested in sample |
| bootstrap remedy | scheme-aware and runnable (tested). The cross-fitted caller gets the configuration, and the in-sample caller keeps the in-sample fit |
| option C key | in-sample only (`_support.py:714`). Cross-fitted keys hold no family (tested for both reports), and the `T24` configuration still reads `T24`, supported (R2) |
| compositions | weights (weighted rule, with a dropped-weights mutation), `id=` (cluster-total variance and the $t$ reference, key `t`), strata (each stratum is the plug-in over its rows): each runs, experimental |
| omitted-variable bound | the in-sample bound equals the known-rule bound, limits included (rel 1e-10), and reads as descriptive. The fold-evaluated control keeps `limit_refusal`. The library mutation (forcing `_in_sample_learned_rule` False) was run by hand, per the notes |

## Findings

1. **SHOULD-FIX. The arm-minimum remedy offers only the target change, and its witness runs it
   on a fit that does not converge.** Before F2 the learned-rule remedy of the arm-minimum
   refusal was "fit the learned-rule value on a larger sample". It is now
   `LEARNED_RULE_REMEDY = LEARNED_RULE_IN_SAMPLE` alone (`interventions/learned.py:150`, used at
   `estimators/tmle.py:3434`). The message for one treated unit in 120 rows now ends "...;
   fit the value of the full-sample rule with cross_fit=False, a different target from the
   cross-fitted learned-rule value". That is the only way out it offers. A caller who wants the
   cross-fitted target is told nothing they can do for it. The post-draw remedy keeps "or
   collect more observations at the rare level", and the arm minimum should keep that option
   too. `test_the_arm_minimum` (`tests/unit/test_learned_rule_refusals.py:529`) then fits the
   in-sample remedy on that frame and asserts only `scheme == "in_sample"`. The fit raises a
   `PositivityWarning` (100% of units clipped) and a `ConvergenceWarning` (separation: no
   finite $\varepsilon$ solves the score). So a remedy "runs as written" only in the sense that
   it returns a number. F1 finding 6 raised the same point.
   **Fix:** give the arm minimum its own learned-rule remedy, for example "collect more
   observations at the rare arm, or fit the value of the full-sample rule with cross_fit=False,
   a different target from the cross-fitted learned-rule value". Update the `cv-tmle.md` row.
   A one-unit arm cannot give a sound fit under either scheme, so the test cannot make the
   remedy fit sound on this frame. Keep the reachability check, filter the two warnings
   explicitly with a comment saying that this fit is a reachability check and not an estimate,
   and assert that the message also offers more observations. The drawn-complement remedy fit
   (`:546`) also clips 100% of units. Say the same there, or pick a seed and size whose
   in-sample fit converges, and assert that it did.

2. **SHOULD-FIX. Three learned-rule refusal texts describe fold rules on an in-sample fit.**
   On an in-sample fit:
   - `LEARNED_RULE_BENCHMARK_REFUSAL` (`interventions/learned.py:165`) says "the refit relearns
     the rule inside each training fold ... A short model that holds the fit's rules fixed
     needs every fold's rule at every row, and the frozen-rule replay holds one realized rule
     per row". With one rule, the frozen replay *does* hold every rule at every row, which is
     why `refute` and `simulated_confounding` run. The stated reason is false here. What is
     true is that the in-sample frozen-rule benchmark is not built. The same reason is repeated
     in `point-treatment-tmle.md:1744` ("because a refit relearns the rule").
   - `_LEARNED_RULE_TARGET` (`interventions/learned.py:157`), which the E-value and the
     missingness tilt print, says "The target averages the values of rules learned inside each
     training fold". The in-sample target is the value of one rule.
   - `_refuse_learned_rule_bound`'s strata message (`sensitivity/omitted_variable.py:452`) says
     "the marginal value is the share mixture of fold-evaluated stratum values".

   The refusals themselves stay right. **Fix:** make the benchmark reason scheme-aware. For an
   in-sample fit, say that a short model holding the one realized rule fixed (the frozen-rule
   replay) is well posed and not built, and record it under X11 (n2) in `roadmap.md`. Then fix
   the `point-treatment-tmle.md:1744` clause to match. Reword `_LEARNED_RULE_TARGET`
   scheme-neutrally: "The target is the value of the rules the fit learned, and a refit
   relearns them, so a refitted or perturbed fit estimates a different target". Make the
   strata sentence scheme-neutral, or give it an in-sample variant. A small test should assert
   that an in-sample benchmark refusal does not mention "training fold".

3. **SHOULD-FIX. The user-guide paragraph overstates the condition, drops one, and contradicts
   the page's own example.** `docs/user-guide/estimands.md:240-246`.
   - "Its interval holds only when the models cannot bend to fit noise" makes a sufficient
     condition (C5a, met by fixed-dimension models) sound necessary. Some adaptive classes are
     Donsker (bounded-variation fits, for example), and the interval also needs the one rule to
     settle as the sample grows (C3a). CLAUDE.md says a condition a claim needs stays, in plain
     words.
   - The example above it fits `make_pipeline(PolynomialFeatures(...), LogisticRegression())`.
     That model has "a fixed set of terms with nothing selected from the data", which is the
     condition the paragraph states, yet the in-sample fit of it warns, because
     `learner_family` reads every `Pipeline` as adaptive. A reader who follows the page meets a
     warning that the page says they avoided. The page names the marker but never shows how
     to use it.
   - `estimands.md:260` says "The omitted-variable bound, the E-value and the missingness tilt
     read `unavailable` for this target". That was already false for the cross-fitted fit
     (part (n): the point bound runs, and the sweep's `learned_rule` kind lists
     `omitted_confounding`, `robustness_value`, `elements` and `contour`). It is now further
     off, because the in-sample bound prints its limits. The paragraph sits in the section this
     PR rewrote.

   **Fix:** "Its interval rests on two things: the rule settles as the data grow, and the
   models are simple enough not to chase noise in the rows that chose the rule. A model with a
   fixed set of terms and nothing selected from the data is simple enough. The check reads the
   class, so the pipeline above warns. To declare it, wrap it in a class with
   `cleverly_learner_family = "parametric"`." Add a three-line wrapper example, or link to one
   in the technical reference. At line 260, say that the omitted-variable bound runs for this
   target (a point bound under cross-fitting, with limits in sample) and that the E-value and
   the missingness tilt read `unavailable`. Run the reader review and `python -m tests.prose`
   again.

4. **SHOULD-FIX. No witness for the adaptive rule-learner or treatment-learner branch of the
   label.** `in_sample_learner_condition` (`interventions/learned.py`, `_FAMILY_ROLES`) names
   each adaptive role, and the key reads `rule_learner_family`. The tests cover an adaptive
   outcome learner and a parametric rule learner (`test_learned_rule_in_sample.py:554`,
   `:582`). No test fits a parametric outcome learner with an adaptive rule learner (or an
   adaptive treatment learner), which is the case where only that branch can make the fit
   warn. A bug that read `rule.learner` for the plug-in loss, or dropped the rule role, would
   pass. **Fix:** with `outcome_learner=InteractionLogistic()`, fit
   `LearnedRule(loss="blip", learner=DecisionTreeRegressor(max_depth=2))` in sample and assert
   `rule_learner_family == "adaptive"`, a warning naming "rule learner", and a condition. Then
   fit `treatment_learner=DecisionTreeClassifier()` and assert "treatment learner". Also assert
   that `treatment_probabilities=` with an adaptive `treatment_learner` does not warn (the
   `known` branch).

5. **NOTE. C5a covers the interval's curve, not the bound's curves.** The docs say the
   in-sample limits "rest on C5a, which the interval already needs" (`point-treatment-tmle.md:1646`,
   `validation-methods.md:1048`). The limits' standard error reads the curves of $\theta$,
   $\sigma^2$ and $\nu^2$. Those are functions of $(d_n,\bar Q_n,g_n)$ too, but C5a as stated
   is about $D^*(d_n,\bar Q^*_n,g_n)$ alone. The same parametric families make all of them
   Donsker, so the conclusion holds where the label would ever read supported. **Fix:** "the
   limits need the same Donsker condition for the bound's curves, which the learner families
   that meet C5a also give".

6. **NOTE. C1 under the in-sample fit.** `point-treatment-tmle.md:1614` says "C1, C2 and C6
   stay". C1 reads "a binary outcome, or a continuous outcome with a declared `q_bounds`". The
   in-sample fit admits a continuous outcome without `q_bounds` (the outcome-scale remedy sends
   the caller there, and `test_the_outcome_scale` fits it), and it scales by the observed
   range. **Fix:** add "in sample, a continuous outcome without `q_bounds` is scaled by its
   observed range, as the shipped in-sample TMLE does".

7. **NOTE. C3a's limit and the exceptional law.** The limit $D^*(d_1,\bar Q_{d_1},g_0)$
   (`point-treatment-tmle.md:1618`) uses notation the page does not define. If it means the
   true $\bar Q_0$, the condition is stronger than needed: with known $g$ and a misspecified
   outcome model (W-a4's case), $R_1=0$ and the curve converges to $D^*(d_1,\bar Q_1,g_0)$ at
   the outcome model's limit. "The non-exceptional law is not assumed: $d_n$ need only converge
   to some $d_1$" (`:1622`) is right, but it should add the consequence the study will show: at
   an exceptional law, a consistent outcome learner's rule need not converge, so C3a can fail
   there. A misspecified limit can restore it. **Fix:** write the limit as
   $D^*(d_1,\bar Q_1,g_1)$, with $(\bar Q_1,g_1)$ the limits of the fits and C4a carrying the
   remainder. Add the exceptional-law sentence.

8. **NOTE. The record's summary line repeats the warning in technical words.**
   `LearnedRuleRecord._describe_in_sample` (`interventions/learned.py:857`) prints, on every
   in-sample fit, "its interval needs the rule and the fitted outcome and treatment models to
   stay in a Donsker class (van der Laan and Luedtke 2015, Section 6, Theorem 5)". A
   parametric fit has met the condition and gets no warning, yet it prints this anyway. An
   adaptive fit prints it next to the warning, which is a repeated caveat. **Fix:** keep the
   target sentence, and either drop the Donsker clause (the condition and the warning carry
   it) or say it plainly once: "its interval assumes models of fixed form".

9. **NOTE. Wording of the "mutation" in W-a4.** `evidence.md:180` and
   `point-treatment-tmle.md:1663` say "the mutation that substitutes an estimated $g$ leaves it
   unsolved". In the test, that is a hand computation of $H$ at a constant $g$
   (`test_learned_rule_in_sample.py:437`) plus a second fit with a `DummyClassifier` $g$. That
   is the right evidence, but it is not a library mutation (F1 finding 8). **Fix:** "$H$
   rebuilt at an estimated $g$ leaves the score unsolved, and a fit with an estimated $g$
   moves the point by more than 0.01".

10. **NOTE. The warning's remedy names only the engine spelling.**
    `in_sample_learner_condition` (`interventions/learned.py:1529`) says "Cross-fitting
    (cross_fit=True with n_folds of at least 2)". A `CausalStudy` caller, who reaches this fit
    through `CrossFitting(enabled=False)`, gets no method spelling. Every other learned-rule
    remedy gives both. **Fix:** "(cross_fit=True with n_folds of at least 2;
    CrossFitting(enabled=True) on the method)". The engine sentence for
    `TMLE(learned_rule=..., cross_fit=False, repeats=2)` starts "Enable cross-fitting", which
    changes the in-sample caller's target. The second clause implies that, but "Enable
    cross-fitting for the cross-fitted learned-rule value" would say it outright.

11. **NIT. Stale docstrings and long lines.**
    - `learned_rule_treat` (`interventions/learned.py:557`) still says "The plug-in rule reads
      the out-of-fold blip of the cross-fitted outcome regression". Add "or, in sample, the
      blip of the regression fitted on every row".
    - `FrozenLearnedRule` (`:401`) says the replay evaluates "with the 1/V weights of the
      learned-rule record". That is stale since F1, and it does not cover the in-sample
      weight 1. Say "with the record's fold weights".
    - `_refuse_learned_rule_bound`'s docstring does not mention the in-sample scheme, which
      passes.
    - `tests/unit/_capability_sweep_support.py:214` is a 118-character docstring line after the
      edit. Its list ("the E-value, the omitted-variable bound, simulated confounding and the
      missingness tilt" read unavailable) is wrong for the bound and for simulated confounding,
      which the sweep's own `learned_rule` kind lists as available. Rewrap the line and fix the
      list.
    - The `TMLE` docstring (`tmle.py:746`) cites "X11 (a)", which no longer has a roadmap row,
      and leaves a short line at "``cv_evaluation=True`` reports the". Cite the learned-rule
      contract and reflow.

12. **NOTE. No capability-sweep kind for the in-sample fit.** Its capability set matches the
    cross-fitted kind, but the bound now publishes limits and the scheme reaches new code in
    `_limit_reading`. A `learned_rule_in_sample` kind in `_capability_sweep_support.KINDS`,
    with `_PLUGIN_BOUND` and the `benchmark` decline, would put the scheme under the sweep's
    mutation checks. This can wait for the study PR.

Not findings, checked and fine:
- Cross-fitted fits are unchanged. The family options and the condition are gated on
  `scheme == "in_sample"` and on `not estimator.cross_fit`. Both cross-fitted reports are
  tested to hold no family, and `T24` keeps its row. The summary-note suppression is
  reachable only when `not config.cross_fit`. The bound and limit branches are gated on
  `_in_sample_learned_rule`.
- The fold-policy refusals for one fold and for repeats without cross-fitting raise
  `MethodConfigurationError` at construction on both layers. Each in-sample offer is tested to
  contain "a different target", and to fit `scheme == "in_sample"` as written. The same goes
  for stratified folds and the outcome scale.
- `treatment_learner_family = "known"` under `treatment_probabilities=` is keyed and tested.
- `learner_family(None)` reads `"adaptive"`, so the default library warns.
- The identification text (`study.py`) and `_ESTIMATED_RULE` (`interventions/base.py`) are
  accurate.

## The implementer's deviations

1. **Stored variance factor $n/(n-1)$.** Agree. It is the shipped regime rule, W-a1 pins it,
   and the docs state it. The study declaration should state the stored rule per cell, as the
   F1 review asked for (at n = 2,000 the factor is 1.0005).
2. **`treatment_learner_family = "known"` under `treatment_probabilities=`.** Agree. Reading
   the unused default learner would label a fit adaptive when it meets C4a with $R_1=0$ and
   needs no Donsker condition for $g$. It mirrors `_adaptive_iptw_learners`. Finding 4 asks
   for the no-warning test.
3. **Plain `UserWarning`, no class.** Acceptable for F2. See open question 3 for a
   recommendation before the study design is declared.
4. **Generic in-sample summary note suppressed for learned-rule fits.** Agree. The generic
   note advises cross-fitting "for out-of-fold predictions" with no mention of the target
   change, which is the silent-switch problem the plan review raised. It also uses the
   summary's own `is_parametric` (which admits `Ridge` and rescaling pipelines), which would
   disagree with the key's `learner_family`. The fit warning, recorded in `fit_warnings` and
   printed by the summary (tested), says it with the target change.
5. **Scheme-aware bootstrap remedy, the user-guide paragraph, the `validation-methods.md` and
   `scope-and-refusals.md` edits.** Agree with all four. The bootstrap remedy would otherwise
   switch the in-sample caller's target, and the old user-guide sentence ("needs cross-fitting
   with at least two folds") became false. The user-guide paragraph needs finding 3.
6. **`_ESTIMATED_RULE` alternative names the in-sample fit.** Agree. It is accurate.

## The implementer's open questions

1. **In-sample truth for the study.** Prefer the one-line `is_single` branch in
   `_learned_rule_law.fold_rule`: refit on `np.arange(n)` when the fit's folds are single, as
   `learned_rule_truth` now does. With one fold, `harness` then checks L4 on every row, its
   truth is the one value, and its oracle SE reduces to $\sqrt{v/n}$, which is right for this
   target. A separate study-only truth would duplicate the L4 machinery. The branch never fires
   on a cross-fitted fit, so it is result-neutral for the existing studies. The Python module
   hashes in their manifests are ungated (CLAUDE.md), so no provenance revision is needed. Add
   a unit test that the branch's truth equals `learned_rule_truth` on one in-sample fit. For
   the declaration: R1's clipping wrapper (`predict_proba` clipped to [0.01, 0.99]) must also
   carry no `cleverly_learner_family` marker. Then the control reads adaptive and warns. The
   pilot should count that warning separately from other warnings (open question 3).
2. **The support row's options.** Yes. The `learned-rule-in-sample` row must declare
   `outcome_learner_family="parametric"` and `treatment_learner_family="parametric"`, plus
   `rule_learner_family` if a rule-learner cell runs, because the key carries those options
   and an exact-match row without them would match nothing. Declare a `known` treatment family
   only if a cell runs with `treatment_probabilities=`. Otherwise a known-$g$ in-sample fit
   should stay experimental, even though C4a is easier there: the row covers what the study
   measured. Put both options on one row only if the matcher accepts option sets. Otherwise
   use two rows, each backed by a cell.
3. **A dedicated warning class.** Recommend adding one before the study is declared, though it
   does not block F2. The package already gives interval-validity warnings their own classes
   (`PositivityWarning`, `SparseInfluenceWarning`, `ConvergenceWarning` in
   `cleverly.exceptions`). R1's pilot "counts errors and warnings", and the interpolating
   control will raise this warning on every replicate. A class lets the pilot and the runner
   count it by category, and lets a user who deliberately fits an adaptive learner in sample
   filter it without a message regex. Alpha keeps no compatibility, so the API cost is one
   class. Name it for what it says, for example `InSampleLearnerWarning(UserWarning)`, with a
   docstring naming C5a and cross-fitting. Then switch the three `filterwarnings` markers in
   the tests to the category.

## Test results addendum

- Capability sweep, `tests/unit/test_capability_row_sweep.py -n 4` (`nproc --all` = 4): **not
  completed.** The machine was shared with another session's `test_method_evidence.py -n 4`
  run, and the sweep ran at about 2 to 3.5 tests a minute, which puts the 649 tests at roughly
  3.5 to 4 hours. I stopped it after about 65 minutes: **176 of 649 ran, with 0 failures and 0
  errors.** Log: the scratchpad `sweep.log` of this review session. Only the `learned_rule`
  kind reaches changed code (the family key, the bound branches and the summary note are
  in-sample only, and the shared fold-policy texts are no capability reason). The
  implementer's `-k learned` run (11 passed) covers that kind. Run the full sweep on an idle
  machine, or in CI, before the PR opens.
- `test_learned_rule_in_sample.py` and `test_learned_rule_refusals.py`: 110 passed.
- The 14 learned-rule modules listed above: 1,040 passed.
- I did not run `nox -s docs`, ruff, mypy or the prose checks. The implementer reports them clean.
