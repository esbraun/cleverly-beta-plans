# X11 F2 (part (a)) implementation notes: one learned rule fitted on all rows

Branch `x11-pr-f2` (worktree `/home/user/x11-pr-f2`, on F1 at ae3088a). Plan: `X11-wave2-plan.md`
rev 2.1, section 3, with the rev 2 re-review items R1 and R2. The study `learned-rule-in-sample`
is **not** declared or run; every in-sample learned-rule fit reads experimental (no P11 row keys
`in_sample`). No learned-rule-stacked file and no `tests/canonical/learned_rule_run.py` was
touched, and `tests/studies/_learned_rule_law.py` is only imported, not edited.

## What was built

- **Row 9 removed.** `learned_rule_scheme_refusal` drops the `not cross_fit or n_folds < 2`
  branch. The table (`refuse_learned_rule_composition` docstring, `point-treatment-tmle.md`) is
  renumbered: old 10, 11, 12 are now 9 (`repeats>1` with `id=`), 10 (bootstrap), 11 (weighted
  blip learner). `cross_fit=True, n_folds=1` and `cross_fit=False, repeats>1` now meet the shared
  fold-policy refusals (`MethodConfigurationError`, `crossfit.py`), as the plan says.
- **Estimator.** No new arithmetic. `Folds.single(n)` already gave one pseudo-fold; the plug-in
  rule path (`fold_plug_in_rules`) already worked with one fold. `rule_learner_treat` now learns
  the one rule on every row when `folds.is_single` (its training set was empty before), so the
  inner cross-fit runs over all rows. The fit is the shipped in-sample regime TMLE at `d = d_n`.
- **Record.** `SCHEMES`/`TARGET_KIND` gain `"in_sample"` ("full-sample data-adaptive value").
  `_fit_single` picks `fold_evaluated` / `stacked` / `in_sample`; the in-sample split is built
  like a stacked one (`stacked_fold_estimates` on the single fold, so `fold_estimates == (psi,)`,
  `fold_weights == (1.0,)`, `inner_seeds == (inner_seed(seed, 0),)` for a rule learner).
  `LearnedRuleRecord.describe()` has an in-sample line naming the full-sample target, the
  different target and Theorem 5.
- **Truth helper.** `learned_rule_truth` refits on every row when the fit has one fold.
- **Remedies naming the target change.** New `crossfit.LEARNED_RULE_IN_SAMPLE` = "fit the value of
  the full-sample rule with cross_fit=False, a different target from the cross-fitted learned-rule
  value". `LEARNED_RULE_REMEDY` is now that text (post-draw and arm-minimum remedies).
  `_in_sample_offer(offer, learned_rule, learned)` returns the learned-rule wording on the engine
  (stratified folds, `repeats` without cross-fitting, one fold); `_LEARNED_RULE_METHOD_CLAUSE`
  reads "For LearnedRuleValue, CrossFitting(enabled=False) fits the value of the full-sample
  rule, a different target ..., which needs CrossFitting(enabled=True) with n_folds of at least
  2; CrossFitting(fold_evaluation=True) gives the fold-evaluated report ...". The outcome-scale
  remedy (`tmle.py`, `_LEARNED_RULE_SCALE_REMEDY`) adds the in-sample offer with the target
  change. The bootstrap row's remedy is scheme-aware: an in-sample caller is told to keep the
  in-sample fit with `n_bootstrap=0` (it was told to cross-fit, which switches target).
- **Compositions** (decision-7 re-check): weights, `id=` and `strata=` run in sample, experimental.
  Rows 8 (strata + id) and 10 (bootstrap) stay; `repeats` keeps the shared refusal.
- **Omitted-variable bound.** At V = 1 the combined representer is the known-regime representer,
  so `_elements_for` no longer sets `_LEARNED_RULE_LIMIT_REFUSAL` for an in-sample fit, and
  `_limit_reading` resolves the `learned_rule` rule in the registry, which has no row, so the
  limits print as descriptive ("No validation study licenses the one-sided limits ..."). The
  benchmark still refuses (a refit relearns the rule). The summary note now reads "keeps the
  rules the fit learned fixed" (was "each fold's").
- **Label, option C.** `_support.in_sample_learned_rule_learners` adds `outcome_learner_family`,
  `treatment_learner_family` and, for a pseudo-outcome loss, `rule_learner_family` to the key,
  only when the scheme is `in_sample` (R2). `interventions.learned.in_sample_learner_condition`
  returns an `INFERENCE_GAP` condition naming the adaptive learners; the preflight appends it
  (experimental reason) and `_fit_single` warns (`UserWarning`) with the same text plus the
  remedy "Cross-fitting (cross_fit=True with n_folds of at least 2) removes condition C5a, and it
  estimates the cross-fitted learned-rule value, a different target ...".
- **Summary.** The generic "fitted and evaluated on the same rows ... cross-fitting gives
  out-of-fold predictions" note is suppressed on learned-rule fits: cross-fitting changes the
  target, and the fit warning already states the condition (no repeated caveat).

## Deviations from the plan

1. **Stored variance factor.** As in F1: the shipped in-sample regime report stores the centred
   rule `{n(n-1)}^-1 sum (phi - phibar)^2`, i.e. `n/(n-1)` times the plan's `n^-2 sum phi^2`
   ("mean squared curve"). Kept; W-a1 and the docs state it exactly.
2. **`treatment_learner_family = "known"`** under `treatment_probabilities=` (the plan says "all
   through `learner_family`"; that would read the unused default learner as adaptive and label a
   C4a/C5a-clean known-g fit adaptive). Mirrors `_adaptive_iptw_learners`' `"known"`.
3. **Warning category** is plain `UserWarning` through `cleverly._warnings.warn` (recorded on
   `result.fit_warnings`); no new warning class.
4. **Generic in-sample summary note suppressed** for learned-rule fits (not in the plan's list).
5. **Bootstrap remedy made scheme-aware**, and the user guide (`docs/user-guide/estimands.md`,
   "Learned treatment rules") gained one paragraph on the in-sample fit and lost the false
   "needs cross-fitting with at least two folds" claim. Neither is in the plan's docs list.
   `validation-methods.md` (bound paragraph) and `scope-and-refusals.md` row 616 also changed.
6. **`interventions/base.py` `_ESTIMATED_RULE` alternative** now mentions the in-sample fit.

## Witnesses (`tests/unit/test_learned_rule_in_sample.py`, 30 tests)

- W-a1: `SignStub` (fixed `logit Qbar = 0.4 W1 + A W1`, blip sign = sign(W1)) on `law_frame(400,0)`:
  point, curve and variance equal the in-sample `Rule(1{W1>0}, known)` fit (rel 1e-12, curve
  1e-12); `|eps| > 1e-2`; variance = `influence_variance` = centred rule; the doubly robust
  omitted-variable bound (max bias, range, both limits) equals the known-rule bound (rel 1e-10)
  with finite limits; control: a fold-evaluated bound keeps `limit_refusal` and `ci_lower` raises.
- W-a2: study law `non_exceptional`, n = 1,000, seed 11: realized rule = sign of the blip of
  `outcome_learner()` refitted on all rows (exact); mutation (cross-fitted 10-fold rule) differs
  on >= 1% of rows (observed 1.8%). Weighted: rule = weighted full-sample rule; dropping the
  weights changes some row. Rule learners (blip/LinearRegression, weighted classification/
  marked parametric logistic): `fit_fold_rule` on all rows with `inner_seed(seed, 0)` reproduces
  the rule exactly; a half-sample refit differs on some row.
- W-a3 (replaced): same draw: max over the 10 fold rules of grid disagreement with the
  full-sample rule >= 2% (observed 3.5%, folds 0.1% to 3.5%); `_learned_rule_law.harness` on the
  in-sample fit viewed with the 10-fold partition raises `HarnessMismatch` (rule L4); the
  full-sample truth refit matches the fit's rule on every row. `learned_rule_truth` on a
  `make_treatment_rules` in-sample fit equals an independent sklearn full-sample refit (1e-12),
  and a half-sample rule's value differs by > 1e-4.
- W-a4 (replaced): `treatment_probabilities = g0`, misspecified outcome learner (`|eps| > 1e-2`):
  `H` is `1{A=d}/g0` exactly, score `< 1e-9` (observed 1e-17); mutation `H` at an estimated g
  leaves it `> 1e-3` (observed 0.017); the estimated-g fit (DummyClassifier prior) moves the
  point by `> 0.01` (observed 0.017) at the same rule. Key reads `treatment_learner_family=known`.
- Record (one pseudo-fold, target kind, describe, round trip, retarget exact); compositions
  (clusters: cluster-robust variance, t reference, key `t`; strata: each stratum estimate is the
  plug-in over its rows, marginal = mean; weights: key `fixed`); label (Pipeline -> adaptive,
  condition + warning; marked parametric class and LogisticRegression -> no warning, parametric,
  still experimental with no row; rule learner family; cross-fitted keys hold no family; **R2:**
  `_learned_rule_law.fit` of the T24 configuration at n = 2,000 reads row `T24`, supported);
  summary prints the warning and no generic in-sample note.
- Library mutation checks run by hand (not committed): forcing `_in_sample_learned_rule` False
  fails the bound test; keying the families for every scheme fails the cross-fitted-key test and
  the T24 test.
- `tests/unit/test_learned_rule_refusals.py` reworked: `FORBIDDEN` keeps only the shift; a new
  check requires every in-sample offer in a learned-rule message to say "a different target",
  and each in-sample remedy (one fold, repeats, stratified folds, arm minimum, drawn complement,
  outcome scale, bootstrap) is run as written and reads scheme `in_sample`.

## Tests run

- New file 30 passed; all `tests/unit/test_learned_rule*.py`, `test_support_key.py`,
  `test_support_rows.py`, `test_summary_coverage.py`, `test_datasets_treatment_rules.py`,
  `test_capability_row_predicates.py`, `test_refute_learned_rule.py`,
  `test_simulated_confounding_learned_rule.py`, `test_influence_gateaux_learned_rule*.py`:
  1,482 passed. Also `test_natural_course_crossfit.py`, `test_split_plan.py`,
  `test_summary_contract.py`, `test_crossfit_leakage.py`, `test_learned_rule_bound.py`: 3,187
  passed (with the new and refusal files); `test_cross_fitted_missing_off_contract.py`,
  `test_omitted_variable_part_g.py`, `test_omitted_variable_axes.py`: 96 passed;
  `test_capability_row_sweep.py -k learned`: 11 passed (the full sweep, 649 tests, was not run:
  a combined run hit the 40-minute limit); documentation links, prose and API: 3,841 passed.
- `sphinx-build -W --keep-going` (the `nox -s docs` command, run with the existing venv): exit 0
  after h4 links were repointed to `#learned-rules` (h4 headings get no anchor).
- Commit 4efc9e3 on `x11-pr-f2`.
- `ruff check .`, `ruff format --check .`, `mypy` (191 files) clean. `python -m tests.prose`:
  0 undecided (two new long paragraphs split; ledger unchanged).

## Open questions

- Study design (next): the declared marked-parametric outcome learner class, the clipping
  wrapper for the interpolating control (R1), and the in-sample truth (refit on all rows; the
  shared harness iterates training complements, which are empty for one fold, so the study needs
  its own full-sample truth or a one-line `is_single` branch in `_learned_rule_law.fold_rule`).
- The support row for the in-sample study will have to declare `outcome_learner_family`,
  `treatment_learner_family` options (`parametric` or `known`) in its key.
- Warning category: a dedicated `cleverly.exceptions` warning class would let callers filter it
  precisely; `UserWarning` was kept to avoid a public API addition.

## Review fixes

Against `X11-F2-impl-review.md` (APPROVE WITH CHANGES), on branch `x11-pr-f2` after 4efc9e3.

### Should-fix

1. **Arm-minimum remedy.** New `interventions.learned.LEARNED_RULE_ARM_REMEDY` = "collect more
   observations at the rare arm, or fit the value of the full-sample rule with cross_fit=False,
   a different target from the cross-fitted learned-rule value". `TMLE._check_training_support`
   takes an `arm_remedy` (default: `remedy`), and the learned-rule preflight passes it; the
   post-draw remedy keeps `LEARNED_RULE_REMEDY` inside "Either ..., or collect more observations
   at the rare level". `cv-tmle.md` row updated. `test_the_arm_minimum` asserts the message ends
   with the new remedy and offers more observations first; both it and
   `test_the_drawn_complement` now label their in-sample fit a reachability check (comment) and
   filter `PositivityWarning` and `ConvergenceWarning` explicitly. No seed/size search for a
   converging drawn-complement fit: a training complement short of an arm needs a rare arm, and
   in sample the same rare arm clips, so the reachability label is the honest one.
2. **Stale refusal texts.** `_LEARNED_RULE_TARGET` is scheme-neutral (the review's wording). New
   `LEARNED_RULE_IN_SAMPLE_BENCHMARK_REFUSAL`: one rule, the frozen-rule replay holds it, the
   short model is well posed and not built (X11 (n2)); `benchmark_refusal` returns it for an
   in-sample fit (the capability row follows). It keeps the phrase "on a learned-rule fit the refit
   relearns the rule", which the sweep's M8 regex matches. The strata sentence of
   `_refuse_learned_rule_bound` is scheme-neutral, and its docstring names the in-sample pass.
   `point-treatment-tmle.md` (the bound paragraph, split in two for the paragraph rule) and the
   roadmap X11 (n2) paragraph and row record the in-sample benchmark as well posed and not built.
   Test: `TestTheAssessmentRows.test_the_in_sample_benchmark_names_its_one_rule` (refusal identity,
   message and row reason hold no "training fold", E-value/tilt texts hold none).
3. **User guide.** `estimands.md`: the two conditions in plain words (the rule settles; models
   simple enough not to chase noise), the class check, the warning class name, and that the
   page's own pipeline warns; a `FixedTerms(Pipeline)` example with the marker, fitted with
   `CrossFitting(enabled=False)` (checked by hand: no warning, key options `parametric`; the plain
   pipeline warns), and a sentence that the mark is the user's own unverified statement. The
   bound sentence now says the bound runs (point bound cross-fitted, limits in sample), and
   `benchmark()`, the E-value and the tilt read `unavailable`. Not a whole-page rewrite, so no
   full reader review; `python -m tests.prose` 0 undecided.
4. **Label coverage.** `TestTheLabel` gains: parametric outcome + adaptive blip rule learner
   (`DecisionTreeRegressor(max_depth=2)`) -> `rule_learner_family=adaptive`, the warning names only
   "rule learner", a condition; parametric outcome + `DecisionTreeClassifier(max_depth=2)` treatment
   learner -> "treatment learner"; and `treatment_probabilities=` beside that adaptive treatment
   learner -> no `InSampleLearnerWarning` (raised as error), key `known`, no condition.

### Notes and nits

5. C5a and the bound: `point-treatment-tmle.md` and `validation-methods.md` say the limits need the
   same Donsker condition for the bound's curves of theta, sigma^2 and nu^2, which the families that
   meet C5a also give.
6. C1: added "in sample, a continuous outcome without `q_bounds` is scaled by its observed range".
7. C3a: limit written $D^*(d_1,\bar Q_1,g_1)$ with the fits' limits, C4a carrying the remainder;
   added the exceptional-law sentence (a consistent learner's rule need not converge there; a
   misspecified limit with a nonzero blip can restore C3a).
8. `_describe_in_sample` drops the Donsker clause (the condition and warning carry it); the record
   test now asserts "Donsker" is absent from the target line.
9. W-a4 wording in `evidence.md` and `point-treatment-tmle.md`: "$H$ rebuilt at an estimated $g$
   leaves the score unsolved, and a fit with an estimated $g$ moves the point".
10. The warning's remedy names both spellings ("cross_fit=True with n_folds of at least 2;
    CrossFitting(enabled=True) on the method"), tested. The engine repeats sentence reads "Enable
    cross-fitting for the cross-fitted learned-rule value, or set repeats=1 and ..." (`cv-tmle.md`).
11. Docstrings: `learned_rule_treat` (in-sample blip, rule learner on every row),
    `FrozenLearnedRule` ("the record's fold weights", rewrapped), `_refuse_learned_rule_bound`,
    the `TMLE` `learned_rule` entry (cites condition C5a of the contract, reflowed). The sweep
    support docstring of `fit_learned_rule` is rewrapped and now lists what the kind reads: the
    point bound rows run; `benchmark`, E-value and tilt unavailable; `refute` (explicit estimand)
    and `simulated_confounding` (no identification on a direct fit) unavailable. The one other
    >100-char line in that file (the M6 regex) predates F2.
12. In-sample sweep kind: **not added.** A `learned_rule_in_sample` kind would also have to join
    the expected-failure kind sets of M1 (tilt), M8 (benchmark) and likely M10 (bound rows), and
    only the full 649-test sweep checks those sets; it is 3.5 to 4 hours on this shared machine.
    Leave it for the study PR, where the full sweep runs anyway.

### Open questions

- Q3, warning class: `cleverly.exceptions.InSampleLearnerWarning(UserWarning)`, exported from
  `cleverly`, listed in `docs/api/exceptions.md` and `object-index.rst`, documented with C5a and
  cross-fitting; `TMLE._warn_on_in_sample_learned_rule` uses it. The test filters now use the
  category (both module `pytestmark`s and the `_law_fits` filter). The summary prints it under
  the generic `fit_warning_other` code (no new note code). For the pilot: count by category.
- Q1, in-sample truth: `tests/studies/_learned_rule_law.fold_rule` sets the training rows to all
  rows when `nuisance.folds.is_single`. Tests: `test_the_study_harness_reads_the_one_rule_of_an_in_sample_fit`
  (rule L4 on every row, truth = the independently refitted full-sample rule's grid value to
  1e-12, oracle SE = sqrt(v/n)) and `test_the_study_fold_rule_reproduces_an_in_sample_rule_learner`.
  The comparison is to an independent full-sample refit rather than `learned_rule_truth` itself,
  because that helper reads the `make_treatment_rules` law, not the study law; both implement the
  same full-sample refit. Cross-fitted fits never take the branch. Python module hashes are not
  gated and the provenance-revisions ledger covers only gated (container/R) hashes, so no entry.
- Q2, support-row options: left for the study declaration, as the review answered it: the
  `learned-rule-in-sample` row declares `outcome_learner_family` and `treatment_learner_family`
  (and `rule_learner_family` if a rule-learner cell runs), `known` only if a cell runs with
  `treatment_probabilities=`, two rows if the matcher takes no option sets. R1's clipping wrapper
  for the interpolating control must carry no `cleverly_learner_family` marker.
