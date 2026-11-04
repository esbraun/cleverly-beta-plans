# X11 PR G study design review: `learned-rule-contrast`

Reviewed: `X11-G-study-design.md` (D1 to D8, open questions 1 to 5) against `X11-wave2-plan.md`
rev 2.1 section 4, the wave-2 plan review, `X11-G-impl-notes.md`, `X11-G-impl-review.md`,
`X11-G-corollary3-reading.md`, the pilot script `scripts/X11-G-calibration-pilot.py`, and the F2
study design review as precedent. Code: worktree `/home/user/x11-pr-g`, branch `x11-pr-g` at
854dac1 (main merged after the declaration commit 3d5edfa):
- `tests/studies/learned_rule_contrast.py`, `learned_rule_contrast_properties.py` and
  `_learned_rule_contrast_law.py`;
- `tests/canonical/learned_rule_contrast/`, the run-form edit in `tests/canonical/learned_rule_run.py`
  and its ledger row;
- the design, harness and cross-study seed tests.

RM30's `_learned_rule_law.py` is read and not edited. Rules: `CLAUDE.md`,
`method-benchmarking.md`, `testing-strategy.md`, `src/cleverly/_support.py` (`point_key`).
Reviewer: Opus, 2026-11-01.

No study was run. I ran these:
- `test_learned_rule_contrast_design.py`, `test_learned_rule_contrast_harness.py`,
  `test_learned_rule_contrast_truth.py`, the E1/E2/F1/F2 design tests,
  `test_learned_rule_study_harness.py` and `test_study_provenance.py`: 317 passed (`-n 4`).
- `test_method_evidence.py -k every_verdict_writer`: fails as expected (finding 9).
- A re-read of the declarer's pilot rows (`scratchpad/g/pilot/*.parquet`, label 20267701).
  Every number in the record's pilot table reproduces to the printed digits.
- **A second pilot.** The declarer's pilot script was run unchanged except for the label,
  99127741, which no declared stream reads (draws come from `SeedSequence([label, cell, i])`).
  It drew 4,000 draws each of `non_exceptional` and `misspecified_limit` at n = 2,000, on 4 jobs.
  Script, rows and readers: `scratchpad/greview/probe.py`, `out/*.parquet`, `read.py` and
  `pooled.py`. It had no fit errors, rule L4 held on every row, and 0.40 core-s per draw.
- The population limit of the declared outcome learner on both laws, and the Corollary 2
  projection of each parameter's curve onto the treatment model's tangent space (1M-draw fit,
  2M-draw evaluation, labels 99127742 to 99127744; `scratchpad/greview/limitq.py`, `proj.py`).

The worktree is unmodified (`git status` clean).

## Verdict: RUN AFTER FIXES

The design is sound. No count, threshold, law, learner or cell needs to change. The second
pilot reproduces the declared counts on its own (5,600 and 3,200). Pooled with the first, it
puts the declared counts' pass probabilities at 0.990 (calibration) and 0.995 (coverage). The
single-pilot worry of open question 1 is therefore settled in the safe direction (finding 1).

No finding blocks the run. Three should-fix findings touch the record and the module text the
manifest will hash, so they should land first:
- Finding 1: the robustness reading double-counts the pilot error.
- Finding 2: D8 attributes a tension to the analogy that is not there. On this law the treatment
  model's projection term is negligible, and `known_0`'s outcome arm is correctly specified.
- Finding 3: D6's stated reason does not name the condition that makes it safe.

Findings 4 to 11 are rulings, registration chores and run notes.

## What I checked and found correct

| item | judgment |
| --- | --- |
| subject and key | **Correct.** `TMLE(learned_rule=LearnedRule(), interventions=[Static(1), Static(0)], n_folds=10, targeting_scheme="pooled", g_bounds="auto")` with RM30's learners, both reports on one fold seed. `measured` refuses a pair whose folds or rules differ, and `check_known_columns` refuses other column order or names. `point_key` of the fit is `P11`, `fold_evaluated` or `stacked`, qualifier `known_regimes`, and all five estimate names fall under `P11`. So the two declared rows cover every estimate a contrast fit reports |
| truth and fold weights | **Correct.** One refit (`harness`) on the first report's fit, with rule L4 on all n rows. The value truth is `sum_v omega_v Psi_{d_v}`, with `omega` recomputed from the folds and checked against the record's `fold_weights` (1/V, or `n_v/n` stacked). Known truth is `E Qbar0(a, W)` by the same trapezoid rule, and a contrast's truth is the difference. `truth_varies_by_replicate=True`. The oracle SE is descriptive |
| untargeted arm | **Correct.** Out-of-fold initial plug-ins, fold-weighted, with the contrast as their difference. The necessity control reads it at the targeted SE |
| controls | **Correct and pilot-checked twice.** Shrunken x0.80: ratio 0.80 and coverage 0.88, below the band in both pilots. Noise: ratio 0.71. Coverage control x0.60: 0.745 to 0.767 (pilot) and 0.756 to 0.765 (probe), at least 0.15 below the floor. Correlation-one: 0.052 to 0.086 (pilot) and 0.052 to 0.093 (probe). Independent SE: ratios 1.34 to 1.50 and coverage at or above 0.990 in both |
| D1 primary law | **Legitimate.** Decided from the reading before the pilot. The primary gate's SE sanity band is an SE gate, so `misspecified_limit` stays in the property phase |
| D2 floor 0.92 | **Legitimate** (ruling below) |
| D3 necessity on `contrast_0` | **Legitimate** (ruling below) |
| D4 stacked arms not counted | **Legitimate.** The probe confirms it: the stacked SE ratios differ from the fold-evaluated ones by at most 3e-4, and the coverage by at most 3e-4, with the same point. The ten arms are five arms read twice, so pooling them would halve the pilot error. Every stacked cell still carries a verdict and gates the stacked row |
| D5 coverage shrink 0.60 | **Legitimate.** Declared before the pilot, with the condition pinned (`test_the_coverage_control_fails_at_every_ratio_the_claim_admits`). The control stops failing only above a true ratio of about 1.45. Finding 2 shows the ratio predicted on this law is 1.0005 at most |
| D7 floor | **Correct.** Primary and necessity are floor-bound (800 and 400 without it) |
| `PROPERTY_RULES` | **Complete.** It holds `calibration_rule(None)`, `COVERAGE_RULE` (bias, floor and below-floor clauses, reading `margins.calibration_coverage[0]`), `COVARIANCE_RULE` (reading `CORRELATION_ONE_CEILING`) and the necessity rules from the one `TARGETING_NECESSITY` object. `coverage_verdicts` and `covariance_verdicts` read the same thresholds. The diagnostic needs no rule. The smoke harness check agreed on all 204 rows |
| seeds | **Correct.** The record seeds are unused, and the named streams are distinct. The 11,200 own sample seeds are distinct, every rule-L3 suffix is `()`, and there is one cross-study coincidence (E1 `interval_calibration/weighted` 6,514). It is pinned in both directions, with its shared-`W1`-prefix check. The smoke record is clear |
| edits outside the study | **Result-neutral and declared.** `learned_rule_run.py` changes only `declared_sample_seeds()` and its docstring, which only a smoke run calls. The ledger's `current` hash `f7638192…` equals `sha256sum` at HEAD, and no manifest hash moved. E1's `SHARED_SEEDS` gains the one pair. F1, F2 and E2 add G to their unions. `TestTheSeedRules` adds 11,199 (11,200 less the shared one) |
| support rows | **Declared once and consistent** across the record, the `SUPPORT_ROWS` comment and the README. The condition lists every verdict a row reads, and the red route is declared (F2's finding 2 has been applied) |

## Findings

### 1. SHOULD-FIX, before the run: replace the robustness reading with the second pilot. The counts stand (open question 1)

The record's robustness sentence says calibration passes with about 0.74 and coverage with
about 0.84 when every arm moves one pilot SE adverse. That reading counts the pilot error twice.
It moves each arm by one pilot SE and then averages the predictive pass probability over the
pilot error again. Each count's pass probability, conditional on true values one pilot SE
adverse at every arm at once, is shown below (`scratchpad/greview/sizing.py`):

| family, count | at the pilot | all arms one pilot SE adverse (conditional) | the record's reading |
| --- | --- | --- | --- |
| calibration, 5,600 | 0.999 | 0.967 | 0.74 to 0.77 |
| coverage, 3,200 | 0.991 | 0.926 | about 0.84 |

The two pilots read the same five estimators on the same draws, so their errors are strongly
correlated. A simultaneous one-SE adverse shift is a stress test, not a probability.

**The second pilot (label 99127741, 4,000 draws per law)**, fold-evaluated report, `law.TAGS`
order (value, known_1, known_0, contrast_1, contrast_0):

| reading | pilot | probe | pooled 8,000 |
| --- | --- | --- | --- |
| `non_exceptional` SE ratio | 0.9942, 1.0052, 1.0101, 1.0014, 1.0078 | 0.9980, 1.0101, 1.0050, 1.0082, 0.9951 | 0.9961, 1.0077, 1.0072, 1.0049, 1.0013 |
| `misspecified_limit` coverage | 0.9495, 0.9547, 0.9423, 0.9477, 0.9533 | 0.9490, 0.9500, 0.9475, 0.9475, 0.9427 | 0.9492, 0.9524, 0.9449, 0.9476, 0.9480 |
| `misspecified_limit` std. bias | +0.026, +0.026, +0.001, -0.001, +0.025 | +0.008, +0.003, -0.019, +0.005, +0.027 | +0.017, +0.014, -0.009, +0.002, +0.026 |
| `misspecified_limit` SE ratio | 0.9947, 1.0115, 0.9773, 0.9770, 1.0106 | 0.9991, 1.0030, 0.9987, 0.9995, 0.9844 | |

The declared rules, unchanged, give these counts:

| input | primary at 1,200 | calibration rule (R, family-wise) | P(calibration) at 5,600 | coverage rule R | P(coverage) at 3,200 |
| --- | --- | --- | --- | --- | --- |
| pilot alone | 0.99999 | 5,600, 0.951 | 0.951 | 3,200 | 0.960 (pinned 0.964; mine uses unrounded readings) |
| probe alone | 0.99999 | 5,600, 0.953 | 0.953 | 3,200 | 0.965 |
| pooled 8,000 | 1.00000 | 4,400, 0.964 | 0.990 | 2,400 | 0.995 |

The probe reproduces both counts on its own. The binding coverage cell moved from `known_0`
(0.942) to `contrast_0` (0.943), and `known_0` itself read 0.9475. The low cell is Monte Carlo
noise, not a property of one parameter.

**Ruling on open question 1:** no further pilot and no resize. The declared counts err toward
more draws, and lowering them now would gain nothing. Unlike F2's finding 1, nothing here sits
near a margin.

Fix:
- Replace the robustness paragraph in the record with the two tables above, and say that the
  reviewer's probe prompted the change.
- Optionally pin the probe readings in `test_learned_rule_contrast_design.py` as
  `REVIEW_PROBE`, with a test that the declared rules on the pooled readings give at most the
  declared counts.

### 2. SHOULD-FIX, before the run: D8 is not a tension with the analogy. On this law the omitted term is negligible, and `known_0`'s outcome arm is correctly specified

Two facts, both computable before any draw, change how D8 and the limits text must read.

**(a) Corollary 2's projection is negligible here.** I fitted the declared outcome learner on
1M draws of `misspecified_limit`. I then took each parameter's curve `D_j(Q_lim, g0)` at the
learner's limit rule (which treats 50.1% of rows) on 2M fresh draws, and projected it onto
`T_g = span{(A - g0)(1, W1, W2)}`. The asymptotic SE ratio Corollary 2 predicts,
`sqrt(Var D / Var(D - Pi(D | T_g)))`, is:

| value | known_1 | known_0 | contrast_1 | contrast_0 |
| --- | --- | --- | --- | --- |
| 1.0001 | 1.0001 | 1.0000 | 1.0005 | 1.0001 |

So the analogy predicts essentially no over-coverage on this law. The record's phrase "The
analogy predicts over-coverage, but the pilot reads ratios of 0.977" sets up a contradiction
that does not exist. The 0.977 readings were noise. The probe reads 0.9987 (`known_0`) and
0.9995 (`contrast_1`), and its low cell is now `contrast_0` at 0.9844, about 1.4 pilot SEs
below 1.

**(b) `known_0` reads a correctly specified arm.** RM30's two laws share `Qbar0(0, W)`. The
blip enters only at `A = 1`, so the `A = 0` rows have the same law in both. The interaction
logistic model represents `Qbar0(0, ·)` exactly except through the shared `W1 W2` coefficient.
That coefficient's limit is 0.021 on `misspecified_limit` (-0.003 on `non_exceptional`).
The arm-0 limit is off by a mean of 0.0016 in probability, against 0.0012 on the correctly
specified law. So the `misspecified_limit_*_known_0` cells are in effect both-consistent cells,
not misspecified-Q evidence.

**Ruling on D8: gating coverage there is sound.** The gate is an empirical claim, "the exact
99% lower bound of coverage is at or above 0.92 at n = 2,000", and it does not depend on the
interval being conservative. Its expected coverage at the pooled ratios is 0.945 to 0.952. What
is not sound is any text that calls these intervals "conservative" or says the study tests the
analogy. On this law the study cannot tell the analogy's route from exact calibration.

Fix:
- Rewrite D8 as a finding of the law: the predicted ratios above, the probe's ratios, and the
  shared arm-0 law. Drop "against the analogy's predicted over-coverage".
- Add a design test that pins (a) by quadrature. Reuse `split_mean_law.population_rule`'s
  population fit of the learner. Integrate `Var D_j` and the projection on `T_g` over the RM30
  grid, and assert each predicted ratio is in `[1, 1.001]`. Pin (b) too: the arm-0 population
  regression is within 0.005 of `Qbar0(0, ·)` everywhere on the grid. Put a deliberate-mutation
  control beside it, showing that arm 1's limit is not within 0.005.
- `learned_rule_contrast.py`'s module docstring (hashed) says Corollary 2 "makes the variance
  from the curve conservative". Keep that, and add: "on this law the omitted projection term is
  negligible (predicted SE ratio at most 1.0005), so the cells measure coverage when the outcome
  model's treated arm is misspecified, not conservativeness". Make the same addition to the
  `misspecified_limit` line in `CONFIGURATION` and in the README.
- Limits text: see item 2 at the end.

### 3. SHOULD-FIX, before the run: state D6's condition, which is that the ceiling is stricter than the pre-pilot choice

**Ruling on D6: legitimate.** The plan requires the threshold to be "recorded from the pilot"
(impl review open question 4). A must-fail control passes when its coverage interval lies below
the ceiling, so a lower ceiling is harder to pass. The natural pre-pilot ceiling is the claim's
own floor, 0.92, which is the rule the coverage family's control already uses. 0.80 is stricter
than that, so choosing it after the pilot cannot have made a verdict easier. The framework uses
0.80 as a must-fail ceiling elsewhere (`FEW_CLUSTER_IID_CONTROL_CEILING` and
`CLUSTER_ROBUST_CONTROL_SE_CEILING`, both SE-ratio ceilings). At the pilot readings (at most
0.093) both choices fail the control with certainty.

The record and the constant's comment do not say this. The comment on
`CORRELATION_ONE_CEILING` (hashed) gives the reason as "declared after the pilot … well above
every pilot reading". That reads as though the value were placed against the data.

Fix: in D6 and the comment, give the condition. The ceiling lies below the positive's floor
0.92, so it demands more than the pre-pilot rule would, and its value comes from the framework's
must-fail convention. Then state the pilot range as the check that the control has power.

### 4. NOTE: rulings on D2, D3, D4 and D5

- **D2 (floor 0.92, not 0.95): legitimate.** The calibration positive's coverage rule is
  `coverage.within(*margins.calibration_coverage)`, which is the exact 99% interval inside
  `[0.92, 0.98]` (`property_verdicts.calibration_verdicts`). So `conservative_coverage` is that
  rule's lower half, which is how the framework reads "at nominal". It was decided before the
  pilot and disclosed. A lower bound required at or above 0.95 would fail a correctly calibrated
  interval almost surely.
- **D3 (necessity on `contrast_0` only): legitimate.** It follows from the exact law. The
  `drop_w1` limit rule is `Static(1)`, with limit blips 0.0371 and 0.0485 pinned. So
  `contrast_1`'s target and curve vanish on every settled fold; the pilot found 62% exact zeros.
  The untargeted `contrast_0`'s 0.0234 (1.6 SE) bias is the pinned nonzero witness. This is the
  cross-fitted design, so the in-sample flipping that F2's finding 3 found does not bias the
  fold target. The pilot's targeted bias was +0.011 SD.
- **D4 and D5:** see the table above.

### 5. NOTE: open questions 2 and 3 (known `g`, super-learner `g`) need no cells

- **Known `g`.** A fit with `treatment_probabilities=` keys the qualifier `known_mechanism`
  (`point_key`). Neither declared row lists it, so the rows never cover such a fit, and it stays
  experimental. On this law a known-`g` cell would also measure almost the same thing, because
  the projection that known `g` removes is negligible (finding 2). No cell is needed, and the
  limits name the route as unmeasured.
- **Super-learner `g`.** A cross-fitted key holds no learner family, so the rows will cover
  fits with any treatment learner. That is the posture of `T24` and every other cross-fitted P11
  row. Under C4's first branch (both nuisances consistent) the variance claim does not need a
  parametric `g`. Under a misspecified `Q`, a flexible `g` has no result (reading item 3), and
  no key can detect a misspecified `Q`. A super-learner cell could only report, so it would add
  no verdict. No cell is needed. The limits must say that the misspecified-outcome coverage was
  measured with a correct parametric `g` fitted by maximum likelihood only.

### 6. NOTE: open question 4 (the stacked row's scope) needs no cell, and the limits must name what the key leaves open

The stacked row's key excludes weights (`weighting`), clusters (`dependence`), strata
(`strata`) and supplied plans (`splitting`). Without those, the folds come from
`StratifiedKFold`, whose sizes differ by a few rows at most. So `n_v/n` differs from `1/V` by
O(1/n), and the stacked point at unequal folds differs from the measured one by a negligible
weighting of the fold values. The truth harness already applies `n_v/n`
(`test_learned_rule_contrast_harness` has a fold-weight mutation). No further cell is needed.

The key also covers several compositions the study never measured:
- fold counts other than 10;
- `reference=` naming the learned rule (sign-flipped contrasts, unit witness only);
- known dynamic `Rule` regimes, and more than two known regimes.

A known stochastic regime keys P6, so it is not covered. Fix at registration: name each of
these in both rows' limits as resting on the unit witnesses (W-c1, W-c2) and the linearity
argument, as `T38.split_mean` does for its repeat count.

### 7. NOTE: the record says the calibration verdict has a bias leg, and it does not

The record's family table gives `interval_calibration` the verdict "framework defaults: SE ratio
in [0.93, 1.07], coverage in [0.92, 0.98], bias leg". `calibration_verdicts` reads the SE-ratio
and coverage intervals only. The `non_exceptional` bias legs are the primary gate's (1,200
fold-evaluated draws), which the stacked row also reads. The two reports share the point. Fix:
drop "bias leg" from that row of the record, or say "bias: the primary gate".

### 8. NOTE: the independent-SE arm can stay a diagnostic

The calibration positive of each contrast is already the witness that the shipped variance
keeps the covariance. Dropping the covariance moves the SE ratio to 1.34 to 1.50, far outside
`[0.93, 1.07]`. The plan names the independent SE a diagnostic. If a must-fail mutation
in the realistic direction is wanted, it can be declared now, before any run, with no new draws:
an `inflated_se_control` kind on the `non_exceptional` contrasts (SE-ratio interval wholly
above 1.07). It is optional.

### 9. NOTE: the known failing test clears at registration, and nothing else is needed before the run

`TestDeclaredRules::test_every_verdict_writer_is_read_by_a_property_module` fails with exactly
one extra writer, `tests.studies.learned_rule_contrast_properties`. With that module added to
the registered property modules, the test's set difference is empty. I checked this with
`verdict_writers` over `registered()` plus the module. The declared run does not read the
registry (`learned_rule_run.run`, `declared_run.run`), and the smoke ran. So nothing is needed
before the run.

Registration must do the following (open question 5):
- add `STUDY` to `registered()`;
- add the study to `property_differential`'s parametrization;
- add `clause-bindings.csv` rows for the `COVERAGE_RULE` and `COVARIANCE_RULE` clauses (bias,
  floor, below-floor, correlation-one ceiling), the calibration clauses and the three necessity
  clauses;
- add `descriptions.py` entries for the families `conservative_coverage`,
  `contrast_covariance` and `independent_se_diagnostic`, and for their cells;
- add the two `point_row`s with `qualifiers=["known_regimes"]`, and update the
  `_support_rows.py` comment that says no P11 row declares `known_regimes`.

### 10. NOTE: solver warnings

The record says the law cells raised no solver warnings. The probe's `non_exceptional` cell
raised 3 in 4,000 draws (0 on `misspecified_limit`). They are counted in `solver_warnings`, and
no rule reads them. Quote the realized count at registration, not "none".

### 11. NOTE: runtime and the runner command

The probe ran at 0.40 core-s per law draw, as the record has it. The record's 4,000 core-s
stands: about 18 minutes of fits on 4 cores, plus the bootstraps of 30 calibration cells, so
allow an hour.

The declared run refuses unless:
- the tree is clean and `HEAD` equals its upstream (the branch has none yet, so push first);
- `cleverly` is imported from the tree's `src`;
- every thread variable is 1;
- the runtime is rule L7.

The local venv is not L7 (Python 3.13.17, numpy 2.5.4), so the runner needs its own:

```bash
git clone --branch x11-pr-g <remote> g && cd g   # at the pushed commit with the fixes
uv venv --python 3.13.7 /opt/l7
uv pip install --python /opt/l7/bin/python numpy==2.4.6 scipy==1.18.0 pandas==3.0.5 \
    scikit-learn==1.9.0 joblib==1.5.3   # plus the rest of uv.lock's runtime set
export PYTHONPATH=$PWD/src:$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir /tmp/g-out   # empty, outside the repository
/opt/l7/bin/python -u -m tests.canonical.learned_rule_contrast.regenerate --jobs 4 --output /tmp/g-out
```

Run nothing else on the machine, and resume a stopped run with a new empty `--output` (or
`--fresh`).

## Limits text registration must carry

1. The contrast fit is measured at n = 2,000 on two RM30 laws, with ten equal folds, pooled
   targeting, the interaction logistic outcome model, and a correct logistic treatment model
   fitted by maximum likelihood. It covers `Static(1)` and `Static(0)` beside the plug-in rule,
   with binary outcome and treatment, iid rows and no weights. The following are not measured:
   other fold counts, `reference=` set to the rule, dynamic or more than two known regimes,
   strata, weights, clusters, rule learners, known `g`, and other n or learners.
2. `misspecified_limit` (`conservative_coverage`): coverage of each parameter at or above 0.92
   when the outcome model cannot represent the treated arm. Quote each positive's realized SE
   ratio and coverage. The curve omits the treatment model's projection term. Corollary 2
   (eq. 11) makes the variance conservative for an MLE `g` in a correct model, and the paper
   extends this to CV-TMLE "by analogy". The contrasts' version is the research session's own
   derivation. On this law the omitted term is negligible (predicted SE ratio at most 1.0005),
   so the study does not test conservativeness. The `known_0` cells read an outcome arm the
   model represents correctly, so they are not misspecified-outcome evidence.
3. The stacked report: its point equals the fold-evaluated point at equal folds without weights.
   For any covered fit the fold sizes differ by a few rows, and only the variance rule differs.
4. The necessity pair reads the contrast against `Static(0)`. Against `Static(1)`, the
   `drop_w1` learner's limit rule is `Static(1)`, so the contrast is degenerate (quote the
   share of exact zeros).
5. Pointwise intervals. The simultaneous band of a contrast fit refuses. No comparator exists:
   no maintained package fits a CV-TMLE of a learned rule beside known regimes.

## Plan items

- Before the run: findings 1 to 3. They are record, docstring, comment and design-test changes.
  No count, threshold, cell or seed changes.
- At registration: findings 5 to 7, 9 and 10, and the limits text above.
- Run: finding 11.
