# X11 PR H study design review: `learned-rule-arms`

Reviewed: `X11-H-study-design.md` (deviations, open questions 1 to 4) against `X11-wave2-plan.md`
rev 2.1 section 5, the wave-2 plan review (finding 9), `X11-H-impl-notes.md`,
`X11-H-impl-review.md` (the eight study-design answers), the pilot script
`scripts/X11-H-calibration-pilot.py`, and the G and F2 study design reviews as precedent. Code:
worktree `/home/user/x11-pr-h`, branch `x11-pr-h` at f602294 (declaration) on b8e82f5:
- `tests/studies/_learned_rule_arms_law.py`, `learned_rule_arms.py` and
  `learned_rule_arms_properties.py`;
- `tests/canonical/learned_rule_arms/` (README, `regenerate.py`);
- the edit to `tests/canonical/learned_rule_run.py` and its ledger row;
- the design, harness and cross-study seed tests.

Rules: `CLAUDE.md`, `method-benchmarking.md` (independent evidence, property failures, red cells),
`testing-strategy.md`. Reviewer: Opus, 2026-11-01.

No declared study was run. I ran these:
- `test_learned_rule_arms_design.py`, `test_learned_rule_arms_harness.py`,
  `test_learned_rule_study_harness.py`, `test_study_provenance.py`,
  `test_learned_rule_contrast_design.py` and `test_fold_evaluated_strata_design.py`: 262 passed
  (`-n 4`, 51 s).
- **A second pilot.** The declarer's pilot script, unchanged except for the label (99137761) and
  the cell loop (`missing_quadratic` and `declared` only). The label is no registered record or
  resampling seed, no declared sample seed, and appears nowhere in either repository. It drew
  4,000 draws of each cell at n = 2,000 on 4 jobs: no fit error, no solver warning, rule L4 on
  every row and stored fold rule, 0.303 and 0.267 s per fit. Script, rows and readers:
  `scratchpad/hreview/probe.py`, `out/*.parquet`, `sizing.py`, `calsize.py`, `resize.py`.
- The smoke command of the record (`--replicates 4 --jobs 2 --allow-failures
  --property-harness-check 3`), into the scratchpad with `--cache` there. It exited 0.
- Source reads of scikit-learn 1.9.1's `LogisticRegression` and a `-W error` fit of both forms.
- A normal-approximation flip probability of the `drop_w1` fold rule (finding 2).

The worktree is unmodified (`git status` clean).

## Verdict: RUN AFTER FIXES

The design is sound. No count, threshold, law, learner, cell or seed needs to change, and nothing
blocks the run. The second pilot settles open question 1 in the safe direction. Pooled with the
first, it gives 1,200 coverage draws a pass probability of 0.976 under the declared rule. So
**no resize** (finding 1). The calibration count stays at 3,200, although the pooled pilot alone
would accept 2,800.

Three should-fix findings change the record and hashed module text, so land them before the run:
- Finding 1: replace the robustness paragraph and open question 1 with the second pilot.
- Finding 2: disclose the `drop_w1` cell correctly. Its limit has no near tie, but its fitted
  rule has not settled at n = 2,000. That explains the targeted arm's SE ratio of 0.937.
- Finding 3: the properties module's text omits the 1.0004 caveat, and the record omits that the
  `missing_quadratic` limit is exact on arms 0 and 1.

Findings 4 to 8 are rulings, registration chores and run notes.

## What I checked and found correct

| item | judgment |
| --- | --- |
| subject and key | **Correct.** `TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, targeting_scheme="pooled", g_bounds="auto")` with `ArmLogistic` (marked parametric) and `LogisticRegression(C=inf, max_iter=5000)` on `(W1, W2)`. `test_the_fit_keys_three_arms_fold_evaluated` pins the key |
| law | **Correct, and chosen before any draw.** `g0` min 0.166 (pinned). The arm blips give three regions, and arm 2's quadratic is the omitted term. Quadrature alone picked the law against conditions that were declared first. The record says so, and it lists the review's example law that failed them |
| learner limits | **Correct.** `population_coefficients` solves the logistic score equations with weights `g0 x trapezoid mass` and target `Qbar0`. That is exact for a GLM because the score is linear in `Y`. `declared` reproduces `Qbar0` to 1e-10. The 10^6 fit agrees within 0.06 on coefficients and 0.002 on shares and disagreement. Shares, P(gap < c) for c in {0.005, 0.01, 0.02}, gap quantiles and disagreement 0.0705 are all pinned (impl review answers 1 and 6) |
| margin gate | **Correct and read by code.** `gated()` reads `LIMITS`, which the design test recomputes. Both law cells pass: shares at least 0.175 and 0.2455, P(gap < 0.01) 0.0159 and 0.0183. `drop_w1` fails the gate on its shares, as the deliberate-mutation test shows. The gate is on exact limits, so being close to 0.02 carries no sampling risk |
| Corollary 2 ratio | **Correct.** `_predicted_se_ratio` projects `D = 1{A=d}(Y-Q)/g + Q`, at the limit rule and true `g0`, onto the multinomial scores `(1{A=b} - g_b)(1, W1, W2)`, b = 1, 2. It returns exactly 1 at `declared` and 1.000445 at `missing_quadratic`. The nonzero witness (every arm shifted by `0.15 W1`, rule unchanged) returns more than 1.005. Pilots: SE ratio 0.9953 and 1.0208 (pooled 1.008); oracle/SD 1.0115 in the probe |
| truth | **Correct.** For each fold, `harness` refits through `fit_on_rows` and takes the argmax at the three arms (lowest code on a tie). It requires the realized rule on validation rows and `fold_rules[:, v]` on all n rows. It checks `arm_design` against `counterfactual_design` and integrates `Qbar0(d_v(W), W)` on the RM30 grid, with weight 1/V. Mutation tests cover a one-row flip, an off-fold stored-rule flip and the tie. `truth_varies_by_replicate=True`. Rule L4 held on all 8,000 probe draws |
| untargeted arm, margin columns | **Correct.** `untargeted_estimate` is the 1/V average of out-of-fold plug-ins at the realized arms. `margin_columns` reads `outcome.arms` without unscaling. That is right because the binary outcome's `OutcomeScaler` is the identity (checked: max difference 0). Future reuse on a continuous outcome would need `unscale_levels` |
| controls | **Correct, pilot-checked twice.** x0.8: 0.7989/0.8818 (pilot), 0.7993/0.8780 (probe). Noise: 0.7092/0.8260 and 0.7118/0.8375. Coverage control x0.6: 0.7508 and 0.7668, at least 0.15 below the floor. The x0.6 factor was declared before the pilot. Its condition (it fails at a true ratio of 1.30) is pinned. Factors and the 0.5 displacement predate the pilot |
| `PROPERTY_RULES` | **Complete and read by code.** `calibration_rule(None)`, `COVERAGE_RULE` (bias, floor and below-floor clauses reading `margins.calibration_coverage[0]`, the same value `coverage_verdicts` reads), and `necessity_rules(TARGETING_NECESSITY)`. `TARGETING_NECESSITY` reads `TARGETING_DISPLACEMENT` and `truth_varies`. `test_the_declared_rules_reproduce_the_studys_verdicts` passes. The diagnostic has no rule (`rule_for(...) is None` is pinned). `coverage_verdicts` and `COVERAGE_RULE` are byte copies of G's |
| lost-fit accounting | **Correct.** `_cells_of` lists 4, 3 and 2 cells per fit, including derived controls and the margin row, and the parametrized test pins each cost |
| seeds | **Correct.** The record seeds 20268111/2 are unused (pinned). The named streams are distinct. 6,800 own sample seeds, all distinct. Every rule-L3 suffix is `()`. No coincidence with RM30 or another X11 study: the expected count is about 0.3, so zero is unremarkable. The smoke record draws no declared seed. The 20263101 to 20268111 change happened before any draw, and the test caught it: seed hygiene |
| edits outside the study | **Result-neutral and declared.** `learned_rule_run.py` changes only `declared_sample_seeds()` and its docstring, which only a smoke run calls. The ledger's `current` hash `1fed6cd5…` equals `sha256sum` at f602294, and no manifest hash moved. E1, E2, F1, F2, G and `TestTheSeedRules` (+6,800) add H to their unions |
| support row | **Declared once and consistent** across the record, `SUPPORT_ROWS` and its comment, and the README: `fold_evaluated`, `treatment=("arms3",)`, the measured configuration only. The condition names every verdict the row reads (primary bias, floor and SE sanity, all calibration, both coverage, necessity). The red route is declared (F2 finding 2 applied). `arms4` and the listed compositions stay experimental |
| manifest modules | **Complete** (`test_the_module_list_holds_every_study_specific_import`, `test_study_provenance`) |

## Findings

### 1. SHOULD-FIX, before the run: replace the robustness reading and open question 1 with the second pilot. No resize

**The stress test is computed correctly.** Unlike G's, it does not count pilot error twice.
`_coverage_pass(R, shifted, None)` reads the coverage as known at one pilot SE below the reading
(0.9481), and adds only run error to the floor and ceiling legs. The bias leg keeps its
predictive pilot error, which is immaterial here (0.9999). I reproduced the numbers:

| coverage cells, R | declared rule (predictive) | conditional at 0.9481 (record) | double-counted at 0.9481 (G's error, for contrast) |
| --- | --- | --- | --- |
| 1,200 | 0.953 | 0.907 | 0.880 |
| 1,600 | 0.989 | 0.976 | 0.953 |

The calibration stress test is also right: `cell_pass(0.9986 - σ_P, 3,200)` = 0.952, against a
double-counted 0.889. At R = 1,200 the floor needs an observed coverage of at least 0.940 (exact
99% lower bound at least 0.92). The predictive 0.953 therefore sat right at the target.
That makes a second pilot worth running, as it was in G and F2.

**The second pilot (label 99137761, 4,000 draws per cell):**

| reading | pilot (20268801) | probe (99137761) | pooled 8,000 |
| --- | --- | --- | --- |
| `missing_quadratic` coverage | 0.9515 | 0.9535 | 0.9525 |
| `missing_quadratic` std. bias | -0.0062 | +0.0066 | +0.0002 |
| `missing_quadratic` SE ratio | 0.9953 | 1.0208 | 1.0081 |
| coverage control (x0.6) coverage | 0.7508 | 0.7668 | 0.7588 |
| `declared` SE ratio | 0.9986 | 0.9991 | 0.9988 |
| `declared` coverage | 0.9500 | 0.9535 | 0.9518 |
| `declared` std. bias | -0.0108 | +0.0378 | +0.0135 |
| x0.8 / noise SE ratio | 0.7989 / 0.7092 | 0.7993 / 0.7118 | |
| margin: mean disagreement, near tie, min share (`declared`) | 0.0361, 0.0165, 0.177 | 0.0367, 0.0165, 0.177 | |
| margin: same (`missing_quadratic`) | 0.0385, 0.0183, 0.246 | 0.0379, 0.0182, 0.246 | |
| draws losing an arm (both law cells) | 0 | 0 | |

The declared rules, unchanged, give these results:

| input | coverage rule: R, P | P(coverage) at 1,200 | calibration rule: R, P | P(calibration) at 3,200 | P(primary) at 1,200 |
| --- | --- | --- | --- | --- | --- |
| pilot alone | 1,200, 0.953 | 0.953 | 3,200, 0.952 | 0.952 | 0.99999 |
| probe alone | 1,200, 0.979 | 0.979 | 3,200, 0.952 | 0.952 | 0.99999 |
| pooled 8,000 | 1,200, 0.976 | 0.976 | 2,800, 0.954 | 0.975 | 1.00000 |

The stress test on the pooled reading puts the coverage one pooled SE adverse, at 0.950, and
gives 0.953 at 1,200. The record's 0.948 now sits 2.4 pooled SEs below the pooled reading. The
missing-quadratic SE ratios differ by 1.5 combined SEs between the pilots, which is noise. Their
pooled 1.008 agrees with the predicted 1.0004.

**Ruling on open question 1: keep 1,200. Keep 3,200 too.** The probe reproduces both counts on
its own. The pooled reading would lower calibration to 2,800, but the declared count errs toward
more draws, as in G finding 1. Lowering it now would gain nothing and would move the seeds. A
resize before the run, under the declared rule and disclosed, would have been allowed. None is
called for.

Fix:
- Replace "Robustness without double-counting" and open question 1 with the two tables above.
  State that the stress test was already conditional, and that the reviewer's probe prompted the
  update. Change the README's sizing sentence ("with the coverage known at one pilot SE lower,
  that count passes with 0.907") to quote the pooled reading.
- Optional: pin `REVIEW_PROBE` in `test_learned_rule_arms_design.py`, with a test that the
  declared rules on the pooled readings accept at most the declared counts. G's finding 1
  suggested the same.

### 2. SHOULD-FIX, before the run: the `drop_w1` cell is a sound necessity test, but its limit and its unsettled finite-sample rule must be disclosed correctly (open question 4)

**The limit.** The record's limit table gives "n/a" for the `drop_w1` gap. The limit is
constant in `W1`. Arm 1 leads arm 0 by 0.0245 at `W2 = 0` and by 0.0720 at `W2 = 1`, and it
leads arm 2 by 0.053 and 0.224. So P(gap < 0.01) = 0 at the limit, and the gate refuses the cell
on its shares (0, 1, 0) alone.

**The finite sample.** The fold rule has not settled at n = 2,000. A training fold has about 300
rows per arm at each `W2`, so arm 1's cell mean minus arm 0's has SD 0.041 at `W2 = 0`. That
puts the limit gap at z = 0.6, and a fold learns arm 0 there with probability about 0.27. The
pilot shows the result:
- every fold learned the limit rule (1, 1) in only 1,702 of 4,000 draws;
- the near-tie share was 0.123;
- 92% of draws left an arm with no row.

This is the weak-limit situation of F2's finding 3, but in the cross-fitted design. Each fold's
target is the value of that fold's own learned rule, so a flip does not bias the targeted value.
The pilot's targeted bias was -0.07 SD. G's D3 ruling applies the same way.

**Ruling: not degenerate, and the necessity verdict is sound.** The untargeted plug-in's limit
bias is 9.39 SEs at the limit rule. It is at least 1.78 SEs for every rule that uses arm 1
(pinned). The one rule without bias, arm 0 everywhere, needs arm 0 to lead at both levels. At
`W2 = 1` that happens with z of about -1.7, so a fold learns it with probability near 0.01, and
no limit is near it. The pilot displacement was 6.05 SDs. The cell
tests what the plan asks: that the fluctuation removes the confounded plug-in's bias through
`W1`. It does not test the multi-arm argmax at its limit. At the limit the parameter is the
static mean `E Qbar0(1, W)`, and the two law cells carry the multi-arm claim.

**The targeted arm's SE ratio of 0.937 and coverage of 0.935** are the cost of an unsettled rule
(C3a not reached at n = 2,000). They are not a defect, and no verdict reads them.

Fix:
- In the record's limit table, give the `drop_w1` gaps (0.0245 and 0.0720, P(gap < 0.01) = 0)
  and say that the gate refuses the cell on its shares only.
- Rewrite open question 4 with the paragraph above. Add it to "What registration must state":
  quote the targeted arm's SE ratio and coverage as a weak-margin reading. Do not present them
  as calibration evidence, and do not describe the cell as valid inference under a misspecified
  outcome model.
- In the hashed `NECESSITY_FAMILY` comment of `learned_rule_arms.py`, add: "its fold rules have
  not settled at n = 2,000 (the limit margin is 0.0245 at `W2 = 0`), so the family reads bias
  only; the cross-fitted target follows each fold's rule".

### 3. SHOULD-FIX, before the run: two text gaps about the `missing_quadratic` cell

**(a) The properties module still reads as a conservativeness claim.** `learned_rule_arms.py`'s
docstring, `CONFIGURATION` and the README carry the 1.0004 sentence ("measures coverage under a
misspecified outcome model, not conservativeness"). `learned_rule_arms_properties.py` does not.
Its docstring says only "(Corollary 3's route)". The `coverage_verdicts` docstring, copied from
G, says "because the claim admits a conservative interval". Fix: add to the module docstring's
`conservative_coverage` entry: "On this law the omitted projection term predicts an SE ratio of
1.0004, so the cells measure coverage when the outcome model is misspecified, not
conservativeness". The family name stays, as in G.

**(b) The misspecification is confined to arm 2.** The terms interact fully with the arm, so the
population score equations decouple by arm. Arms 0 and 1 are correctly specified submodels, and
their limits are exact. The pinned coefficients show this: intercept 0.2, `W1` 0.5, `W2` -0.3,
`A1` -1, `A1W1` 6, `A1W2` 0. Only `Qbar(2, ·)` is wrong. The 7.05% disagreement is where the
wrong arm-2 curve moves the argmax. This was the design intent (impl review answer 6) and it is
fine. But "a misspecified outcome model" overstates the reach, the way G's finding 2(b) found
for `known_0`. Fix: say in the record and the registration limits that the outcome model is
misspecified in one arm's regression (arm 2's quadratic), with the other two arms exact at the
limit.

Trivia: the record says share 0.246 and the docstring 0.245 for the same 0.2455, and the
docstring says 7.0% for 0.0705. Both are fine; one form would read better.

### 4. NOTE: rulings on the deviations

- **`C=np.inf` instead of `penalty=None`: legitimate, and it is the unpenalized MLE.** In
  scikit-learn 1.9.1 (local) the default is `penalty="deprecated"` with `l1_ratio=0.0`. `fit`
  maps `C == np.inf` to `penalty = None`, the same internal value `penalty=None` gives, and
  passes it to `_check_solver` and lbfgs. The explicit `penalty=None` raises the 1.8 deprecation
  `FutureWarning`. A `-W error` fit with `C=np.inf` on three classes raised nothing. The
  condition is that the library maps both spellings to one solver path. L7 pins 1.9.0, which is
  a later release than the 1.8 deprecation. I could not read 1.9.0's source here, so I have not
  confirmed it. The L7 smoke (finding 7) is the check. Optional: a one-line test that the
  `C=np.inf` coefficients equal `penalty=None`'s, with the warning suppressed, pins the condition
  across upgrades.
- **Per-arm sizing rule for calibration: legitimate.** `replicates_from_pilot` returns `R=None`
  for fewer than two arms (`kept.size < 2`). `per_arm_replicates` on one cell is the single-cell
  predictive rule, and F2 used it the same way. The condition is one positive with its own pilot.
- **Family name `rule_margin_diagnostic`: legitimate.** It is a diagnostic with no verdict.
  Its columns differ from E2's `weak_margin_diagnostic` (limit disagreement, near-tie share, min
  share, lost-arm share), so a distinct name avoids a collision in `descriptions.py` and the
  renderer. Registration must add it to the no-verdict family list in
  `tests/unit/test_method_evidence.py` (beside `weak_margin_diagnostic`, about line 1784). It
  must also add a `descriptions.py` entry and a `document.py` rendering of its four summary
  columns.
- **Seed changes:** hygiene, before any draw (above).
- **Pilot-driven choices:** only the counts and the pinned `PILOT_*` readings. Each count's
  reason is the declared rule, which is a condition. No law, learner, threshold or factor came
  from a pilot. The law search's 0.12 share condition is stricter than the gate's 0.10, which is
  harmless.
- **Pilot label 20268801:** confirmed equal to `canonical-stratified-incremental-msm`'s record
  seed. The pilot derives `SeedSequence([label, cell, i])`, not a record stream, and its rows are
  throwaway, so no declared sample is affected. Future pilots should check labels against the
  registry first, as this probe did.

### 5. NOTE: the smoke's divide-by-zero warnings are benign

The smoke prints `performance.py:157: RuntimeWarning: divide by zero` and then numpy's `invalid
value encountered in subtract`. They come from the primary SE-ratio bootstrap at R = 4. A
resample that draws one row four times (probability 4/256 per bootstrap draw) has SD 0. Its
ratio is then `inf`, and the percentile interval subtracts `inf`. At R = 1,200 that resample has
probability of about 1200^-1199, so the declared run cannot meet it. The smoke otherwise passed:
rule agreement 1 on every fitted row of all nine cells, 0 solver warnings, 27 rows in 1.4 s.

### 6. NOTE: registration chores, and nothing is needed before the run

- `TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module` fails until
  `learned_rule_arms_properties` is registered (open question 2), as for G. The declared run
  does not read the registry.
- Register `STUDY` and add it to `property_differential`'s parametrization.
- Add `clause-bindings.csv` rows for `COVERAGE_RULE`'s three clauses, the calibration clauses and
  the necessity clauses.
- Add `descriptions.py` entries for `rule_margin_diagnostic` and the cells (finding 4).
  `conservative_coverage` is G's family name. Coordinate with G's registration so that the two
  copies of `coverage_verdicts` and `COVERAGE_RULE` stay identical, or move them into
  `tests/studies/evidence/` in a later result-neutral change.
- Add the P11 row with `treatment=["arms3"]`, the method-evidence page at
  `learned-treatment-rules-over-three-arms`, and quote the realized solver-warning count (0 in
  both pilots).
- H sits on G's declaration 3d5edfa, not on G's fix commit c67bb0b. Merging G later touches
  only G's files and the shared seed-union tests. Re-run the X11 seed tests after that merge.

### 7. NOTE: runtime and the runner command

The probe measured 0.303 s (`declared`) and 0.267 s (`missing_quadratic`) per fit, truth
included. The record's pilot measured `drop_w1` at 0.224 s. 6,800 fits come to about 1,900
core-seconds, roughly 8 to 9 minutes of fitting on 4 cores. Add the calibration and primary
bootstraps and allow 30 minutes. The record's figure stands.

The declared run refuses unless the tree is clean, `HEAD` equals its upstream (push the fixes
first), `cleverly` imports from the tree's `src`, every thread variable is 1, and the runtime is
rule L7. The local venv is not L7 (Python 3.13.17, numpy 2.5.4, scikit-learn 1.9.1), so build
one:

```bash
git clone --branch x11-pr-h <remote> h && cd h   # at the pushed commit with the fixes
uv venv --python 3.13.7 /opt/l7
uv pip install --python /opt/l7/bin/python numpy==2.4.6 scipy==1.18.0 pandas==3.0.5 \
    scikit-learn==1.9.0 joblib==1.5.3   # plus the rest of uv.lock's runtime set
export PYTHONPATH=$PWD/src:$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
# L7 smoke first; confirm no FutureWarning from LogisticRegression (finding 4)
/opt/l7/bin/python -W error::FutureWarning -u -m tests.canonical.learned_rule_arms.regenerate \
    --replicates 4 --jobs 2 --allow-failures --output /tmp/h-smoke --property-harness-check 3
mkdir /tmp/h-out   # empty, outside the repository
/opt/l7/bin/python -u -m tests.canonical.learned_rule_arms.regenerate --jobs 4 --output /tmp/h-out
```

Run nothing else on the machine. Resume a stopped run with the same command, or with `--fresh`
to discard the cache.

### 8. NOTE: the margin diagnostic could show that the cell is not a copy

The diagnostic reports disagreement with each cell's own limit rule (0.038 for
`missing_quadratic`). That is comparable to `declared`'s 0.037 against its limit, which shows the
fitted rules concentrate on the learner's limit. A fifth column, disagreement with the optimal
rule, would show the 7% separation from the correct cell directly. It is optional and can be
added before the run only. It is not needed, because the quadrature already pins the 0.0705.

## Limits text registration must carry

1. The fold-evaluated learned rule over three arms, measured at n = 2,000 on one law with ten
   equal folds, pooled targeting, an arm-interacted logistic outcome model, and a correct
   multinomial treatment model fitted by maximum likelihood. No weights, clusters, strata, fold
   targeting, repeats, stacked report or contrasts. Four or more arms are another key and are
   not measured. Known `g` and a super-learner `g` are not measured.
2. The margin condition holds at both learners' limits (shares at least 0.175 and 0.2455, P(gap
   < 0.01) of 0.016 and 0.018). Quote the `rule_margin_diagnostic` readings.
3. `missing_quadratic`: coverage at or above 0.92 when arm 2's outcome regression omits its
   quadratic term. Arms 0 and 1 are exact at the limit. The predicted SE ratio is 1.0004, so
   this is not a test of conservativeness. Quote the realized SE ratio.
4. `drop_w1`: the targeting-necessity pair, bias only. Its fold rules have not settled at
   n = 2,000. Quote the targeted arm's SE ratio and coverage as a weak-margin reading.
5. No comparator exists.

## Plan items

- Before the run: findings 1 to 3. They change the record, README, docstrings and comments. No
  count, threshold, cell or seed changes.
- At registration: findings 4 (family list), 6 and the limits text.
- Run: finding 7, with the L7 smoke first.
