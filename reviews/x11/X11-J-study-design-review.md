# X11 PR J study design review: `learned-rule-intermediate`

Reviewed: `X11-J-study-design.md` (sizing, probe rule, deviations, open questions 1 to 4) against
`X11-wave2-plan.md` rev 2.1 section 7 and its shared study rules (lines 42 to 54),
`X11-J-impl-notes.md`, `X11-J-impl-review.md` (finding 6), the scripts
`scripts/X11-J-calibration-pilot.py` and `scripts/X11-J-sizing.py`, and the H and I study design
reviews as precedent. Code: worktree `/home/user/x11-pr-j`, branch `x11-pr-j` at b2d7b977
(declaration) on c44b067 / 390c741 / 099c064:
- `tests/studies/_learned_rule_intermediate_law.py`, `learned_rule_intermediate.py` and
  `learned_rule_intermediate_properties.py`;
- `tests/canonical/learned_rule_intermediate/` (README, `regenerate.py`);
- the edit to `tests/canonical/learned_rule_run.py` and its ledger row;
- `test_learned_rule_intermediate_design.py`, `test_learned_rule_intermediate_harness.py` and the
  seed unions of the other X11 design tests.

Rules: `CLAUDE.md`, `method-benchmarking.md`, `mtp_study_tools.py` (both sizing rules and their
docstrings). Reviewer: Opus, 2026-11-02.

No declared study was run. I ran these (scratch deleted afterwards; `git status` clean):
- The design and harness tests: 58 passed (`-n 2`, 44 s, load 5 on 4 cores).
- **Independent quadrature** with `scipy.integrate.quad` and the rule kinks as breakpoints, sharing
  no code with the law module: the values, the `D*` SDs, the drop_w1 limits, the term-dropped
  population SE ratios, and the positivity along each cell's rule.
- **One fit at n = 100,000** of each of the learned and the known cell: reported SE times
  `sqrt(n)` against the quadrature bound, which is independent of the exactness gate.
- **400 outcome fits** on 1,800-row training sets: the fold-rule disagreement and regret at each
  level.
- The sizing functions of the design test and of `mtp_study_tools`, on the pilot, probe and pooled
  readings, under both rules and several predictive models (finding 1).
- Support keys of the learned, known, static, contrast, fold-targeted, stacked and three-level
  fits, against `registered_rows()`.
- A scan of the Clopper-Pearson bounds `beta.ppf` gives at the declared counts (finding 9).

I could not re-read the pilot rows. No `learned.parquet`, `known.parquet` or `drop_w1.parquet` of
labels 20270811 or 20270823 exists under `/tmp`, `/home/user` or any session scratchpad, and the
record does not say where they were written (finding 4). Every pilot number below is the record's
pinned value.

## Verdict: APPROVE WITH CHANGES

The law, truths, learners, harness, exactness gate, controls, seeds and support keys are sound.
Nothing blocks the run. The sizing is the weak part, as the brief says. Its numbers are computed
correctly, but the record misdescribes how two of them were reached, and one count rests on no
rule that read its data.

- **Learned calibration: keep 20,000.** The per-arm rule is the one that fits two distinct levels,
  and the wave-2 plan names it. On the pooled readings it predicts family-wise 0.9998 at 20,000.
  The arm-pooled 0.907 is an artefact of its two-arm `tau` bound, not a prediction for these
  cells. The probe rule's fallback, which put the draw at the budget, was fixed before the pooled
  reading it applies to. It only raises the count, and it buys robustness to the unexplained
  2.6 SD split between the two `z = 1` pilots (finding 1).
- **Known calibration: cut to 10,000 (open question 1: yes).** No rule fixed in advance set 20,000.
  The fallback text names the learned levels only. Its trigger, the arm-pooled rule, cannot return
  a count for two arms on a 4,000-draw pilot even at a pooled mean of exactly 1.000, so the
  trigger says nothing about the known readings. The per-cell rule, the only declared rule that
  reads them, gives 10,000 (0.976) (finding 2).
- The 0.959 SE ratio at `z = 1` shows no estimator defect. Positivity, `q`, and the `1{Z = z}/q`
  variance are each ruled out by a check that does not use the pilot (finding 3).

Before the run (they change hashed module text, cells or counts): findings 1, 2, 4, 5, 6, 7 and 8.
Findings 9 to 15 are rulings, checks and run notes.

## What I checked and found correct

| item | judgment |
| --- | --- |
| subject and keys | **Correct.** `TMLE(learned_rule=LearnedRule(), n_folds=10, cv_evaluation=True, targeting_scheme="pooled", g_bounds="auto")` with `intermediate="Z"`, correct logistic `g`, `q` and outcome models. Learned fits key `family={"P11"}`, known-rule fits `{"P5"}`, both `splitting=("fold_evaluated",)`, `missing=("intermediate",)`, no qualifiers (probed at both levels). `measured` stops the run if the key does not read the intermediate |
| truths, by independent quadrature | **Correct.** Optimal values 0.577115 and 0.597071 (exact to 6 digits). The `D*` SDs are 1.120875 and 0.882349, against the trapezoid's 1.120917 and 0.882374. Known-rule values are 0.576494 and 0.581889 (trapezoid 0.576491 and 0.581904), and their SDs 1.105309 and 0.855356. Every gap is the trapezoid's O(h) error at the rule kink. It is at most 1.5e-5 in a value, under 0.1% of an SE, and in the SDs it only scales the noise controls. Disagreement between the levels' rules: exactly 0.30 (0.30025 is the grid's half cell). The level-0 value equals RM30 `non_exceptional`'s 0.577115 (I review) |
| drop_w1 limits | **Correct.** Cell means `E[g0 q0 Qbar0]/E[g0 q0]`: the rule treats everyone at `z = 0` (gaps +0.092, +0.105) and nobody at `z = 1` (-0.120, -0.110). Bias +0.098305 (3.26 bound-SEs; the record says 3.27) and -0.025308 (-1.17). Both limit rules are far from a tie, so unlike H's `drop_w1` the fold rules settle |
| Z model's W1 coefficient | **Legitimate, chosen by quadrature before the pilot.** At -0.4 the `z = 1` bias is -0.0126 (0.58 SE); at -0.8, -0.0193; at -1.2, -0.0253. The cost is the 0.045 positivity corner, which lies off every positive cell's rule (finding 3) |
| variance with `1{Z = z}/q`, independent of the gate | **Correct.** At n = 100,000, SE·sqrt(n) over the bound reads 0.9942 and 0.9969 (learned, `z = 0, 1`) and 0.9996 and 1.0009 (known). The term-dropped curve would read 0.60 and 0.75 |
| exactness gate | **Correct and read by code.** `harness` raises `HarnessMismatch` when the longhand fold variance with `1{Z = z}/q` differs from the reported one by more than a relative 1e-8. `HarnessMismatch` subclasses `RuntimeError`, and `recordable()` records only a plain `RuntimeError` raised in a listed library, so the run stops; a lost-fit allowance cannot absorb it. The longhand reads the fit's own `g`, `q` and `Qbar*`, so it checks the variance's assembly, not the nuisances. The n = 100,000 check above covers those |
| harness and truth | **Correct.** Fold refits via `fit_on_rows`, rule L4 per level against the realized rule and the stored fold rules, the design checked against `counterfactual_design` at each arm and level, and a weight of 1/V. `truth_varies_by_replicate=True` |
| controls | **Fail for the right reason** (finding 13) |
| `PROPERTY_RULES` | **Complete.** `term_dropped_control` is in `SE_CONTROL_SIDES` ("below"), `calibration_rule(efficiency_band=None)` sends the noise control to the SE-ratio rule, and `paired_displacement` takes the absolute displacement, so the negative `z = 1` displacement (-1.16) reads 1.16 |
| seeds and ledger | **Correct.** 42,400 own sample seeds, distinct, meeting no RM30 or X11 seed and no pilot seed (pinned). The seed search ran on seed overlap only, which is result-blind. `learned_rule_run.py` changes only `declared_sample_seeds()` and its docstring. The ledger's `current` `09871e6c…` equals `sha256sum` at b2d7b977. One missing full stop (finding 7) |
| support rows | **Match no existing row.** The learned P11 key is one axis (`missing`) from T24; no row is within one axis of the P5 key. The only row with `intermediate` missing is T30 (P1/P2, in sample, missing outcome). Fold targeting keys `fold_targeted_evaluated`, `cv_evaluation=False` keys `stacked`, and a three-level `Z` is refused (DataError, X63). The P5 key is broader than the measured cell (finding 6) |
| manifest modules | **Complete** (`test_the_module_list_holds_every_study_specific_import`) |

## Findings

### 1. FIX, before the run: the learned count stays at 20,000, but the record and README must give the right reason and the honest numbers

**The two rules.** The wave-2 plan's shared rule (line 44) is "the **per-arm** predictive rule: the
smallest multiple of 400 replicates with family-wise pass probability >= 0.95, from pilots of
>= 4,000 draws". The arm-pooled wording is wave 1's (`X11-plan.md` line 273). The tool says when
each applies. `replicates_from_pilot` "pools arms of one estimator, which are exchangeable", and
`per_arm_replicates` is for "cells that are different settings", because the pooled model "would
size them for a spread no one of them has". The two levels are different settings. They have
different estimands, rules, clever covariates and efficiency bounds (1.12 against 0.88). So the
per-arm (per-cell) rule is the governing one, and the arm-pooled rule was declared "as well".

**The arm-pooled rule cannot size two arms.** With two arms, `tau_upper` is 2.467 `sigma_P` (the
80% chi-square bound on 1 df). I computed `smallest_replicates(mean, pilot, arms=2)`:

| pilot draws | mean 1.000 | 0.990 | 0.980 | 1.015 |
| --- | --- | --- | --- | --- |
| 4,000 | none (0.900 at 40,000) | none (0.878) | none (0.810) | none (0.849) |
| 8,000 | 10,800 | 16,400 | none (0.934) | 28,400 |

On a 4,000-draw pilot it returns no count even for a perfectly calibrated estimator. That is a
property of the rule, known before any draw. The record's "it cannot reach 0.95 for a mean ratio
near 0.98 or 1.015" understates it. Its 0.907 (learned) and 0.646 (known) at 20,000 come from that
`tau`, not from the cells, and the record must stop presenting them as a "known risk". Two more
reasons it is the wrong model: the levels come from one fit, so their SE-ratio errors are
positively associated. The per-arm product then bounds the joint pass from below, and
`tau` misreads that association as spread.

**The fallback, ruled.** The probe rule (23:15) was written after the learned pilot's reading and
before the probe. It says that a level whose pooled reading "still gives no count up to 40,000" is
declared at the run-time budget. It was fixed before the reading it applies to (the pooled
8,000), which is the project's test. It only raises a count, and it changes no threshold. A larger
count resolves a ratio inside the band more surely and does not let a ratio outside it pass. So
for the learned draw it is a stated condition, not tuning. Three parts of the applied fallback were
never fixed beforehand:
- the budget's number (14,400 core-s);
- the equal split between the two draws;
- the multiple-of-2,000 grid. The project's grid is 400; the largest multiple of 400 inside that
  budget is 21,200.

None moves the learned count in a way that matters (finding 2 settles the split). Lowering the
learned count now to the per-arm rule's 7,200, after the probe read favourably, would be choosing
a rule after the result in the direction of fewer draws (I review, finding 7). **Keep 20,000.**

**Honest predicted pass at 20,000, learned levels** (product over the two levels, SE leg times
coverage band, pilot error counted once):

| predictive reading | 7,200 | 20,000 |
| --- | --- | --- |
| declared per-cell rule, pooled 8,000 (the governing number) | 0.978 | **0.9998** |
| probe alone | 0.982 | 0.9992 |
| first pilot alone, with its pilot error | 0.592 | 0.868 |
| first pilot's readings as known (stress test, no pilot error) | 0.744 | 0.998 |
| `z = 1` SE leg with SD = half the pilot split (0.0223, 2.6 x the model's) | 0.87 | 0.945 |
| arm-pooled model (not a prediction for these cells) | | 0.907 |

The honest figure is 0.9998 under the declared model, which is the one the probe rule names. If
the 2.6 SD split is read as real heterogeneity rather than chance, the floor is about 0.94. At
20,000 the `z = 1` SE leg passes with probability 0.5 at a true ratio of 0.944 and 0.975 at 0.954.
The cell can fail only if its true ratio is below about 0.95, which is under every reading but the
first pilot's. That robustness is what 20,000 buys over 7,200. No other design is called for. A
change of `n` would be chosen for its result. Reporting the cells is already the declared red
route. Nothing may be widened.

Required changes:
- Record "Sizing" and "Deviations": the per-arm rule is the plan's rule. The arm-pooled rule was
  declared beside it but cannot return a count for two arms on a 4,000-draw pilot at any mean, and
  it is withdrawn as a sizing rule on that condition, not on a reading. The learned count is the
  probe-rule fallback, fixed before the pooled reading. Its budget figure, split and 2,000 grid
  were chosen after the readings. Replace "published as a known risk" and the 0.907/0.646 figures
  with the table above.
- README "Sizing": delete "Each gated count is the smallest multiple of 400 ... The rules were
  fixed before the pilot". Say that the learned count is the probe rule's fallback and that the
  per-arm rule alone gives 7,200. Do the same in the `LEARNED_REPLICATES` comment ("the two
  calibration draws at one count" goes).
- Design test: pin the arm-pooled structural result (`smallest_replicates(1.0, 4_000, 2)[0] is
  None`), and replace `test_the_budget_holds_the_run` with a test that 20,000 is at least the
  per-arm count on every reading.

### 2. FIX, before the run: cut `known` calibration to 10,000 draws (open question 1)

**Ruling: cut.** The fallback names the learned levels only, and the record calls its extension
to the known draw "an interpretation". The extension was made after the known reading. Its trigger
there is the arm-pooled rule, which returns no count for two arms on a 4,000-draw pilot at any
mean (finding 1), so the trigger reads nothing about the known cells. The only declared rule that
reads them is the per-cell rule (fixed 22:58): 10,000, with predictive 0.9756 and 0.9999 with the
readings as known. With the learned draw at 20,000 (0.9998) and the ten controls (each above
1 - 3e-11), the calibration family predicts 0.975, and the four positives meet the declared 0.975
per draw. The known readings come from one pilot (1.022 and 1.008, coverage 0.952 and 0.948), and
both sit well inside the band. The cut follows from the condition, and that it saves time is
incidental. It is not a rule chosen after a result.

The record understates the cost: 2,070 core-s is about 35 core-minutes, or about 9 minutes at four
jobs, not 35 minutes. The run falls from 13,626 to 11,556 core-s, about 48 minutes of fitting at
four jobs.

Required edits:
- `learned_rule_intermediate_properties.py`: `KNOWN_REPLICATES = 10_000`, with the comment "the
  per-cell rule on the 4,000-draw pilot (0.976). The arm-pooled rule returns no count for two arms
  on a pilot of this size at any mean, and the fallback names the learned levels only."
- `test_learned_rule_intermediate_design.py`: `test_the_known_count_...` asserts
  `KNOWN_REPLICATES == _smallest(lambda r: draw_pass(KNOWN, r), 0.975) == 10_000`, and
  `TOTAL_SEEDS` becomes 32,400. `test_the_controls_fail_at_the_declared_counts` and the stress
  test already read the module's counts, and both pass at 10,000.
- The seed unions: +42,400 becomes +32,400 in the other X11 design tests and in
  `test_learned_rule_study_harness.py`. The new seeds are a subset of the old, so no seed test can
  newly fail, and `learned_rule_run.py`'s hash does not move. Re-run the X11 design tests.
- README (known row, "Run": 32,400 fits, about 11,600 core-s, about 48 minutes at four jobs), the
  record (cells, total, runtime, open question 1) and the commit message.

### 3. NOTE: the 0.959 SE ratio at `z = 1` is not an estimator defect

The record's diagnosis of the first pilot stands: the mean SE equals the oracle SE to 0.7%, with
no skew, kurtosis or SE-error correlation. Four checks that do not use the pilot rule out the
candidate causes:
- **Positivity.** The 0.045 minimum of `g0 q0` is at `a = 1, z = 0, W1 = -1`, off every positive
  cell's rule. Along each rule the minimum is 0.114 (learned `z = 0`), **0.186 (learned `z = 1`)**,
  0.114 and 0.211 (known), 0.045 (drop_w1 `z = 0`, which treats everyone) and 0.114. The `z = 1`
  learned cell has the mildest weights in the study (at most 5.4), so positivity cannot explain a
  low ratio there.
- **`q` estimation and the `1{Z = z}/q` variance.** The known cells use the same `q`, clever
  covariate and variance, and they read 1.022 and 1.008. At n = 100,000 the reported SE matches
  the bound to 0.3% at `z = 1` (learned) and 0.1% (known).
- **The rule.** Fold rules disagree with the optimal rule on 8.4% (`z = 0`) and 8.5% (`z = 1`) of
  the population, with regrets of 0.11 and 0.13 SE. Nothing makes `z = 1` harder to learn.
- **A known shortfall of the method.** Learned-rule cells read below the known-rule cells (pooled
  0.9815 and 0.9805 against 1.022 and 1.008). This is the between-fold covariance that T39's
  limits text describes (relative order 1/n), and it fits the -0.07 correlation between the
  estimate and the data-adaptive truth. Committed plug-in learned-rule cells at n = 2,000 read
  0.969 to 0.999.

The pooled `z = 1` reading agrees with `z = 0` (0.9805 against 0.9815). A 2.64 SD split between
two pilots is a 0.8% event for one cell, or about 1.7% for the larger of two. The probe was
declared before it ran, and pooling a probe triggered by a low reading biases the pooled value
down, not up. So the record's reading ("the first pilot's low draw") is the best one.

### 4. FIX, before the run: keep the pilot rows and diagnose the probe as the first pilot was

The counts, the 2.6 SD split and the probe ruling all rest on rows that the record does not
locate. I could not find them. Required:
- Record: name the directory and the sha256 of each pilot and probe parquet, and the hash of the
  law module each was run with. The law was uncommitted until b2d7b977, so the record must state
  that its bytes did not change between the pilot and the probe.
- Read the probe rows the way "Probe rule" read the first pilot: mean SE against mean oracle, SD
  of the estimate and of the truth, their correlation, skew, kurtosis, and the correlation of SE
  with |error|. Add a bootstrap SD of the `z = 1` SE ratio in each pilot. If that SD exceeds
  `C_FIT / sqrt(2 x 4,000)` = 0.0120 by more than 10%, report the per-arm pass at 20,000 with the
  bootstrap constant. No count changes on that reading (finding 1 already keeps the larger count).
- If the rows are lost, say so. The counts then rest on the pinned readings, and no third pilot is
  drawn.

### 5. FIX, before the run: give the known cells the `term_dropped_control`

The plan's shared rule (line 47) asks each calibration claim for "a deliberately invalid inference
control that must fail". The known P5 row is a calibration claim of its own, and `1{Z = z}/q` is
exactly what the CDE path adds to T19's regime path. The harness already computes
`dropped_std_error` for known fits (`curve_variances` runs for every fit), so the control costs no
fit. Its population SE ratios are 0.607 (`z = 0`) and 0.774 (`z = 1`), so it falls below 0.93 with
certainty at any declared count.

Required: add `known_z0__term_dropped_control` and `known_z1__term_dropped_control` to
`PROPERTY_CELLS`, to `draw_cells` and to `draw_rows` for the known draw (one condition). Add the
known term-dropped reading from the pilot rows to `PILOT_CONTROLS`, and check
`control_pass >= 0.999` at 10,000. Add the cells to the known row's registration condition, and
update the cell-count and lost-fit tests: the property cells go from 18 to 20, and a known fit now
costs four cells per level. If the declarer declines, the record must say why the derived controls
alone stand for the known claim.

### 6. FIX, before the run: the support-row text must say what the P5 key covers

The P5 key does not tell a value from a contrast or a static regime from a dynamic one. A
fold-evaluated CDE fit of `Static(1.0)` keys `{"P5"}`. So does a fit of `Rule(1{W1 > 0})` with
`Static(1.0)` and their contrast `ate_regime[always 1.0 vs r]` (probed). Once registered, the
known row covers static CDE values, contrasts between regimes, and every deterministic rule. The
study measures one dynamic rule's value. This follows T19's precedent, where one dynamic-rule cell
backs P5, so the row is acceptable, but the declared text is wrong in two places:
- The `SUPPORT_ROWS` comment and the README list only what neither row covers. Add that the known
  row's key also covers static regimes, contrasts between known regimes, and any deterministic
  rule with a binary intermediate, none of them measured.
- "No row covers ... a non-binary intermediate": a non-binary `Z` is refused at fit (DataError,
  X63), so say "refused" in the record and the comment.

These are hashed-module comments, so the edits are free now.

### 7. FIX, before the run: hashed-text corrections

- `CONFIGURATION["variance"]` says "of the stored curve". Use the I-review wording now in
  `learned_rule_optimal_value.py`: "of the raw fold curves, uncentred within each fold (JCI App
  B)". At n = 2,000 and V = 10 the folds are equal, so nothing numerical changes.
- `provenance-revisions.md`: add the full stop before "X11 PR J adds". Update the ledger row's
  `current` hash if `learned_rule_run.py` changes (it does not under findings 1, 2 and 5).
- The record's drop_w1 SE figure is 3.26 by `quad`, and 3.27 comes from the trapezoid bound.
  Either is fine, but quote the one the design test pins.

### 8. FIX, before registration (record and README now): do not quote the pilots on the page

The record and README say "quote both [0.959 and 1.003] beside the published ratio". The page may
quote only numbers in the artifacts (`claims.py`, I review finding 1), and pilots are not
artifacts. Replace the item with this: quote the published SE ratio of each learned level with its
99% interval. The design record, not the page, carries the pilot readings and the split.

### 9. NOTE: a `scipy` inverse-beta failure, and what to check in L7

`beta.ppf(0.005, 20201, 1000)` returns 0.8749 in scipy 1.18.1, where the true value is about 0.9491
(`betainc` of the result is 0.0). This is why the design test's `draw_pass` is not monotone (0.9998
at 20,000, 0.9959 at 21,200; known with readings as known: 0.9999 and 0.9833). The verdicts'
`clopper_pearson` uses the same call. At the counts a run can produce, I found no bad bound at
scipy 1.18.1: R from 19,800 to 20,000, 1,188 to 1,200, and all hits at 10,000 and 20,000. L7 pins
scipy 1.18.0. Before the run, repeat the scan in L7 at the declared counts, including 9,900 to
10,000 for the known draw, and record it. It takes seconds:
`betainc(h, R - h + 1, betaincinv(h, R - h + 1, 0.005))` should be 0.005 for every `h`.

### 10. NOTE: the remaining counts are right

- Primary 1,200: 0.957 on the pilot (bias legs times 0.90 floors at both levels) and 0.999 pooled.
  The SE sanity band (0.80, 1.20) cannot fail at these readings.
- Necessity 1,200: 0.99999. Displacements 3.04 and 1.16 against 0.5. Discrimination at
  `|delta| - 0.25 - 2.576/sqrt(1,200)` of 3.58 and 0.90 own-SDs.
- No double counting. `per_arm_pass` and `_predicted` add pilot error once and run error once,
  and the stress test drops pilot error. The per-draw target of 0.975 leaves the four positives at
  0.95 or above. The controls multiply it by a factor that differs from 1 by under 1e-10.
- The probe rule is legitimate. It was fixed before the probe, after a low reading, and pooling
  after a low reading cannot bias a count downward.

### 11. NOTE: support rows and their conditions

The learned P11 row's condition names the primary bias, floor and SE sanity at both levels, all
four learned calibration verdicts and the necessity verdict. The known P5 row names its
calibration verdicts. With finding 5 it also names the two term-dropped cells. The red route is
declared, and both keys match no existing row (table above). At registration, build both with
`point_row(..., missing=("intermediate",), splitting=("fold_evaluated",))` and test a declared
fit's key against each. Neither row can see the learner, the law or `n`, so the limits text
carries them.

### 12. NOTE: law and quadrature

The trapezoid's O(h) error sits at the rule kink. For a learned rule the blip is near 0 there, so
the error is negligible. For the known rule at `z = 1` it is 1.5e-5 in value. The bound offsets
(4e-5) only scale the noise control. The truth's SD across draws (0.0024) is close to my
single-fold value SD (0.0027 at `z = 1`), as the overlap of the training sets implies.

### 13. NOTE: the controls fail for the right reason

- `term_dropped_control`: same estimate, SE of `1{A = d}/g (Y - Qbar*) + ...` without
  `1{Z = z}/q`. The population SE ratio is 0.600 and 0.748. Multiplied by each positive's ratio
  that predicts 0.587 and 0.717, and the pilot reads 0.579 and 0.712. So it fails because the
  factor is missing, not by chance.
- x0.80 (0.767 to 0.818) and noise (0.694 to 0.721) fall below 0.93, and their coverages
  (0.83 to 0.89) fall below 0.92. `control_pass` is above 1 - 3e-11 for each at its count.
- Untargeted plug-in (necessity): the drop_w1 limit's confounding bias (3.26 and -1.17 SE by
  quadrature) shows as +3.91 and -1.22 own-SDs. Targeting removes it (+0.036 and +0.025). The
  learned and known cells' own plug-ins are centred (correct outcome model), so the drop_w1 pair is
  the only cell where this control can fail, as the record says.

### 14. NOTE: the exactness gate leaves no artifact

The gate stops the run on a mismatch, so a completed run proves it held, but no column records the
gap. Optional, before the run: add `variance_relative_gap` to `HARNESS_COLUMNS` so the page can
quote its maximum. If not, the registration text should say only that "the run would have stopped
on a gap above 1e-8".

### 15. NOTE: runtime and the run

On pilot timings (shared cores, Python 3.13.17, numpy 2.5.4), the run as declared is 13,626
core-s, about 57 minutes at four jobs. With finding 2 it is 11,556 core-s, about 48 minutes. Add
the summary bootstraps over the 20,000- and 10,000-row cells, and allow 60 to 70 minutes. The
record's run line omits the run form. A declared run refuses unless the tree is clean, `HEAD`
equals its upstream (push the fixes first), `cleverly` imports from the tree's `src`, every thread
variable is 1, and the runtime is L7 (Python 3.13.7, numpy 2.4.6, scipy 1.18.0, …). There was no
`/opt/l7` on this host. Use the I review's form:

```bash
export PYTHONPATH=$PWD/src:$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
    VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
<L7 python> -u -m tests.canonical.learned_rule_intermediate.regenerate \
    --replicates 4 --jobs 2 --allow-failures --output /tmp/j-smoke --property-harness-check 3
mkdir /tmp/j-out   # empty, outside the repository
<L7 python> -u -m tests.canonical.learned_rule_intermediate.regenerate --jobs 4 --output /tmp/j-out
```

Run on a quiet machine (load was 5 on 4 cores during this review), and keep the checkpoints until
the PR merges.

## Limits text registration must carry

1. The fold-evaluated CV-TMLE of the plug-in learned rule at `A` with a binary intermediate held at
   each level (`intermediate=`), measured on one law at n = 2,000: binary treatment and outcome,
   ten equal folds, pooled targeting, `repeats=1`, no weights, clusters, strata, fold targeting,
   stacked report or contrasts. The outcome, treatment and intermediate models are correctly
   specified parametric logistic models, fitted in every cell. A flexible learner, another law or
   another `n` rests on the theory alone.
2. Each level's interval targets the value of that level's own fold rules,
   `V^-1 sum_v E0 Qbar0(d^z_nv(W), z, W)`. That is neither the value of the optimal rule at that
   level nor the jointly optimal pair. The rules at the two levels differ on 30% of the
   population.
3. Positivity: the smallest `g0 q0` on the support is 0.045, and along the learned rules it is 0.11
   (`z = 0`) and 0.19 (`z = 1`). A law with `q0(z | a, W)` nearer 0 is not measured.
4. Quote each learned level's published SE ratio and coverage with their intervals. Plug-in
   learned rules read slightly below 1 at n = 2,000 (between-fold covariance, T39). Do not quote
   pilot readings on the page.
5. `term_dropped_control` shows that the instrument resolves a variance missing `1{Z = z}/q`
   (population SE ratio 0.60 and 0.75), on the learned cells and, with finding 5, on the known
   cells. `targeting_necessity` shows that targeting removes the plug-in's bias when the outcome
   model omits a confounder of `A`, `Z` and `Y`. Its limit rules are constant (treat all at
   `z = 0`, none at `z = 1`), so it tests a gross misspecification, not a subtle one.
6. The known row (P5) is measured at one known rule, `1{W1 > 0}`, and only for its value. Its key
   also covers static regimes, contrasts between known regimes and any deterministic rule with a
   binary intermediate on the fold-evaluated path, and none of those is measured. It is the
   measured path that W-j1 reduces the learned fit to. T30 (in sample, missing outcome) is a
   different configuration.
7. A rule learner with `intermediate=` is refused (j2), and so are a non-binary intermediate (X63),
   strata under `cv_evaluation=True` (X28), the omitted-variable bound (n2) and the level placebo
   of `refute`. Weights, clusters, fold targeting, repeats, the stacked and in-sample reports,
   three or more arms and known `g` stay experimental.
8. No comparator exists. No package fits a learned rule with an intermediate held fixed.

## Plan items

- Before the run: findings 1, 2, 4, 5, 6, 7 and 8 (record, README, two study modules, the design
  and harness tests and the seed unions), finding 9's L7 scan, and the L7 smoke. No law,
  threshold, seed rule or learned count changes. The known count falls to 10,000, and the known
  cells gain a control.
- At registration: findings 6, 8, 11 and 14, and the limits text.
- Run: finding 15.
