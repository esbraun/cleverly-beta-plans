# X11 PR F2 study design review: `learned-rule-in-sample`

Reviewed: `X11-F2-study-design.md` against `X11-wave2-plan.md` rev 2.1 section 3, the wave-2
plan review (finding 4, Q4, R1, R2), `X11-F2-impl-notes.md`, `X11-F2-impl-review.md` (open
questions 1 to 3, notes 3 and 7), and the F1 study design review as precedent. Code: worktree
`/home/user/x11-pr-f2`, branch `x11-pr-f2` at d5a84e5 (declaration) on d07a392:
`tests/studies/_learned_rule_in_sample_law.py`, `learned_rule_in_sample.py`,
`learned_rule_in_sample_properties.py`, `tests/canonical/learned_rule_in_sample/`, the run-form
edit in `tests/canonical/learned_rule_run.py`, the `SE_CONTROL_SIDES` edit, the provenance
ledger row, and the design, harness and cross-study seed tests. RM30's `_learned_rule_law.py`
is read, not edited. Rules: `CLAUDE.md`, `method-benchmarking.md` (independent evidence, red
cells, property failures), `testing-strategy.md`, `src/cleverly/_support.py` (`point_key`,
`in_sample_learned_rule_learners`). Reviewer: Opus, 2026-11-01.

No study was run. I ran:
- `test_learned_rule_in_sample_design.py`, `test_learned_rule_in_sample_harness.py`,
  `test_learned_rule_strata_design.py`, `test_learned_rule_stacked_design.py`,
  `test_fold_evaluated_strata_design.py`, `test_evidence_framework.py` and
  `test_learned_rule_study_harness.py::TestTheSeedRules`: 219 passed (`-n 2`).
- My own re-read of the pilot rows (`scratchpad/f2study/pilot/*.parquet`, label 20267601). Every
  number in the record's pilot table reproduces to the printed digits.
- A throwaway probe of the declared `misspecified_limit` fit with its fold-average target:
  4,000 draws at n = 2,000 from `SeedSequence([label, i])` with labels 99117731 (800 draws) and
  99117732 (3,200 draws), which no declared stream reads. Script and rows:
  `scratchpad/f2review/gap_ml.py`, `gap_ml*.parquet`.
- The exact-law flip probability of the `drop_w1` rule by quadrature (finding 3).

The worktree is unmodified (`git status` clean).

## Verdict: RUN AFTER FIXES

The design is sound, and the D2 to D5 deviations are legitimate. The target, the truth harness,
the stored-variance and oracle centring, the controls, the necessity rule, the seeds, the
calibration sizing and `PROPERTY_RULES` are right, and code reads each of them. The edits
outside the study are result-neutral and declared correctly. One finding blocks the run. The
primary count rests on a single pilot reading of the `misspecified_limit` bias. A second
4,000-draw probe moves the pooled bias from +0.190 to +0.205 error SDs, and the declared rule's
pass probability at 8,400 falls from 0.953 to 0.857 (finding 1). The count, or a pre-declared
red route, has to be settled before the run, because after a verdict neither can change.
Findings 2 to 5 should land before the run, because they touch pre-declared rules or bytes the
manifest will hash. Findings 6 to 10 are rulings, registration chores and run notes.

## What I checked and found correct

| item | judgment |
| --- | --- |
| subject and key | **Correct.** `TMLE(learned_rule=LearnedRule(), cross_fit=False, cv_evaluation=False, g_bounds="auto")` with `InteractionLogistic` (marked parametric) and RM30's logistic treatment learner. `check_key` stops the run unless every fit keys `("in_sample",)`, the declared families, one pseudo-fold with weight 1. The tree reads `adaptive` and raises `InSampleLearnerWarning` on every fit (pilot 4,000 of 4,000), nothing else does |
| target and truth | **Correct.** `harness` takes the `is_single` branch, refits on `np.arange(n)` with the fit's weights through `fit_on_rows`, checks rule L4 on all n rows (`rule_rows_checked = 2,000` on every pilot draw), and integrates `Psi_{d_n}(P0)` on the 4,001-point grid. `truth_varies_by_replicate=True`, so every statistic reads the error |
| stored variance and oracle centring | **Correct and consistent.** The stored variance is the centred `{n(n-1)}^-1 sum (phi - phibar)^2` (`TestTheFits::test_the_stored_variance_is_the_centred_rule`). The oracle `rule_value` variance is `E[Q(1-Q)/g] + E[Q^2] - Psi^2`, also centred. Pilot oracle SE over error SD: 1.010 and 1.020, the mild conservatism Cor 2 predicts for an MLE `g` whose score the curve omits |
| interpolating control | **Fails robustly, as declared.** Pilot SE ratio 0.387, coverage 0.000, standardized bias +7.85, 0 errors. At 7,200 draws its SE-ratio interval cannot reach 0.93. The `below` side matches the plan ("its curve understates the variance"). Its truth is its own rule's value, refit exactly (`random_state=0`) |
| derived controls | **Correct.** Shrunken 0.8075 and 0.8165, noise 0.714 and 0.714. Each is at least 0.11 below the floor, about four 99% half-widths at 7,200 draws. Without an efficiency band the noise arm reads the SE-ratio-below rule, as `calibration_verdicts` states |
| necessity rule | **Correct.** `Necessity(threshold=0.5, truth_varies=True)` is read by both `necessity_verdicts` and `necessity_rules`. The positive arm needs `bias_equivalent`, the control `bias_discriminated`, the pair a displacement of at least 0.5. Pilot: targeted +0.1185, untargeted +2.40 own SDs, displacement 1.88 |
| calibration sizing | **Correct, and robust to my probe.** `per_arm_replicates((1.0093, 1.0206), 4000)` = 7,200, family-wise 0.956, and 6,800 misses. My 4,000 probe draws read the `misspecified_limit` SE ratio at 1.0155 and coverage at 0.951, so the count errs toward more draws |
| necessity sizing | **Correct.** `bias_pass(0.1185, 1200)` = 0.959. The control's bias and the displacement sit more than 20 combined SEs past their thresholds |
| `PROPERTY_RULES` | **Complete.** `calibration_rule(efficiency_band=None)` covers the interpolating control through `SE_CONTROL_SIDES`, and the clause it generates is `interpolating se ratio below band`. The necessity rule covers its family. The diagnostic families need none, because `property_failures` and the red-cell ledger skip the `diagnostic` role. `test_the_shared_rules_reproduce_the_studys_verdicts` passes |
| seeds | **Correct.** The record seeds are unused. There are 33,600 distinct own seeds. Two cross-study coincidences against an expected 2.43, both pinned with their variable-sharing checks, the second in both directions (E2's `SHARED_SEEDS`). `declared_sample_seeds()` equals own plus others, and the smoke record is clear |
| `SE_CONTROL_SIDES` edit | **Result-neutral.** No committed `properties.csv` has a cell with the suffix `interpolating_control` (grep over `tests/canonical/`), so no committed verdict can move. The framework test (`test_evidence_framework.py:192`) and the published-verdict test (`test_method_evidence.py:1189`) gain the entry. Shared code under `tests/studies/evidence/` needs no ledger row |
| run-form edit and ledger | **Result-neutral and declared.** Only a smoke run calls `declared_sample_seeds()`. The ledger row's `current` hash, `87bc459a…`, equals `sha256sum tests/canonical/learned_rule_run.py` at d5a84e5. No manifest hash was touched |
| cross-study seed unions | **Correct.** E1, E2 and F1 add the F2 modules to their unions. E2's `SHARED_SEEDS` gains the one F2 coincidence. The declared-seed count rises by 33,598 (33,600 less the two shared seeds) |
| D4 `target_distinction` | **Legitimate.** It is a diagnostic that adds information and can turn nothing green. Pilot: gap mean 1.5e-4, SD 0.007 error SDs, disagreement 0.019 |
| D5 two derived controls | **Legitimate and stricter.** The plan's "SE x 0.8 (`noise_control`)" names two framework controls in one phrase. Declaring both adds a second arm that must fail and relaxes nothing |
| D3 primary sized for the bias leg | **Legitimate in principle.** It was decided before any declared draw, no margin moved, and the rule was declared and disclosed. `method-benchmarking.md` requires sizing "against the binding confidence bound", and `Margins` is built so that more Monte Carlo makes an equivalence verdict easier. The input to the rule is the problem (finding 1) |

## Findings

### 1. BLOCKING: the primary count rests on one pilot reading of the `misspecified_limit` bias, and a second reading puts the pass probability at 0.86

The `misspecified_limit` bias leg is the binding gate of the study: the bias sits at about 80%
of the 0.25 margin. D3 sizes it from the one 4,000-draw pilot at +0.1898. My probe of the same
fit, law and n on 4,000 fresh throwaway draws reads +0.2206 (MC SE 0.016). Labels 99117731 and
99117732 gave +0.264 on 800 draws and +0.210 on 3,200. The two readings agree within 1.4 combined
SEs, so neither is an outlier. The pooled reading over 8,000 draws is +0.2052.

`bias_pass` from `test_learned_rule_in_sample_design.py`, unchanged, at the pooled pilot (8,000
draws):

| R per law | P(`misspecified_limit` bias leg) | product with `non_exceptional` |
| --- | --- | --- |
| 8,400 (declared) | 0.857 | 0.857 |
| 12,400 | 0.935 | 0.935 |
| 14,000 | 0.950 | 0.950 |
| 14,800 | 0.956 | 0.956 |

At 8,400 the study therefore carries about a 14% chance of a red primary gate from a property
already known: the in-sample optimism of a misspecified outcome model at n = 2,000. After a
verdict, adding replications to cross the bound is refused (`method-benchmarking.md`, Red
cells), so this must be settled now.

Fix: choose one of the following before the run and record it as D6, saying that the
reviewer's probe prompted it.
- **(a), recommended.** Apply the declared rule to all 8,000 throwaway draws. That gives 14,800 primary draws per
  law (`PRIMARY_REPLICATES` is shared by both laws). Update `PILOT_BIASES` and `PILOT_DRAWS`, or
  add a pooled-pilot constant, along with the two pinned probabilities and the record, README and
  docstring. This is not gaming: no margin, law, learner or cell moves, the rule is the one
  already declared, and the change uses only throwaway draws. Changing the count changes the
  primary seeds, and through `seed_labels(record, PRIMARY_REPLICATES, ...)` possibly the rule-L3
  suffixes. Rerun the seed tests and re-pin every cross-study coincidence (expect about one more).
  Also update the `TestTheSeedRules` count, E2's `SHARED_SEEDS` and the record's seed section.
  The cost is about 12,800 x 0.03, roughly 400 more core-s.
- **(b).** Keep 8,400 and state the 0.86 pass probability in the record. Then finding 2's
  route carries the risk.

Either way, registration must quote the realized bias of each positive and must not read the
passed bias leg as "unbiased". It means only "within 0.25 SD at n = 2,000".

### 2. SHOULD-FIX, before the run: state the support-row condition once, with the primary gate, and pre-declare the red route

The record ("Support row") and the `SUPPORT_OPTIONS` comment add the row "if and only if every
`interval_calibration` verdict and the `targeting_necessity` verdicts pass". The README adds
"both positives' bias legs included". These are two different rules. Under `gated`, a red
primary gate still publishes the run (`declared_run.py` copies the artifacts and then stops).
So the condition has to say which verdicts it reads.

Fix:
- Write one condition in the record, the README and the `SUPPORT_OPTIONS` comment: "the primary
  performance tests of both laws (bias leg, coverage floor, SE sanity), every
  `interval_calibration` verdict, and the `targeting_necessity` verdicts".
- Declare now the route for a red primary bias leg or a red positive calibration cell. The
  diagnosis is finite-sample in-sample optimism (no defect) unless the investigation finds a
  defect. The cell is then published red under `reporting` with an owner row, and no P11 row is
  added. The rule "Declare the route before the repeat run" exists so that this choice is made
  blind. With finding 1(b) it is the expected route in about one run in seven.

### 3. SHOULD-FIX, before the run: D2 is a legitimate correction, but state and pin its reason as the condition, not as the verdict it would fail

**Ruling on D2: legitimate.** The plan's necessity cell measures whether the fluctuation is what
removes the plug-in's bias. Its positive arm is meant to sit where Theorem 5 predicts a
first-order unbiased targeted estimate, which needs C3a: $d_n$ settles on $d_1$. For
`drop_w1` at n = 2,000 the rule has not settled. This is a property of the law and learner, and
it can be computed before any draw. The learner is saturated in `(A, W2)`, so each level's blip
is a difference of two cell means. Quadrature gives these flip probabilities:

| `W2` | limit blip | SE at n = 2,000 | z | P(rule flips), exact law | pilot share |
| --- | --- | --- | --- | --- | --- |
| 0 | 0.0371 | 0.0314 | 1.18 | 0.119 | 0.112 (446/4,000) |
| 1 | 0.0485 | 0.0317 | 1.53 | 0.063 | 0.064 (254/4,000) |

So about 17.5% of samples learn a rule other than the limit rule. In the pilot the targeted
arm's error is +0.16 SD on settled draws and +0.94 to +1.85 SD on flipped ones. The +0.30 SD is
therefore the winner's curse of an unsettled in-sample rule, not a targeting failure. The same
learner on the same law, cross-fitted, reads -0.009 SD (`learned_rule_cvtmle/properties.csv`,
`targeting_necessity/non_exceptional__targeted`, 2,655 draws). The plan carried RM30's "C3
holds" from a cross-fitted design, where a flipping rule does not bias the fold target, to an
in-sample design, where it does. That is a design bug: the cell would measure the wrong thing.

Several other facts support the ruling. Only one replacement was piloted. The other candidate
(the declared learner on `misspecified_limit`) was rejected because its *control* would not
fail, with displacement 0.09, not because a positive arm passed. The replacement's targeted bias
(+0.1185) equals the declared cell's generic optimism (+0.123), so it was not picked for an
unusually small bias. `drop_w1` stays published. The defect would be gaming only if the reason
were "its bias leg fails", and the code currently records exactly that reason:
`test_the_weak_limit_learner_would_miss_its_bias_leg` opens "The reason D2 replaced the plan's
learner: its targeted arm's bias leg passes with probability under 0.2".

Fix:
- Add a design test that pins the exact-law flip probabilities above by quadrature (abs
  tolerance 2e-3). Assert also that `WithoutW1MainLogistic`'s limit rule changes sign at an
  interior `W1` with a nonzero slope, so its rule moves continuously and flips no whole level.
  Rename the bias-leg test and restate its docstring as the consequence ("a learner whose rule
  flips in 17.5% of samples would miss the bias leg"), not the reason.
- In D2, state that the reason is C3a at this n, quote the flip probability and the
  cross-fitted RM30 reading, and say whether `WithoutW1MainLogistic` was chosen on its exact-law
  limit blip before its pilot and that no other replacement was piloted.

### 4. SHOULD-FIX, before the run: open question 2. The weak-limit diagnostic is the cell that shows the condition, so make it publish the mechanism, and fix what the row must say

**Ruling.** No new gated cell is needed, and the weak-limit pair should stay a diagnostic. A
verdict there would assert that the estimator fails, which the row does not need. A calibration
verdict at 1,200 draws could not resolve an SE ratio of 1.055 (99% half-width about 0.075). The
pair is, however, the study's only evidence for the condition the row needs, so it must carry
the mechanism in the artifact, not only in the pilot. The P11 `in_sample` row with both families
`parametric` will cover every fixed-form outcome model. That includes models whose limit
benefit is near zero for a large share of people, where the in-sample point is optimistic by
about 0.3 SD at n = 2,000 while the interval still covered (pilot SE ratio 1.055, coverage
0.951).

Fix:
- In `report_weak_limit`, publish the share of draws whose rule differs from the learner's limit
  rule. The artifact already carries it: a `drop_w1` rule takes one of four values, and `truth`
  differs from the limit rule's value, 0.531616, exactly when the rule flipped. Also publish the
  mean standardized error of the targeted arm on settled and on flipped draws. Name them, for
  example, `weak_limit_flip_share`, `weak_limit_settled_bias` and `weak_limit_flipped_bias`, add
  them to `extra_columns` and to `descriptions.py`, and quote them through `claims.py`.
- The row's limits must carry the sentence in "Limits text" item 3 below.
- The user guide states C3a and C4a in plain words (impl review finding 3 already asks for "the
  rule settles as the data grow"). Add this, with the measured values:
  "The in-sample fit chooses the rule and estimates its value on the same rows, so the estimate
  leans optimistic. When the rule is stable this is small: about [quote] of a standard error at
  2,000 rows here. When the estimated benefit of treatment is close to zero for many people, the
  rule can change from sample to sample, and the lean grows: about [quote] of a standard error
  when the rule changed in [quote] of samples. The interval still covered about 95% of the time
  in this study. The cross-fitted estimate (the default) evaluates each rule on rows that did not
  choose it, and it does not lean this way."

### 5. SHOULD-FIX, before the run: the law module's docstring states the opposite of D2

The module docstring of `tests/studies/_learned_rule_in_sample_law.py` says "Three outcome
learners". It lists `DropW1Logistic` as "The `targeting_necessity` learner … Its limit blip is
nonzero at both values of `W2`, so its rule settles and C3a holds; the fluctuation does all the
adjusting". It omits `WithoutW1MainLogistic`. The manifest will hash these bytes as the bytes
that ran. Fix: four learners, `WithoutW1MainLogistic` as the necessity learner, and
`DropW1Logistic` as the weak-limit diagnostic, with finding 3's reason. RM30's
`drop_w1_learner` docstring stays (it is right for the cross-fitted studies).

### 6. NOTE: open question 1, keep `passed = True` on the diagnostic families

**Ruling: keep `True`.** Every committed diagnostic row publishes `passed = True` and
`property_passed = True`. I counted 29 studies with diagnostic rows under `tests/canonical/`,
among them E1 (`fold_evaluated_strata`, `sparse_event_diagnostic`) and E2 (`learned_rule_strata`,
`weak_margin_diagnostic`). `fold_policy_diagnostics` documents the convention. The machinery
reads the role, not the flag:
- `document._property_verdict` renders a diagnostic row "reported";
- `claims.py` moves such rows from `property_cells_passed` to `property_cells_reported`;
- the red-cell ledger and the failure accounting skip the role.

An empty `passed` would be a new convention, and it would need a schema and reader change for
no gain. The two docstrings already say "the numbers were computed and are published".

### 7. NOTE: `target_distinction` is measured on `non_exceptional` only

The planned registration sentence ("the calibration verdicts cannot tell the full-sample target
from the fold average at this size") reads only the `non_exceptional` cell. On
`misspecified_limit` the limit rule is not optimal, so the value has a first-order sensitivity
to the boundary. My probe there gives a gap mean of 0.014 error SDs, a gap SD of 0.013 error SDs
and a mean disagreement of 0.024 over 4,000 draws, which is also negligible. Fix: scope the
sentence to `non_exceptional`. Alternatively, extend the reporting cell to the
`misspecified_limit` calibration draws, at about 7,200 x 0.095, roughly 700 more core-s, before
the run.

### 8. NOTE: the rate claim is theory, and the row covers every n

The record and README say the optimism is "of order `1/sqrt(n)` in its own SDs". That holds for a
settled parametric rule, but this study measures one n, and the weak-limit case shows a constant
that grows as the margin shrinks. Fix: at registration, say that the bias was measured at
n = 2,000 only, that theory makes it vanish relative to the SE as n grows once the rule settles
(C3a), and that smaller samples lean further. The row's key carries no n, so the limits must
say this.

### 9. NOTE: registration chores the declaration cannot do yet

- `tests/canonical/clause-bindings.csv`: rows for `learned-rule-in-sample` with each
  calibration clause, including the new `interpolating se ratio below band` (`se_high` binds the
  other below-band controls), and the three necessity clauses (`bias`, `pair_collapse`,
  `control_concentrated`, as in `learned-rule-compositions`). Add the study to the
  property-differential parametrization in `test_method_evidence.py`.
- `descriptions.py`: the scenarios, the families `target_distinction` and
  `weak_limit_necessity`, the cells `non_exceptional__interpolating_control`,
  `non_exceptional__fold_average` and `non_exceptional_drop_w1__*`, and the new summary columns.
- The row keeps `point_row`'s defaults (binary outcome, binary treatment, iid, no weights), so the
  key already keeps those fits out. The limits list should still name continuous outcomes (scaled
  by their observed range in sample, impl review note 6) and more than two arms as unmeasured.

### 10. NOTE: runtime and the regenerate command for a cloud runner

Runtime from the pilot (0.03 core-s per declared fit, 0.15 per `non_exceptional` calibration
draw) and my probe (0.12 core-s per `misspecified_limit` draw with its fold average, which the
declared run does not compute) is as follows. At 8,400 the record's figure, about 1,900 core-s,
stands. At finding 1(a)'s 14,800 it is 29,600 x 0.03 + 7,200 x 0.15 + 7,200 x 0.03 + 2,400 x
0.03, about 2,260 core-s: about 10 minutes of fits on 4 cores, plus the 10,000-draw bootstraps of
about 15 cells. "Allow an hour" holds.

The declared run refuses unless the tree is clean, `HEAD` equals its upstream, `cleverly` is
imported from the tree's `src`, every thread variable is 1, and the runtime is rule L7. The
branch has no upstream yet (`git rev-parse @{u}` fails), so push it first. On the runner:

```bash
git clone --branch x11-pr-f2 <remote> f2 && cd f2   # at the pushed commit with the fixes
uv venv --python 3.13.7 /opt/l7
uv pip install --python /opt/l7/bin/python numpy==2.4.6 scipy==1.18.0 pandas==3.0.5 \
    scikit-learn==1.9.0 joblib==1.5.3 pyarrow==25.0.0   # plus the rest of uv.lock's runtime set
export PYTHONPATH=$PWD/src:$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
mkdir /tmp/f2-out   # empty, outside the repository
/opt/l7/bin/python -u -m tests.canonical.learned_rule_in_sample.regenerate --jobs 4 --output /tmp/f2-out
```

Run nothing else on the machine, the fast tests included. Record the scratch and cache paths the
driver prints in the progress file, and resume a stopped run with a new empty `--output`. The
README's "takes `--output` and `--jobs` only" should add `--fresh`.

## Limits text registration must carry

1. The pointwise in-sample interval is measured at n = 2,000 on two RM30 laws, a correctly
   specified outcome model (`non_exceptional`) and one that cannot represent the blip
   (`misspecified_limit`). The fits use RM30's interaction logistic outcome model, marked
   parametric, a correct logistic treatment model and the plug-in rule. Binary outcome and
   treatment, iid rows, no weights. Rule learners, known treatment probabilities, weights,
   clusters, strata, continuous outcomes, more than two arms, and other n or learners remain
   experimental.
2. The target is `Psi_{d_n}(P0)`, the value of the one rule learned on every row. At this size
   the calibration verdicts cannot tell it from the fold-average target of the cross-fitted fit
   (quote `target_distinction`, `non_exceptional`). Which rule the truth reads is established by
   the unit witnesses W-a2 and W-a3. W-a4 (known `g` enters `H`) is a unit witness that no
   verdict here sees.
3. The in-sample point is optimistic. With a settled rule, quote the realized standardized bias
   of each positive (pilot +0.12 and about +0.2). The interval needs the learned rule to settle
   (C3a). For a fixed-form outcome model whose limit benefit is near zero, the rule changes
   between samples, and the point leans further: quote `weak_limit_flip_share` and the targeted
   bias on settled and flipped draws (pilot 17% of samples, +0.30 SD overall). The interval's
   coverage there is [quote]. The row covers such fits, and no check in the package detects them.
   The bias was measured at n = 2,000 only.
4. The necessity learner `WithoutW1MainLogistic` replaced the plan's `drop_w1_learner` before
   the run, because `drop_w1`'s rule does not settle at this n (C3a). The flip probability was
   computed from the law (finding 3). `drop_w1` is published as the weak-limit diagnostic.
   Cross-fitted, the same learner and law read -0.009 SD (`learned-rule-cvtmle`).
5. Adaptive in-sample outcome learners are outside the row: they warn
   (`InSampleLearnerWarning`), and the interpolating control's SE ratio of [quote] shows why.
6. No comparator: no maintained package fits the in-sample learned-rule TMLE.

## Plan items

- Before the run: finding 1 (count or route, D6), findings 2 to 5.
- At registration: findings 6 to 9 and the limits text above.
- Run: finding 10.
