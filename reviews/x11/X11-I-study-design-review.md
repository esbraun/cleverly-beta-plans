# X11 PR I study design review: `learned-rule-optimal-value`

Reviewed: `X11-I-study-design.md` (deviations and open questions 1 to 5) against
`X11-wave2-plan.md` rev 2.1 section 6, `X11-source-reads.md` (f), `X11-I-impl-notes.md`,
`X11-I-impl-review.md` (the nine study-design answers), the pilot script
`scripts/X11-I-calibration-pilot.py` and its rows, and the G and H study design reviews as
precedent. Code: worktree `/home/user/x11-pr-i`, branch `x11-pr-i` at ece38ef (declaration) on
4bff04b:
- `tests/studies/_learned_rule_optimal_law.py`, `learned_rule_optimal_value.py` and
  `learned_rule_optimal_value_properties.py`;
- `tests/canonical/learned_rule_optimal_value/` (README, `regenerate.py`);
- the edit to `tests/canonical/learned_rule_run.py` and its ledger row;
- the design, harness and cross-study seed tests.

Rules: `CLAUDE.md`, `method-benchmarking.md` (independent evidence, registration, a truth that
varies by replication), `mtp_study_tools.py`. Reviewer: Opus, 2026-11-01.

No declared study was run. I ran these:
- `test_learned_rule_optimal_value_design.py`, `test_learned_rule_optimal_value_harness.py` and
  `test_learned_rule_optimal.py`: 123 passed (`-n 2`, 44 s).
- **Independent quadrature** (`scratchpad/ireview/quad.py`): `scipy.integrate.quad` with the
  kinks as breakpoints for the values and variances, and my own Newton solver of the population
  logistic score equations on Gauss-Legendre nodes for each learner's limit. It shares no code
  with the study module.
- **The declarer's pilot rows**, read again (`scratchpad/i/pilot/*.parquet`,
  `scratchpad/i/probe/known.parquet`): 4,000 + 4,000 + 1,000 + 1,000 pilot draws and the 4,000
  probe draws. Every reading in the record reproduces to four digits. I also read the regret
  spread, each cell against `psi~0n`, and the mean SE against the SD.
- The sizing functions of the design test, on the pilot, probe and pooled readings, and the
  stress test.
- Source reads: `_support.py` (`support_key`, `is_covered_by`), `tmle.py` (fold-evaluated
  variance), `registry.py`/`schema.py` (`n`, `scenario_n`), `declared_run.py`,
  `learned_rule_run.py`, and the `properties.csv` files of committed studies (property cells at
  their own `n`).

The worktree is unmodified (`git status` clean). The ledger row's `current` hash `0b444e9a…`
equals `sha256sum tests/canonical/learned_rule_run.py` at ece38ef, and the row's new sentence
names PR I.

## Verdict: APPROVE WITH CHANGES

The design is sound, and nothing blocks the run. The gate matches the source's conditions, and
the laws are classified correctly. All three truths, the bound, the 0.600 tie mass and the
control's gap reproduce by an independent computation. The primary (1,600), calibration
(13,200) and control (1,200) counts follow the declared rule correctly, and the rule does not
count pilot error twice. The control fails for the right reason: it covers its own data-adaptive
target. Keeping the control at n = 2,500 is acceptable (finding 6).

Four FIX findings should land before the run, because three of them change hashed module text or
a published column:
- Finding 1: publish the readings against `psi~0n` as descriptive summary columns. Registration
  is to quote them, and the page may quote only numbers in the artifacts.
- Finding 2: cut `estimated_g_report` from 13,200 to 1,200 draws (open question 1). The run
  becomes 18,400 fits instead of 30,400, about 40% cheaper.
- Finding 3: record what the regret does to each verdict. Against `Psi_d0`, the primary bias
  interval will exclude zero.
- Finding 4: correct stale names and two small misstatements in the hashed docstrings.

Findings 5 to 11 are rulings, registration chores and run notes.

## What I checked and found correct

| item | judgment |
| --- | --- |
| subject and key | **Correct.** `TMLE(learned_rule=LearnedRule(), estimands=["ey_optimal_rule"], n_folds=10, cv_evaluation=True, targeting_scheme="pooled", g_bounds="auto")`, RM30's interaction learner, `treatment_probabilities` in the known-g cells. `measured` stops the run when a known-g fit does not key `known_mechanism`, and the harness test mutates this |
| truths and limits | **Correct, independently.** My `quad` and Newton values are `Psi_d0` 0.577115, 0.557421 and 0.547362. The `D*(d0)` SDs are 0.664444, 0.691170 and 0.669161; the trapezoid's 0.664438 is 6e-6 off at the rule's kink, which only scales the noise control. The `wrong_limit` limit rule treats nobody (coefficients 0.199, A -0.498, W1 0.487, W2 -0.299, A·W1 0.063, A·W2 0.045, W1·W2 0.025). Its value is 0.512179, its gap 0.045242 and its curve variance 0.4741, so the gap is 2.94 SE at n = 2,000, 3.000 at 2,085 and 3.29 at 2,500. The hinge learner's limit is exactly the law (0.2, 0, 0.5, -0.3, 0, 0, 0, 1), so C3f holds off the tie set. The tie mass is exactly P(W1 <= 0.2) = 0.6, and 0.600125 is the grid's half cell. 40% in the impl review was wrong, and the declarer's correction is right. `d0`'s shares are 0.55 and 0.4 exactly, and 0.292893 for `wrong_limit` |
| gate | **Matches the theory** (finding 5). `gated()` reads `LIMITS`, the design test recomputes `LIMITS` by quadrature, and the deliberate mutations fail the right leg: `wrong_limit` fails only C3f, and the hinge law fails only C7. My margin readings at t = 0.005 to 0.05 are 4.02 to 4.07, 1.96 to 1.97 and 2.03 to 2.08 |
| fold-evaluated variance and centring | **Consistent with the source.** JCI App B: sigma_n^2 = (1/J) sum_j P_nj D*_nj^2, the uncentred fold second moment (the pooled IC mean is 0, fold means need not be). `tmle.py` uses the raw fold curves uncentred for rows and centres within folds only for clusters. The harness's `oracle_se` is the centred population variance at the fold rules. The two differ by order 1/n_v, and the pilot agrees: mean SE 0.01489 against a mean oracle SE of 0.01487 |
| truth flag | **Correct.** `truth_varies_by_replicate=False` because the target is the fixed `Psi_d0`. `psi~0n` and the regret are descriptive columns, and `regret >= 0` held on every pilot row (minimum 4e-5 in the gated cell, 0 in the hinge cell, 0.023 in the control) |
| harness | **Correct.** Each fold's rule is refit with `fit_on_rows`, rule L4 is checked on every validation row, and the fold values are integrated by the truth's own trapezoid, so the quadrature error cancels in the regret. Rule L4 held on all 14,000 pilot rows with no solver or other warning |
| controls | **Pilot-checked twice.** x0.80: 0.7771/0.8698 (pilot) and 0.7981/0.8832 (probe). Noise: 0.6971/0.8297 and 0.6999/0.8300. Each is far outside (0.93, 1.07) and (0.92, 0.98). Target control: coverage 0.0922, SE ratio 1.013. The x0.80 factor, the noise unit and the 0.92 ceiling predate the pilot |
| `PROPERTY_RULES` | **Complete and read by code.** `calibration_rule(efficiency_band=None)` and `TARGET_RULE`, whose `below_judge` reads `margins.calibration_coverage[0]`, the value `target_verdicts` reads. The diagnostics have no rule, and `_scored` keeps them out of the pass ratio |
| lost-fit accounting | **Correct.** A lost calibration positive is charged to its two derived controls, and each other family to its one cell |
| seeds | **Correct.** 30,400 distinct own sample seeds. None is shared with RM30, the boundary study or the other X11 studies, and none equals a record or resampling seed. Every rule-L3 suffix is `()`. The 20269121 → 20269151 change and the two refused pilot labels happened before any draw: seed hygiene, which the test pins. `learned_rule_run.declared_sample_seeds()` equals the union, and the smoke record draws no declared seed |
| edits outside the study | **Result-neutral and declared.** `learned_rule_run.py` changes only `declared_sample_seeds()` and its docstring, which only a smoke run reads. The other X11 design tests import this study's draws, so their unions follow it |
| manifest modules | **Complete** (`test_the_module_list_holds_every_study_specific_import`) |

## Findings

### 1. FIX, before the run: publish the readings against `psi~0n` as descriptive summary columns

Registration is to say that the gated cell is centred against `psi~0n` (bias -0.01 SD), and the
control's case rests on the same comparison. The pilot rows show both clearly:

| cell (pilot) | against `Psi_d0`: SE ratio, coverage, std. bias | against `psi~0n`: SE ratio, coverage, std. bias | mean regret |
| --- | --- | --- | --- |
| known `non_exceptional` (pooled 8,000) | 0.9843, 0.9427, -0.1044 | 0.9928, 0.9456, -0.0105 | 0.00142 |
| `wrong_limit` | 1.0130, 0.0922, -3.2946 | 1.0017, 0.9455, +0.0098 | 0.04496 (gap 0.04524) |
| estimated g | 0.9807, 0.9370, -0.1191 | 0.9898, 0.9430, -0.0289 | 0.00138 |
| `partially_exceptional` | 0.8824, 0.9080, -0.0238 | 0.8853, 0.9090, +0.0263 | 0.00088 |

The control misses `Psi_d0` only because its target is `Psi_d1`. Against its own `psi~0n` it
covers at 0.9455 with an SE ratio of 1.00. That is the right-reason witness for the must-fail
control. The page cannot state it today: `OPTIMAL_SUMMARY` publishes only the mean regret and
the disagreement, and the rule "quote nothing by hand" forbids typing 0.9455. Adding the column
after the run would change the summary that the fast tier recomputes from committed rows.

Required change, in `learned_rule_optimal_value_properties.py`:
- Add `rule_value_standardized_bias`, `rule_value_coverage` and `rule_value_se_ratio` to
  `OPTIMAL_SUMMARY`.
- In `report_optimal`, compute them per cell from `error = estimate - rule_value`:
  `mean(error) / sd(error)`, `mean(|error| <= CRITICAL * std_error)` and
  `mean(std_error) / sd(error)`. Every row has `estimate`, `std_error` and `rule_value`, and the
  derived controls carry the positive's `rule_value`.
- Keep them read by no verdict. Add a harness test that pins them on a fixed frame, and add them
  to the columns the property differential perturbs.
- The primary has `rule_value` in `harness.csv.gz`. The calibration cell is the same law and n
  at 13,200 draws, so the page can quote it there and needs no primary column.

The fallback, if this is not done: drop "about -0.01 against `psi~0n`" from the registration
text, and describe the control only as "coverage of `Psi_d0` below 0.92".

### 2. FIX, before the run: cut `estimated_g_report` to 1,200 draws (open question 1)

**Ruling: cut.** At 13,200 draws the cell costs 43% of the run (about 2,880 of 6,600
core-seconds) and decides nothing:
- No verdict reads it, and one cannot be added after the run. A future support row for
  estimated `g` needs a gated cell with its own positive and controls, declared beforehand
  (impl review answer 6). So the precision of 13,200 draws can never become evidence.
- With a correct outcome model, theory expects the same reading as the known-g cell. The g-score
  projection term vanishes when `Qbar` is correct, so estimating `g` by a correct logistic model
  leaves the curve unchanged to first order. The pilot agrees: 0.981/0.937/-0.119 estimated
  against 0.971/0.936/-0.104 known.
- At 1,200 draws the cell reads coverage to ±0.018 (99%) or ±0.014 (95%), the SE ratio to about
  ±0.043 (95%), and the bias to ±0.057 SD (95%). That is enough to show a gross failure, such as
  coverage below 0.90 or an SE ratio below 0.9, which is what the E2 admission needs (answer 1:
  "so that the E2 admission has a measured number").
- Publishing a no-verdict number with gated-cell precision invites the page to treat it as
  evidence, against the record's own "a reading, not a claim".
- The study's floor rule (1,000 as a multiple of 400) already sets the exceptional report at
  1,200, so using it for both reports is one rule, not a new one.

The change is driven by cost and by the cell's role, not by its reading, and no verdict reads
the cell, so it is legitimate before the run. Record it as a deviation with this reason.

Required edits:
- `learned_rule_optimal_value_properties.py`: `ESTIMATED_REPLICATES = 1_200`, with the comment
  "the study's floor of 1,000 draws as a multiple of 400, as for the exceptional report; no
  reading moves it".
- `test_learned_rule_optimal_value_design.py`: `TOTAL_SEEDS = 1_600 + 13_200 + 1_200 + 1_200 +
  1_200` (18,400). In `test_the_reporting_counts_follow_their_rules`, assert
  `ESTIMATED_REPLICATES == EXCEPTIONAL_REPLICATES == 1_200`.
- `test_learned_rule_study_harness.py:125`: `+ 30_400` becomes `+ 18_400`.
- README (estimated-g row, "Run": 18,400 fits, about 3,800 core-seconds, roughly 16 minutes at
  four jobs), the record (cells, total, runtime, open question 1) and the commit message.
- `learned_rule_run.py`'s text does not change, so its ledger hash stays. The new seeds are a
  subset of the old ones, so no seed test can newly fail. Re-run the X11 design tests anyway.

If the owner prefers to keep a closer reading for E2, 2,000 draws (coverage ±0.014 at 99%) is
the most I would spend. Any count must be fixed before the run.

### 3. FIX, before the run: record what the regret does to each verdict (open questions 4 and 5)

**Gating against `Psi_d0` is sound, and it is the point of the study.** `ey_optimal_rule`
claims `Psi_d0`. The W-f1 identity makes the point estimate and SE bit-for-bit the learned-rule
fit's on the same draw and folds. A cell gated against `psi~0n` on this law, n and learner would
therefore repeat RM30's gated learned-rule cell. The only new claim is that the regret is small
enough for the interval to cover `Psi_d0`, and only a `Psi_d0` gate tests it. So the primary
must not target `psi~0n`. But the effect of the regret must be stated where a reader meets it.

What the pilots show at n = 2,000:
- **Bias.** The mean regret is 0.00142, or -0.104 estimate SDs. The 99% interval of the primary
  bias at 1,600 draws will sit near [-0.17, -0.04]. It excludes zero, and it passes the ±0.25
  leg (pass probability 0.997 on that leg). The published primary will therefore show a
  "significant" bias, and it is the regret.
- **Coverage.** A bias of 0.104 SD costs about 0.0012 of coverage at an SE ratio of 1 (0.9488
  against 0.95). The gap from 0.95 is mostly the SE ratio.
- **SE ratio: the 0.971 versus 0.998 reading.** In both pilots the mean reported SE is 0.01489,
  and it equals the oracle SE. Only the empirical SD differs, 0.01532 against 0.01492: 1.5
  combined pilot SDs, which is sampling error in the SD. The bootstrap SD of the SE ratio at
  4,000 draws is 0.0116, and the `C_FIT` model gives 0.0120. Against `psi~0n` the pooled ratio is
  0.993. Against `Psi_d0` the regret's own spread (SD 0.0015) widens the error's SD by 0.86%, so
  the pooled ratio is 0.984. Both effects of the regret are of order n^{-1/2} relative to the
  SE, under C8 with a parametric outcome model. The coverages differ by 2.6 combined SEs
  (0.9360 against 0.9495). That is about a 1% event, it moves with the same SD draw, and the
  probe was declared before it ran. Neither reading points to a defect.

Required change:
- Record: replace open questions 4 and 5 with the three bullets above. Rephrase the "pilot-driven"
  deviation: the family-wise rule requires every leg that can fail. The coverage floor (primary)
  and the coverage band (calibration) can fail at a coverage of 0.936, so leaving them out of the
  first sizing was incomplete, not a choice. Adding them was required and could only raise the
  counts.
- README "What registration must state": add that the primary bias interval is expected to
  exclude zero because of the regret, and that the SE ratio against `Psi_d0` carries the
  regret's spread (about 0.9% at n = 2,000).
- Optional: in the docstring of `PRIMARY_REPLICATES`, change "the pilots' mean regret is 0.094
  estimate SDs" to "…; the bias interval is expected to exclude zero".

### 4. FIX, before the run: stale names and two small misstatements in hashed docstrings

Python module hashes are recorded and not gated, so these edits are free now. They should land
before the run, so that the manifest hashes the text that ran.
- `_learned_rule_optimal_law.py` lines 3 and 285 cite `:mod:`tests.studies.learned_rule_optimal``,
  which does not exist. Use `tests.studies.learned_rule_optimal_value`. Line 35 cites
  `tests/unit/test_learned_rule_optimal_design.py`; use `test_learned_rule_optimal_value_design.py`.
- `learned_rule_optimal_value.py` lines 16, 70 and 92, and
  `learned_rule_optimal_value_properties.py` lines 90 and 95, cite
  `test_learned_rule_optimal_design`. Use `test_learned_rule_optimal_value_design`.
- `MAX_DISAGREEMENT`'s comment says "the quadrature's tolerance, two grid points". One grid
  point carries mass 0.0005 × 0.25 = 1.25e-4, so 1e-3 is eight grid-point masses. Write "eight
  grid-point masses, far below the control's 0.293".
- `CONFIGURATION["variance"]` says "of the stored curve". The variance reads the raw fold curves.
  The stored curve is scaled by n/(V n_v), which is 1 only for equal folds (n = 2,000 and 2,500
  with V = 10 give equal folds). Write "of the raw fold curves, uncentred within each fold (JCI
  App B)".

### 5. NOTE: the gate matches the source (check 1)

JCI Section 7.2, last paragraph (source reads (f)), licenses the CV-TMLE as CAN for `Psi_d0`
when:
1. the rule's limit is `d0` (d1 = d0, which is C3f);
2. the law is non-exceptional (condition (5), C7);
3. `g` is known;
4. the fold-averaged second-order remainder `R2` is o_P(n^{-1/2}). Lemma 1 bounds `R2` through
   the margin moment condition (6) and the rates of Table 1.

Theorem 6's own condition, that `max_j P0{D*(d_nj) - D*(d1)}^2 -> 0` for a fixed `d1`, follows
from 1 and 2 when the blip estimate is consistent. The gate reads 1 to 3 at the learner's
population limit, and the correct parametric learner supplies the n^{-1/2} rate that 4 needs.
With exponent alpha = 1, the regret is O_P(n^{-1}) in sup norm, or O_P(n^{-2/3}) in L2 norm.
Either is o_P(n^{-1/2}).

The classification is right:
- `non_exceptional` (0, 0, 4.07) gates.
- `wrong_limit` keeps C7 and C8 and fails only C3f, so it is a pure C3f control.
- The hinge law keeps C3f (exact model, disagreement 0) and C8 off the tie set, and fails only C7.

Two refinements, neither a change:
- "C8 margin ≤ 10" is a bound on the **constant** at exponent 1, read at four levels of t. It
  does not certify the exponent in general. Here the exponent is analytic: each blip is smooth
  with a nonzero derivative at its roots, and W1 is uniform. The 10 has no theoretical role, and
  any finite constant would do. Say "bounded density of the blip at 0, verified analytically"
  rather than "margin exponent ≤ 10".
- C7 is read on `b0`, which is the definition of an exceptional law, and C3f off the tie set.
  Both are right.

### 6. NOTE: the control at n = 2,500 is acceptable; no change (check 3)

No code or document rule says that a record holds one n for every row. `StudyRecord.n` is the
primary scenarios' size (with `scenario_n` for others). `schema.py` checks the primary rows
against `record.sizes(record.n)`. Property rows carry their own `n`: `_replication` checks each
family's declared n, and `property_verdicts` reads each group's own n. Committed studies already
publish property cells at sizes other than the primary's:
- `mtp_pricing`: `ratio_necessity` at 4,000;
- `drtmle_oat_per_arm_strata_missing`: 2,250;
- X19's calibration at 48,000 beside a primary of 80,000.

The noise control reads `CALIBRATION_N` (2,000), the correct size. The `bound:` claim falls back
to `record.n`, which is also the calibration cell's size.

The 2,500 is W-f2's declared condition, not a verdict need. At 2,000 the control would still
fail by a wide margin (expected coverage 0.164 against the 0.92 ceiling). Moving it now would
throw away a quadrature-set, pre-declared n for nothing.

Registration must name the control's n wherever the cell is described: the `descriptions.py`
cell text, the page, and the limits. It must not reuse the page's `n` quantity, which is
`record.n` = 2,000, for the control.

### 7. NOTE: sizing rulings (check 2)

I reproduced every count and probability in the design test:

| reading | primary R (P at R) | calibration R (P at R) |
| --- | --- | --- |
| pilot alone | 1,600 (0.987; 1,200 gives 0.9435 = 0.985 bias × 0.958 floor) | 13,200 (0.9524 = 0.963 SE leg × 0.989 coverage leg; 12,800 < 0.95) |
| probe alone | 1,200 | 3,200 |
| pooled 8,000 | 1,200 | 4,400 (0.958; 0.9998 at 13,200) |
| stress test, one pilot SE adverse on each, read as known | | 0.9685 at 13,200 |

- **No double counting.** `bias_pass` uses spread sqrt(1/R + 1/pilot), and `_predicted` adds
  1/pilot once and then takes the exact CP bound of the predicted hits. The stress test passes
  `known=True`, which drops pilot error and keeps run error. That is G's lesson applied.
- **The arm model.** A single positive cannot use `replicates_from_pilot`, which needs at least
  two arms. `per_arm_pass` on one cell is the single-cell predictive rule, as in F2 and H.
- **The max-of-two rule** was declared before the probe (script docstring, design test), and it
  can only raise a count. That makes it a stated condition, not tuning toward a pass. It is
  stricter than the project rule: the pooled 8,000 alone would give 1,200 and 4,400. Lowering
  the counts now, after the probe came out favourable, would be choosing a rule after the
  result, so **keep 1,600 and 13,200**. The extra cost is about 9,200 fits, roughly 8 minutes
  at four jobs.
- **The product as a joint bound.** The SE and coverage legs fail together on the low side, so
  P(both) ≥ the product. Accepted.
- **Control.** `ceiling_pass(0.092, 400, 0.92)` > 0.9999, so the floor gives 1,200. Correct.
- `OFF_MEAN` (0.015) flags a defect suspect only in `replicates_from_pilot`'s pooled-arm path,
  which does not apply here. The pooled ratio's 0.0157 distance from 1 is explained by finding 3
  (the regret's spread and the SD's sampling error), not by the SE.

### 8. NOTE: controls fail for the right reason; the exceptional cell's cause (check 5)

- `optimal_target_control`: SE ratio 1.013, so the miss is all bias (-3.29 SD), which is the
  quadrature gap (realized regret 0.04496 against 0.04524). The cell covers its own `psi~0n` at
  0.9455 (finding 1). It isolates C3f.
- x0.80 and noise: they fail the SE band, and their coverages (0.87 to 0.88 and 0.83) fall
  below 0.92. Both are the instrument's own failure.
- `exceptional_law_report`: the SE ratio is 0.885 against `psi~0n` as well, with a regret of
  only 0.0009. So the under-coverage does not come from the regret. It comes from the fold rules
  not settling on the tie set (mean disagreement 0.29, up to 0.71). That breaks Theorem 6's
  fixed-limit condition, so even the data-adaptive target loses its linearisation. The README's
  "no claim" is right. The registration text should state this cause (Limits item 5).

### 9. NOTE: the support row and its registration condition

`SUPPORT_ROWS` declares one row: P12, `("fold_evaluated",)`, `{"known_mechanism"}`.
`is_covered_by` requires equality on every axis except the family. So an estimated-g fit
(qualifiers `{}`) is not covered, nor are `repeats > 1` (`repeated`), clusters
(`dependence`), rule learners (`rule_learner_*`), known regimes (`known_regimes`), fold
targeting or the stacked report. The condition names every verdict the row reads (primary bias,
floor and SE sanity; all calibration; the target control) and the red route. That is complete.

At registration, build the row with `point_row("T…", ["learned-rule-optimal-value"],
families=("P12",), splitting=("fold_evaluated",), qualifiers=("known_mechanism",), cells=[...])`
with the defaults for a binary outcome, binary treatment, `iid`, no weights and complete data,
and test the key of a declared fit against it. The row cannot see the learner, the law or C7, so
the limits text carries those conditions.

### 10. NOTE: registration chores; nothing is needed before the run

- Add `estimated_g_report` and `exceptional_law_report` to the no-verdict family list in
  `tests/unit/test_method_evidence.py` (beside `weak_margin_diagnostic`, about line 1784), each
  with a one-line comment.
- `descriptions.py`: entries for the four families, the five cells (naming n = 2,500 for the
  control) and the descriptive columns (`mean_regret`, the disagreement triple, and finding 1's
  three columns).
- `document.py`: render `OPTIMAL_SUMMARY` and the target control.
- `clause-bindings.csv`: `TARGET_RULE`'s clause and the calibration clauses.
- Add `property_differential`'s parametrization. `test_every_verdict_writer_is_read_by_a_property_module`
  fails until registration, as for G and H (open question 3).
- `_support_rows.py` (finding 9), the evidence page at `the-value-of-the-optimal-rule`, roadmap
  (f) removed with (f2b) and (f3) added, and F27's exceptional-law row, as the plan lists.

### 11. NOTE: runtime and the run (check 6)

Pilot wall time: 4,000 known draws in 201 s at four jobs, which is 0.20 core-s per fit. Fits,
truth and refits:
- as declared, 30,400 fits: about 6,100 core-s, about 26 minutes of fitting at four jobs;
- with finding 2, 18,400 fits: about 3,700 core-s, about 16 minutes.

Add the bootstraps of the summaries, and allow 35 or 20 minutes. The record's figure stands.
The pilots ran on Python 3.13.17 and numpy 2.5.4, not L7. Both learners use `C=1e6`, so
scikit-learn's `penalty` deprecation path (H finding 4) does not arise. Another session was
using the CPU here (load 4 on 4 cores), so run on a quiet machine.

The declared run refuses unless the tree is clean, `HEAD` equals its upstream (push the fixes
first), `cleverly` imports from the tree's `src`, every thread variable is 1, and the runtime
is L7 (Python 3.13.7; numpy 2.4.6, scipy 1.18.0, pandas 3.0.5, scikit-learn 1.9.0, joblib
1.5.3):

```bash
export PYTHONPATH=$PWD/src:$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
/opt/l7/bin/python -u -m tests.canonical.learned_rule_optimal_value.regenerate \
    --replicates 4 --jobs 2 --allow-failures --output /tmp/i-smoke --property-harness-check 3
mkdir /tmp/i-out   # empty, outside the repository
/opt/l7/bin/python -u -m tests.canonical.learned_rule_optimal_value.regenerate --jobs 4 --output /tmp/i-out
```

The smoke's divide-by-zero warning comes from the SE-ratio bootstrap at R = 4 (H finding 5) and
cannot occur at R ≥ 1,200. Keep the scratch directory and checkpoints until the PR merges
(`declared_run.py`).

## Limits text registration must carry

1. The fold-evaluated CV-TMLE of the value of the optimal rule (`ey_optimal_rule`), measured on
   one law at n = 2,000: a binary treatment and outcome, ten equal folds, pooled targeting, the
   plug-in rule, `repeats=1`, no weights, clusters, strata or known regimes. The treatment
   mechanism is **known** (`treatment_probabilities`). The outcome model is a correctly
   specified parametric logistic model, so its limit rule is the optimal rule. The blip
   `0.1 + W1` has no tie set and a bounded density at 0 (margin exponent 1, verified
   analytically). Nothing is measured for a misspecified or flexible learner, a law with ties,
   a steeper margin, or another n.
2. The interval targets `Psi_d0` only up to the regret `Psi_d0 - psi~0n`, which is O_P(1/n) under
   these conditions. At n = 2,000 the regret is about 0.1 SE. The primary bias interval
   excludes zero because of it, and it lowers the SE ratio against `Psi_d0` by about 0.9%.
   Quote the published mean regret and the readings against `psi~0n` (finding 1). One n is
   measured, so the rate is not shown.
3. `optimal_target_control` runs at n = 2,500, not 2,000. With a learner whose limit rule is not
   `d0` (here it treats nobody, against 29.3%), the interval covers `Psi_d1` and misses
   `Psi_d0`. Quote its coverage of both targets.
4. Estimated `g`: a reading for decision E2, not a claim, and no support row. Quote its bias, SE
   ratio and coverage with their intervals at the cell's draw count.
5. Partially exceptional law (blip zero on 60% of the population): no claim. The interval
   under-covers because the fold rules do not settle on the tie set, which breaks the
   fixed-limit condition. The regret is not the cause. Quote the coverage, the SE ratio against
   both targets, and the disagreement range.
6. The rule's own learner, clusters, `repeats > 1`, fold targeting, the stacked report, three or
   more arms and estimated `g` stay experimental. Weights, strata and contrasts with the optimal
   target are refused.
7. No comparator exists.

## Plan items

- Before the run: findings 1 to 4. They change two study modules, the design and harness tests,
  `test_learned_rule_study_harness.py`, the README and the record. No law, threshold, seed rule
  or gated count changes. Only the estimated-g count falls.
- At registration: findings 6, 9 and 10, and the limits text.
- Run: finding 11, with the L7 smoke first.
