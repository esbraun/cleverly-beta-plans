# X54 PR A implementation review

**Verdict: fix then merge.**

Counts: 1 blocker, 3 major, 6 minor, 4 nit.

Reviewed: `git diff origin/main...HEAD` on `claude/project-thread-49byk0` (ad2ff87, 925ad6b, e54d0a0,
e7c1031) against plan rev 3 sections 3.1, 4.1 and section 9 (M1, N1). Accepted deviations (pooled
fold path unreachable, leave-two-out folds unreported, LP separation test, in-sample per-arm
extension) are taken as given. Scratch scripts were in `/tmp/claude-0/x54-review-a/` (deleted).
The baseline runs used a worktree of `origin/main` at `709e2207`.

Gate run on the branch:

```
$ pytest -q -n 4 tests/unit/test_constant_target_in_fold.py tests/unit/test_fractional_glm.py
46 passed in 4.98s
$ pytest -q -n 4 tests/unit/test_*nuisance*.py tests/unit/test_outcome_by_arm.py tests/unit/test_drtmle_crossfit.py ...
338 passed, 13 warnings in 23.03s
$ pytest -q -n 4 tests/unit/test_documentation_prose.py   -> 25 passed
$ pytest -q -n 4 tests/unit/test_documentation_links.py   -> 4667 passed
```

---

## Blocker

### B1. Some new fits get a 95% interval from `marginal_bounds` even though the estimate's own interval is withheld

Eric's requirement (progress.md, 05:40) says every fit that used to raise and now runs must either
work with each sensitivity call or refuse it with a stated reason. The new in-sample per-arm fit
breaks that. So does a cross-fitted per-arm fit whose whole-sample arm is constant (each fold takes
the rule). Both used to raise sklearn's two-class error and now run. Their `ate` takes
`constant_arm_cell_plugin`, but `result.sensitivity.marginal_bounds()` still prints a
"95% interval for the range" for it. At gamma = 1 that interval is simply a confidence interval for
`ate`. The only warning says no validation study licenses the interval. The constant arm is not
mentioned.

```
# in-sample TMLE(outcome_by_arm=True, LogisticRegression), arm 1 all Y = 0, n = 180
ate status: constant_arm_cell_plugin, std_err NaN
marginal_bounds summary:
gamma      lower      upper   95% interval for the range
1        -0.5332    -0.5332           [-0.6367, -0.4297]
2        -0.6493    -0.4084           [-0.7292, -0.3252]
Warnings: [1] No validation study licenses the interval for the range for this kind of fit ...
```

The same call on `origin/main` with the pooled regression (`outcome_by_arm=False`) gives the same
kind of interval (`[-0.6369, -0.4296]` at gamma = 1). The defect is therefore older than this PR.
PR A widens its reach, and Eric's gate covers exactly that. The other sensitivity rows handle the
same fit correctly:

- `evalue` refuses with the constant-cell reason.
- `omitted_confounding` labels its range "plug-in range (diagnostic)".
- `robustness_value` reports a "plug-in limit (diagnostic)".
- `plotting.influence` refuses with the constant-cell reason.

**Remediation.** In `cleverly.sensitivity.marginal` (`marginal_sensitivity_bounds`,
`src/cleverly/sensitivity/marginal.py:1093`), have an estimand whose status withholds its interval
(`not supplies_inference(status)`) withhold the "interval for the range" columns too. That covers
`constant_arm_cell_plugin`. Do it the way `omitted_confounding` does: a plug-in column labelled as a
diagnostic, or a refusal citing the status text. Add a witness on the in-sample per-arm
constant-arm fit, plus a mutation control that drops the status check and sees the interval come
back. If this belongs to Fix-13 instead, it has to land before PR A merges, as the gate requires.

## Major

### M-1. With the default package `SuperLearner`, the rule never fires: the preflight refuses the exact case the rule now handles

A cross-fitted `TMLE(outcome_by_arm=True)` whose outcome learner is a package `SuperLearner` is
refused before any learner runs. That includes the default learner (`outcome_learner=None`). The
refusal hits every fold whose arm complement has **0** rows of one outcome class:

```
# same fixed split as TestPerArmOutcome, outcome_learner left at the default
DataError cross-fitted TMLE cannot fit the outcome learner because repeat 0, fold 0's training
complement holds 0 respondent(s) in arm 1 with outcome 1. The outcome learner is a package
SuperLearner with a classification task, and its inner stratified split needs at least two rows in
each class of its target in each training complement. ...
```

The check is `_super_learner_complement_shortfall` (`src/cleverly/estimators/tmle.py:3649-3688`,
`if count < 2` at :3686, raised at :3508). With 0 rows of a class, the complement holds one value,
so `ConstantFit` takes the fold and no Super Learner runs (`_nuisance.py:1137-1149`). The stated
reason is therefore false for count 0. It stays true for count 1.

The new technical-reference table (`point-treatment-tmle.md:1040`) says without qualification that
"that arm's regression in the fold is the value". The preflight table at
`point-treatment-tmle.md:441-455` lists the outcome, response and treatment role targets but not the
per-arm one.

**Remediation.** Pick one:

- (a) Preferred. In `_super_learner_complement_shortfall`, skip a class with count 0 for the outcome
  role whenever the rule applies: binary classification target, no `classes`, cross-fitted or
  per-arm. Keep the count-1 refusal. Add a test on the default learner and a mutation control that
  restores `count < 2`.
- (b) Document that a package `SuperLearner` is refused first. Add that to the new table and to the
  preflight table's role list.

Also check the DR-TMLE leave-two-out Super Learner preflight for the same 0-count case.

### M-2. The per-arm leave-two-out branch of the rule has no witness, and a deletion mutation survives

`fit_inner_designs` passes `constant_folds=constant` on two paths: the pooled call
(`_nuisance.py:2969`) and the `_fit_outcome_by_arm` call (`:2953`, used by
`DRTMLE(outcome_by_arm=True, reduced_crossfit="foldwise")`). The tests only reach the pooled call.
Deleting the argument at :2953 passes every relevant suite:

```
$ (worktree with `constant_folds=constant,` removed at :2953)
$ pytest -q -n 4 tests/unit/test_constant_target_in_fold.py tests/unit/test_drtmle_crossfit.py tests/unit/test_outcome_by_arm.py
157 passed in 14.27s
```

The path is reachable. Fixed split, 4 folds, arm-1 rows outside folds {0, 1} all `Y = 1`:

```
branch : OK ate=0.2032  pair{0,1} arm-1 inner at fold-1 rows: [1.]
mutated: raise ValueError This solver needs samples of at least 2 classes in the data, but the data contains only one class: np.int64(1)
```

This is the CLAUDE.md "Scientific changes" rule: a new guard needs a witness that fails when the
guard is wrong. **Remediation.** Add `TestLeaveTwoOutOutcome` cases with `outcome_by_arm=True`:
assert that the pair's arm slab equals the value, and add the `_without_constant_folds` mutation.

### M-3. Eric's gate: none of the new fit behaviours is in the capability sweep

progress.md (05:40) says new fit kinds join the capability sweep `KINDS`
(`tests/unit/_capability_sweep_support.py:996`). This PR adds three fit behaviours that used to
raise:

1. a cross-fitted per-arm fit with a constant training fold;
2. an in-sample (or all-folds) per-arm fit with a constant arm;
3. a DR-TMLE foldwise fit with a constant leave-two-out complement.

`KINDS` has no constant-arm, constant-fold or `outcome_by_arm` kind:

```
$ grep -n "outcome_by_arm\|constant_arm" tests/unit/_capability_sweep_support.py
(no match for either kind; the one hit, line 225, is a weights docstring)
```

My manual sweep ran every plot, `validate`, refute and sensitivity call on fits (1), (2) and (3).
Most rows either run or refuse with a reason. The exceptions are B1, m-4 and m-5. Nothing gates
any of this.

**Remediation.** Add kinds for (1) and (2), and for (3) if the DRTMLE rows are swept, each with its
row snapshot. Kind (2) should snapshot: `evalue` refused with the constant-cell reason, the plug-in
bound rows, the B1 fix, and the score-equations row (m-4). Add them to the plot matrix once Fix-13
lands.

## Minor

### m-1. The claim that no registered study moves is right, but part of its reasoning is wrong, and the grep is not recorded

The plan's argument (3.1) and the docstring of `tests/studies/fractional_glm.py` say "only a draw
that raised today can change". That is false. Learners that tolerate a one-class target used to
run on a constant fold and returned something other than the exact value:

```
# origin/main, 50 rows, y = 0, predict_mean(..., "classification").max()
HGB 2.2204460492503083e-15   RF 0.0   Dummy 0.0   QBGLM 1.012781505310998e-12   SL 0.0   SL-notask 0.0
```

`HistGradientBoosting` is used in `drtmle_foldwise`, `ep_cate` and `conditional_projection`, and
`QuasiBinomialGLM` in many manifests. On those learners a constant fold now moves by at most about
1e-12 before bounding. TMLE targeting erases that, because `shrink_probabilities` maps both values
to `1 - alpha` = 0.0005. The DR-TMLE inner slabs and the nuisance report read the predictions
unbounded, so the change there is at rounding level. The conclusion holds. The failure-record scan
supports it:

```
$ scan of all 313 committed .parquet files for /at least 2 classes|IRLS did not converge|only one class|did not converge/i
313 parquet files scanned   (no hits)
$ property-failures.csv messages (5 studies): empty_design_cell, truncation_active, GLM singular, survival reaches zero
(no two-class or IRLS text)
```

Plan 3.1 asked for the grep result in `rows/X54/progress.md`. It is only in the commit message
(progress.md has 7 lines and no PR A entry).

**Remediation.** Restate the argument: "a draw changes only where the learner raised, or returned
a value within 1e-12 of the constant, which the targeting bound erases". Record the scan in
progress.md.

### m-2. The targeting-bound assertion is tautological

`test_constant_target_in_fold.py:127-128` calls `shrink_probabilities` itself and asserts its
output. It never checks that the targeting step started from that value, which is what plan 4.1 n1
asks for. **Remediation.** Assert on what the fit stored: the targeted predictions on the fold-1
arm-1 rows are finite and strictly inside (0, 1), and the fluctuation's offset equals
`logit(1 - alpha)` there. Then a targeting path that skipped the bound would fail the test.

### m-3. The outcome log loss of a model with constant folds is set by the report's clip constant

`_binary_report` clips at 1e-12 (`src/cleverly/validation/nuisance.py:1236`). Each held-out event
on a fold predicting exactly 0 therefore costs log(1e12), about 27.6. On the cross-fitted example
the outcome log loss is 2.9055, against 0.69 for the treatment model, and the summary still says
"The models show no problem these metrics can detect". **Remediation.** Add a note to the
fold-omission line that the log loss of a constant fold depends on the clip, or compute it on the
targeting-bounded predictions.

### m-4. `validate()` marks score equations failed on a constant-arm fit without naming the cause

In-sample per-arm, constant arm 1:

```
fit warning: ConvergenceWarning: targeting step did not drive the relative score below 1e-10 after 20 iteration(s) ... epsilon ran away
score_equations | failed | 10 score row(s); worst abs(score) / threshold = 1.76e+05
  ey1 influence curve ratio 1.763210e+05 passed False; rr 1.07e+05; or 5.94e+04
```

A logistic fluctuation has no finite maximum-likelihood epsilon when every arm-1 residual has the
same sign. The pooled path on `origin/main` gives the same row, so this is older than PR A, but PR A
now reaches it through the per-arm fit. The estimates involved already withhold their intervals.
**Remediation.** Have the score check report rows whose estimate is `constant_arm_cell_plugin` as
withheld with the status text, not as failed. This could go with B1 or Fix-13.

### m-5. Two plots fail with `AttributeError` on every point fit, new or old

```
plotting.weights(point TMLEResult)          -> AttributeError: 'RepeatFit' object has no attribute 'fits'
plotting.targeting(TruncationCurve)         -> AttributeError: 'DataFrame' object has no attribute 'score'
```

Both reproduce on an ordinary in-sample fit with a non-constant outcome, so they are not caused by
PR A. They still break Eric's "refuse with a stated reason" rule. **Remediation.** Route them to
Fix-13 (plot matrix) as typed refusals. No change in PR A.

### m-6. The new section's link points to a section that does not state the refusal

The table row at `point-treatment-tmle.md:1039` says the complement refusal is stated "as
[weights, strata, and clusters](#weights-strata-and-clusters) states". That section (from :502) has
no both-classes row. The rule is in "The preflight" table (:441-455), under the stacked CV-TMLE
heading. **Remediation.** Link to the heading that holds the preflight table, and update that
table's role list as in M-1.

## Nit

- **n-1. Section framing and wording.** The heading "A fold with one outcome value" and its lead
  sentence say "cross-fitted", but the table also covers the in-sample per-arm arm. "A penalized one
  returns a value short of it" is loose: sklearn's default penalized `LogisticRegression` refuses
  the target, and HGB returns 2.2e-15. The last paragraph has one overlong source line.
- **n-2. LP tolerance.** HiGHS reports a separable design with margin 1e-9
  (`x in [-1,-1e-9] U [1e-9,1]`) as not separated (`tiny-margin LP: False`). The fit then falls to
  the deviance rule. That is a numerical limit, but the docstring says the program "decides".
  Mention the solver tolerance.
- **n-3. Mechanism guard.** The guard keeps the rule off mechanisms only through
  `classes is not None` (`_nuisance.py:1134-1135`). The binary recording and missingness mechanisms
  (`:2485`, `:2511`, classification, no `classes`) would accept `constant_folds` without a word.
  No path passes it today. A comment or an assertion would keep it that way.
- **n-4. Stale wording.**
  - The test module docstring cites a longitudinal heading "A fold with one target value". The
    heading is "A node with no event" (`longitudinal-tmle.md:1037`).
  - `tests/canonical/weighted_lmtp_ltmle/README.md:15-16` says the n = 200 probe stops on
    `quasibinomial IRLS did not converge` because the rows separate. If that separation is
    complete, the learner now keeps the last iterate. Rerun the probe or reword.

---

## Checks that pass (no finding)

**1. The constant-target rule.**

- One is the MLE of P(Y = value) on a one-valued binary training set. `ConstantFit` predicts it
  (`_nuisance.py:1281`).
- Targeting maps exact 0 to `1 - alpha` = 0.0005 before taking logits (`shrink_probabilities`). A
  binary outcome refuses `q_bounds`.
- No inf or nan appeared anywhere I looked. Cross-fitted per-arm with a constant fold gave
  `ate` -0.371032 with a finite SE. I also checked `one_step`, `targeting_scheme="fold"`,
  clusters, weights, linear fluctuation and `n_bootstrap=20`. Each ran with finite psi and SE
  (one_step and bootstrap: ate -0.3730, se 0.0682). The fold scheme warns `separation_suspected`
  on 2 of 3 folds, which comes from my synthetic law.
- The statuses match the pre-existing pooled path exactly. In-sample per-arm and pooled both give
  `ate`, `att`, `atc`, `ey1`, `rr` and `or` as `constant_arm_cell_plugin`, with `ey0` showing its
  interval, and psi values agreeing to within 1e-4 (`ate` -0.532686 per-arm against -0.532695 pooled). The same holds with missing outcomes plus clusters, weights,
  `par` and `paf`. `par` and `paf` keep their interval under the documented "natural course reads
  none" policy.
- Missing treatment with `treatment_delta` gives the same statuses on both paths.
- A constant fold changes no status, as documented.
- No path returns a different estimand. One older issue remains: with a constant arm, the `rr` and
  `or` point estimates (0.000938, 0.000438) are artifacts of `alpha`. They are withheld but still
  printed.

**2. M1: the treatment mechanism never takes the rule.**

- Mutation A passes `constant_folds=constant` to the inner mechanism call at `:2914`. Two tests
  fail: `test_past_the_preflight_the_mechanism_fold_still_raises` and
  `test_the_pair_predicts_its_one_value`.
- Mutation B does A and also removes the guard. Two tests fail: `test_past_the_preflight...` and
  `test_the_rule_on_the_mechanism...`, with "shape mismatch ... (40,) ... (40,2)".
- The pins are real.

**3. LP separation.**

- The formulation is right. A strict separator scaled to margin 1 gives
  `s_i x_i'b >= 1`. The intercept column is included (`design = column_stack([1, X])`). Only
  positive-weight rows count, and a fractional target returns False.
- In 90 random separated designs (n in {40, 320, 2000}, covariate scale in {1e-3, 1, 1e3}) the LP
  returned True every time, and the last step lowered the deviance every time. All 90 took the
  separation branch with finite coefficients.
- A quasi-complete design gives `LP: False` and keeps the old deviance rule (it warns as
  quasi-complete). An overlapping design gives `LP: False`.
- Fits that converged are untouched, because only the exhausted-loop branch changed
  (`test_a_converging_fit_takes_the_same_iterates`).
- The LP runs only when the loop is exhausted. Cost: 1.2 ms at n = 40, 7.1 ms at n = 2,000 and
  72 ms at n = 20,000.

**4. Witnesses and mutation controls.**

- Present and failing correctly for: the fold rule (per-arm, in-sample, leave-two-out pooled), the
  mechanism guard, the deviance clause, zero-weight rows, fractional targets, and the 12 N1 draws.
- The exception is M-2.

**5. Registered studies.** Sound in substance (m-1).

**6. Docs.**

- `python -m tests.prose` leaves no unjudged findings, and `test_documentation_prose.py` passes.
- Links pass. Paragraphs are 5 sentences or fewer.
- The docstrings follow numpydoc (`fold_omission : str or None`).
- Accuracy problems are listed in M-1, m-6 and n-1.

**7. Eric's requirement.** I ran every plot, refute, validate and sensitivity call on fits (1),
(2) and the DRTMLE fit (3):

- Fit (1): every call runs or refuses with a reason, apart from the old m-5 plots.
- Fit (2): B1 and m-4.
- Fit (3): score passed, `corrections` passed, the omitted-variable rows refused with a reason,
  `evalue` completed, and all four plots ran.

---

## Confirmation (remediation 3f0dde5, af99c35, 29a1995)

**Verdict: merge.** B1 and M-1 to M-3 are fixed correctly, and I found no new defect of blocker or
major severity.

I ran targeted tests only, on HEAD 29a1995:

```
$ pytest -q -n 4 tests/unit/test_constant_target_in_fold.py tests/unit/test_fractional_glm.py tests/unit/test_sweep_coverage.py tests/unit/*marginal*.py
168 passed, 2718 warnings in 1119.64s
$ pytest -q -n 4 tests/unit/test_capability_row_sweep.py tests/unit/test_plotting_result_matrix.py -k "constant_fold or constant_arm or constant_pair"
36 passed in 11.45s
$ pytest -q -n 4 tests/unit/test_documentation_prose.py tests/unit/test_documentation_links.py
4715 passed in 11.43s
```

To check the mutation controls, I edited a worktree of HEAD and ran
`tests/unit/test_constant_target_in_fold.py` against each edit:

| mutation | result |
| --- | --- |
| M-2: drop `constant_folds=constant` from the per-arm leave-two-out call (`_nuisance.py`) | 1 failed, 21 passed |
| M-1: disable the count-0 exemption (`if False:`) | 1 failed, 21 passed |
| M-1: widen the exemption to `count <= 1` | 1 failed, 21 passed |
| B1: `withheld = None` in `marginal_sensitivity_bounds` | 4 failed, 18 passed |

### Each finding

- **B1: fixed.**
  - `marginal_sensitivity_bounds` now refuses with `inference_gap` and the status text whenever the
    bounded estimate withholds its interval. For an unreported estimand, it refuses when an arm the
    estimand reads holds one observed value.
  - The assessment row and the call agree. The default estimand is refused through the row, and a
    named estimand is answered by the call.
  - A selecting C-TMLE keeps its exemption.
  - Any withheld status now refuses, not only the constant cell. That is the correct direction.
  - The one registered study that reads these bounds, `marginal_bound_limit_coverage`, cannot move.
    It runs SH2 binary at n = 8,000 with prevalence near 0.33, and `properties.csv` shows 0 failed
    replicates in every cell, so no ATE draw there withholds its interval.
  - The refusal is documented in the `validation-methods.md` table.
- **M-1: fixed.**
  - The new rule sits at `tmle.py:3686`: `count == 0 and role == "outcome" and binomial`.
  - It reaches only the outcome role. For the pooled outcome, a complement with no rows of a class
    is still refused earlier by the training-support check. A complement with one row of a class is
    still refused, which a test pins.
  - The doc table and the role list now name the per-arm target.
- **M-2: fixed.** `test_a_per_arm_pair_predicts_its_one_value` and its mutation control are in
  place, and the mutation above fails the suite.
- **M-3: fixed.**
  - `KINDS` gains `per_arm+constant_fold`, `per_arm+constant_arm` and `drtmle+constant_pair`. Each
    has a fit-time precondition assert and a row snapshot.
  - `per_arm+constant_arm` leaves out the E-value and marginal-bounds rows, so both are expected to
    refuse.
  - `test_plotting_result_matrix.py` loops over `KINDS`, so the plot matrix covers the new kinds.
- **Minors.**
  - m-2 is covered by the new targeting-bound test, m-3 by the log-loss note, m-4 by the
    `_constant_cell_cause` clause, and m-6 by the relinked preflight.
  - n-1 and n-4 are handled: the section is renamed, the `dr-tmle/targeting.md` anchor is updated,
    and the weighted-LMTP README is reworded.
  - n-3 is handled by a comment on the guard.
  - m-1 still stands: the progress.md record is not in the code diff, so it needs checking in the
    plans repo.
  - m-5 still belongs to Fix-13.

### The merge

`af99c35` merged cleanly:

- `git show --remerge-diff af99c35` is empty.
- No file was changed on both sides since `709e2207`.

Main brought `tests/unit/test_sweep_coverage.py` (Fix-14), which passes with the new kinds in
place.

### The implementer's residual: Super Learner on a leave-two-out pair with one row of a class

**Minor, not this PR.** It is unchanged from main and should become a follow-up item.

In a foldwise DR-TMLE fit whose outcome learner is a package `SuperLearner`, a pair whose
complement holds exactly one `Y = 0` row raises inside the learner. The error is the same on HEAD
and on `709e2207`:

```
HEAD: 1 rows of Y=0 outside pair: ValueError cannot cross-fit: the rarer class has only 1 member(s), so no split into two folds exists
MAIN: 1 rows of Y=0 outside pair: ValueError cannot cross-fit: the rarer class has only 1 member(s), so no split into two folds exists
```

Some context:

- With no `Y = 0` row outside the pair, the fit runs on both branches (`ate` -0.003689). On main
  the Super Learner itself handled the single class. On HEAD `ConstantFit` handles it.
- So PR A turns no raise into a run and no run into a raise here, and Eric's gate (new fit
  behaviour) does not apply.
- The message gives the cause but no remedy.

**Follow-up.** Extend `refuse_untrainable_leave_two_out` with the package Super Learner rule of two
rows in each class held by the pair complement. It should name the pair and
`reduced_crossfit="pooled"`.

---

## Bootstrap check: does the QuasiBinomialGLM separation change move a registered study?

**Conclusion: (a) No study can move.** No registered study refits the GLM inside a loop that drops
raising fits and has ever had such a fit raise. Neither regeneration nor a provenance-revisions
line is needed.

I checked a scratch worktree of `origin/claude/project-thread-49byk0` at 46af5337, with `cleverly`
imported from that worktree's `src`. A second worktree of `origin/main` at 80895cf8 served as the
baseline.

### Which loops drop a fit that raises

- **The package refit bootstrap is the only one.** It is `_run_draws`, in
  `src/cleverly/inference/bootstrap.py:855-890`, which catches `except Exception` and counts the
  replicate in `n_failed`.
- **Nothing else swallows a GLM fit.** The other `except Exception` blocks in `src/cleverly/` are in
  `longitudinal/regimen.py:522,553`, `longitudinal/estimator.py:1491,5732`, `serialize`, and the
  `ctmle`/`drtmle`/`iptw` learner-inspection helpers. Each of them either re-raises or wraps a
  clone, a policy or a preflight. The Super Learner's candidate loop (`super_learner.py:516`) does
  swallow, but no study puts `QuasiBinomialGLM` in a library: of the studies that import both
  classes, `canonical_mtp_policy_variance.py:320,346` passes the GLM directly and uses the default
  library.
- **The study replication framework drops nothing silently.** It writes failure records with the
  exception text. My first review scanned all 313 committed parquet files and every
  `property-failures.csv` and found no IRLS or two-class text.
- **The `failure_probe` in `longitudinal_sdr_properties.py:1416` and the `pilot.py` excepts are not
  registered output.** The probe is a pilot, and the pilot excepts guard git, file system and
  table refusals.

### Which registered studies refit the GLM in that bootstrap

I listed every study module that imports `fractional_glm` and also uses `n_bootstrap`.

- **The bootstrapped scenarios (single-fold, no MSM, `B_GATE = 199`, BCa):**
  - `long-horizon-ltmle`: binary_k3, binary_k4, binary_k5.
  - `long-horizon-sdr`: 11 scenarios, from sdr_binary_k3 to sdr_policy_k5_taper.
  - `long-horizon-categorical-ltmle`: 9 scenarios, from categorical_k3 to categorical_k5_mix.
- **Excluded:**
  - `full-refit-bootstrap` fits cell-mean learners, not the GLM.
  - `known-mechanism` does not use the GLM.
  - `canonical_known_node_mechanisms` uses the GLM but runs no bootstrap.

### What the committed artifacts say

- **They cannot answer the question directly.** `long_horizon_primary.rows` computes `n_failed`
  (line 278), but the primary loop drops that column. `replicates.parquet` keeps 14 columns and no
  `n_failed`.
- **The `truth_boot` pilots that keep `n_failed` are not committed.**

So I reproduced the replicates instead.

### Reproduction at PR A's head

**Method.**

- I wrapped `QuasiBinomialGLM.fit` in-process. The bootstrap refits run in-process, so the wrapper
  saw every one of them.
- For every fit that took PR A's new branch ("steps: complete separation"), I refitted with the
  `origin/main` learner. The baseline was `git show 709e2207:tests/studies/fractional_glm.py`. I
  counted the refits that raised there.
- I compared each reproduced replicate's rows with the committed cleverly rows (same scenario,
  replicate and n).

**Results.** Each run took 3 to 144 s.

| scope | replicates | GLM fits | took the separation branch | raised on main | `n_failed` |
| --- | --- | --- | --- | --- | --- |
| ltmle binary_k3 (n = 4,000) | 0-39 | 2,400 each | 0 | 0 | 0 |
| sdr sdr_binary_k3 (n = 4,000) | 0-39 | 1,000 each | 0 | 0 | 0 |
| ltmle binary_k4 (n = 16,000) | 0-2 | 3,200 each | 0 | 0 | 0 |
| categorical_k3 (n = 28,000) | 0-1 | 3,600 each | 0 | 0 | 0 |
| every other bootstrapped scenario of the three studies (18 scenarios) | 0 | 400 to 6,000 each | 0 | 0 | 0 |

That is about 1.0e5 bootstrap GLM fits and 6.9e3 bootstrap refits.

Against the committed rows:

- Estimates, standard errors, every contrast row and every BCa row match to at most 3.3e-16 in
  every case. For example, `ltmle/binary_k5 r=0: max|diff| excl. Wald-mean CI=9.71e-17`.
- The BCa limits and the bootstrap SD read the whole set of bootstrap replicates, so a dropped or
  restored refit would show there. None did.

### Observation unrelated to PR A

The Wald **mean** rows' `ci_lower` and `ci_upper` differ from the committed rows by up to 0.0114
(binary_k3 r=0: 3.49e-04 and 5.10e-04).

- The cause is the scale. Current code builds a logit-scale interval for the bounded mean
  (`expit(logit(p) ± 1.96·se/(p(1−p)))` reproduces the gap exactly), while the committed rows hold
  the identity-scale interval.
- The same numbers come out of `origin/main` 80895cf8. This is drift on main, not caused by PR A.
- The fast tier recomputes verdicts from the committed artifacts, so nothing fails. The coordinator
  may still want a main-side item to say whether this is a declared result-neutral change or a
  pending regeneration.
