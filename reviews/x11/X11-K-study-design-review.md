# X11 PR K study design review: `learned-regimen-ltmle`

Reviewed: `X11-K-study-design.md` (sizing rules, the first pilot, the redesign and probe pilots,
the declaration and open questions 1 to 4) against `X11-wave2-plan.md` rev 2.1 section 8,
`X11-K-impl-notes.md`, `X11-K-impl-review.md` (note 8, the truth template), the pilot script
`scripts/X11-K-calibration-pilot.py`, and the J and I study design reviews as precedent. Code:
worktree `/home/user/x11-pr-k`, branch `x11-pr-k` at `c826dfd6` (declaration) on `1576e633` /
`e06b6e25` / `31f67225`, stacked on K0 `e6e2c8e6`:
- `tests/studies/_learned_regimen_law.py`, `learned_regimen_ltmle.py`, `learned_regimen_ltmle_properties.py`;
- `tests/canonical/learned_regimen_ltmle/` (README, `regenerate.py`);
- the `declared_sample_seeds()` edit in `tests/canonical/learned_rule_run.py` and its ledger row;
- `test_learned_regimen_ltmle_design.py`, `test_learned_regimen_ltmle_harness.py` and the seed
  unions in the seven other X11 design tests and `test_learned_rule_study_harness.py`.

Rules: `CLAUDE.md`, `method-benchmarking.md` (property failures, a truth that varies by
replication, registration, red cells), `mtp_study_tools.py`. Reviewer: Opus, 2026-11-02.

No declared study was run, and the repository is unchanged (`git status` clean). I ran these
checks, with one thread per library, and deleted the scratch files afterwards:
- **Pilot rows re-read.** All five sha256 values match the record. I recomputed every reading
  in the record: SE ratio, coverage, std bias, oracle/sd, the halves, untargeted bias and
  displacement, and the paired fold-locality reading. I added a 300-resample bootstrap SD of
  the ratio, skew, kurtosis, corr(SE, |error|), corr(error, truth) and SE/oracle.
- **Independent quadrature.** Nested `scipy.integrate.quad` with the rule kinks as breakpoints,
  sharing no code with the law module. It gives the optimal value, the bound, both treated
  shares, the margins and the four static values. A second independent Simpson grid
  (20,001 × 801) gives the `drop_w1`, `squared_w1` and main-terms limits, and the limit of the
  estimator's own node-1 plug-in for each learner.
- **Monte Carlo of three fitted fold pairs** (declared, `squared_w1`, `drop_w1`), 2,000,000 units
  each, applying the refit scikit-learn models directly against `rule_value(grid_pair(...))`.
- **Three declared fits at n = 100,000**: reported SE·√n against the oracle at the fit's rules.
- **One fit's follower sets**: which `(A1, A2)` strata the estimator's node-1 and node-2
  regressions are fitted on.
- **Timing**: 8 declared fits with the harness at n = 2,000, single-threaded, host load about 4.
- **Seeds**: K's own seeds against J's branch union (J has now run, at `06c0c721`), the pilot
  labels of both studies, both smoke records, and the record-seed rule re-applied under the
  changes below.
- **Support key**: G47 against fits with node bounds, `ratio_trim`, `stopping="sample_size"`,
  `n_folds=3` and an uncensored panel; and `"G47"` across every local and remote branch.
- **Clopper–Pearson scan** (`betainc` of `beta.ppf`) at R from 0.99·R0 to R0, for R0 = 1,200,
  2,400, 4,000 and 9,200, scipy 1.18.1.
- The study's design and harness tests: 45 passed (`-n 2`, 40 s).

## Verdict: APPROVE WITH CHANGES

Nothing blocks the run once the changes below are made. The law, the truths, the quadrature,
the harness, both gates, the controls, the seeds and the support key are correct. Every number
I could check independently agrees. Three changes are needed before the run.

- **Calibration: raise to 9,200 (finding 1).** The per-cell rule's own count is a legitimate
  stated condition. The only thing that set it aside was a time cap measured on a host loaded
  at twice its cores, and the run host is idle. At 4,000 the cell is red with probability 0.28
  under the declared model, for a reason that is already known. The project rules do not allow
  that.
- **`targeting_necessity` moves to `squared_w1` (finding 4), and the declared learners get an
  untargeted label (finding 5).** This removes the weak-margin learner from the study and
  measures the plug-in bias on the path users run.
- **The declared learners are not correct models of the estimator's outcome regressions
  (finding 2).** The text says they are. Under a learned rule the estimator fits each node's
  regression on the followers pooled over the `(A1, A2)` strata, with no treatment column. The
  coverage claim therefore rests on the correct treatment and censoring models, which hold. The
  text and the limits must say so.

The 0.9695 SE ratio shows no estimator or variance defect (finding 3).

## What I checked and found correct

| item | judgement |
| --- | --- |
| pilot rows | **Present and intact.** All five sha256 match. Every reading in the record reproduces to its last digit: declared 0.9745 / 0.9407 / +0.0148, probe 0.9646 / 0.9433 / −0.0054, pooled 0.969535 / 0.942 / +0.00467, `validation_rows` +4.288 own-SD / 0.0100, `drop_w1` 0.8400 / 0.8980, `squared_w1` 0.9953 / 0.9455 / control 0.8833. No error, no solver warning, and `rows_checked = 2000` on all 20,000 rows |
| optimal value and bound | **Correct.** Independent `quad`: 0.5579137 and 0.894922, against the pinned 0.557923 and 0.894934. The gaps (9e-6 and 1.2e-5) are the 1,001-point trapezoid's O(h) error at the node-1 kink, about 0.05% of an SE. They only scale the noise control |
| shares, thresholds, statics | **Correct.** Treated shares 0.3602 and 0.3410. The node-1 crossings are at `W1` = 0.2343 (`W2` = 0) and 0.3250 (`W2` = 1). Statics are 0.4371, 0.4586, 0.4600 and 0.2635, and the node-2 thresholds 0.0833 and 0.5833 |
| margin diagnostic | **Correct.** Node 2: 0.05597. Node 1: 0.0405 (pinned 0.0400, which is grid resolution). The node-1 gap crosses zero with slope about 0.23 per unit of `W1`, so there is a margin. The diagnostic is disclosed and is not a gate, as the plan asks |
| misspecified limits | **Correct.** `drop_w1`: plug-in 0.529050, value 0.469485, bias 0.059565 (2.648 SEs), treats everyone, near share 0 (pinned 0.529063, 0.469496, 2.65). `squared_w1`: value 0.504621, bias 2.172 SEs, treated 0.4964, near 0.0776. Main terms: value 0.557837 and bias −0.094 SE, which confirms why it was not chosen. See finding 7 for which plug-in these numbers describe |
| quadrature over `L2` and fold-pair truths | **Correct.** Monte Carlo of fitted fold pairs (2e6 units, MCSE about 1.8e-4): declared 0.553785 against 0.554024; `squared_w1` 0.495527 against 0.495671; `drop_w1` 0.467982 against 0.467879. All are within 1.5 MCSE. This checks `grid_pair`'s coefficient extraction (`L2` is column 2) and the sign logic of `_inner` independently of the grid test |
| oracle formula | **Correct.** The three-term `Var D*` (with `L2` independent of `C1` given `A1, W`) matches my independent `quad` of the same EIF to 1.2e-5 |
| positivity | **Adequate.** `g1` lies in [0.250, 0.690] and `c1` in [0.900, 0.943]. The product of the four factors exceeds 0.05 at the 0.1% `L2` quantiles (pinned). No cell's rule enters a corner below that |
| harness, rule L4 | **Correct and read by code.** `refit_fold` is a pure scikit-learn backward Q-learning that matches the production stratification (node 2 per `(a1, a2)` on `complete` rows; node 1 per branch on `observed` rows at the branch rule; clip; tie to 0). It is compared on every row in every fold, and `HarnessMismatch` stops the run |
| exactness gate | **Correct and read by code** (finding 8) |
| controls | **Each fails for the right reason** (finding 9) |
| `fold_locality` pairing | **Correct.** Both arms use one frame and one fold seed (`draw_rows`). The control's truth is the value of its own validation-learned pairs (mean 0.5151). It fails by optimism, not by SE (ratio 0.994) |
| `PROPERTY_RULES` | **Complete.** The calibration rule (no efficiency band), `COVERAGE_RULE` with S2 floor and ceiling, and both necessity rules. `test_the_declared_gates_are_read` and the coverage-verdict mutation test pass |
| record seeds and own seeds | **Correct** (finding 10). The first valid candidate is still 20271431 after J's union and the changes below |
| ledger row | **Correct.** `sha256sum tests/canonical/learned_rule_run.py` is `39a9b221…69d4c5`, the row's `current`. The base was `0b444e9a…`. Only the docstring and the union changed |
| support key | **Matches no row** (finding 11) |
| manifest modules | **Complete** (`test_the_module_list_holds_every_study_specific_import`) |
| Clopper–Pearson at the counts | **Clean in scipy 1.18.1** at every count from 0.99·R to R for R = 1,200, 2,400, 4,000 and 9,200 (the J review's `betaincinv` failure does not arise) |

## Findings

### 1. FIX, before the run: declare `interval_calibration` at 9,200 draws, as a recorded exception to the budget fallback

**Ruling: raise to 9,200. It is a legitimate stated condition, not tuning.**

- The count is the per-cell rule's own count. That rule was fixed at 03:12, before any pilot,
  and both the first pilot and the pooled 8,000 draws give 9,200 under it. Nothing is chosen
  after a result. No run row exists, the run draws fresh seeds, and no threshold, margin, cell
  or law changes.
- The budget clause is an operational cap. It is not a scientific quantity. Its input was the
  "pilot's timings", measured with 4 jobs on 4 cores at load about 8. The fits therefore shared
  each core with about one other process, and the 1.589 s per fit is about twice the
  uncontended cost. I measured 0.84 s per fit (fit and harness) at load 4, and the record's
  prototype measured 0.75 s. Read on the host that runs the study, the cap admits 9,200: 75 min
  × 4 jobs / 17,600 fits (the total after findings 4 and 5) is 1.02 s per fit, above both
  measurements.
- More draws do not make the claim easier to pass falsely. At 9,200 a true ratio below 0.93
  passes with probability below 0.005, as at any count. What the count changes is whether a
  calibrated estimator can show it. At 4,000 the cell passes with probability 0.5 only at a
  true ratio of 0.961. At 9,200 that point is 0.950. The pooled reading is 0.9695 with a pilot
  SD of 0.0085.
- "Adding replications to cross a bound" (`method-benchmarking.md`, red cells) means topping up
  after a reading of the run. That does not happen here. Declaring a cell that is red with
  probability 0.28 under its own model, when the rule's count is feasible, would produce a red
  cell whose diagnosis is known in advance: too few draws. The project rules do not allow that.
- The counter-argument is that the record knew of the load when it wrote "on the pooled
  timings" at 04:35. That is true, and it is why this is an exception that must be written
  down, not a silent re-reading. It is legitimate because the cap's input was mismeasured
  relative to the run host, and the decision does not depend on any reading the cap was meant
  to bound. This matches the J review's direction test (finding 1 there): a fallback may raise
  a count. Lowering one after a favourable reading is what is refused.

**Honest predicted pass of the calibration positive** (SE-ratio leg times the coverage leg; the
controls multiply by a factor within 1e-9 of 1):

| predictive reading | 4,000 | 9,200 |
| --- | --- | --- |
| declared per-cell model, pooled 8,000, pilot error once (**governing**) | **0.720** | **0.952** |
| pooled readings taken as known (stress test) | 0.767 | 0.993 |
| pooled, with the pilot's bootstrap SD (0.0107 at 4,000, against the model's 0.0120) | 0.820 | 0.981 |
| first pilot alone | 0.768 | 0.953 |
| probe alone (0.9646, the low reading) | 0.584 | 0.841 |

Joint predicted pass of G47's whole condition, as a product over the families: about 0.69 at
4,000 and about 0.92 at 9,200. The terms are primary 0.992, calibration, coverage 0.972, and the
paired families above 0.9999.

Required changes:
- `learned_regimen_ltmle_properties.py`: `CALIBRATION_REPLICATES = 9_200`. Comment: "the
  per-cell rule on the pooled 8,000 pilot draws (0.952). The probe rule's budget fallback,
  measured on a host at load 8, gave 4,000; the run host's timing admits 9,200 within the same
  75-minute budget (design review, finding 1)."
- A **runner timing condition**, written in the record now, before anything is timed. On the
  run host and runtime, the L7 smoke's `--property-harness-check` (finding 12) prints its wall
  time. If its mean core-seconds per fit, times the declared total (17,600 fits after findings
  4 and 5), over 4 jobs is at most 75 minutes, that is at most about 1.02 s per fit, the count
  stays 9,200. Otherwise it is the largest multiple of 400 that fits, published as a known risk
  with its predicted pass. Record the measured timing in the record before the declared run.
- Design test: replace `test_the_calibration_count_is_the_remaining_budget` with a test that
  `CALIBRATION_REPLICATES == _smallest(lambda r: calibration_pass(r, POOLED, POOLED_DRAWS)) ==
  9_200` and `calibration_pass(9_200, POOLED, POOLED_DRAWS) ≈ 0.952`. Keep the 4,000 figure
  (0.720) as a pinned statement of what the fallback would have given. Update `TOTAL_SEEDS`
  and the `_fits()` total.
- Record: a section "Exception to the probe rule's budget fallback" with this reasoning and the
  table. The cells table, the cost, open question 1 and pilot-driven choice 3 change to match.
  README "Sizing" and "Run" change too, as does the `+10,000` in
  `test_learned_rule_study_harness.py` and the commit message.

### 2. FIX, before the run: the declared learners are not correct models of the estimator's outcome regressions

`outcome_design` gives a rule node no treatment column. The outcome sequence is fitted on
`covariate_history`, `[W1, W2]` at node 1 and `[W1, W2, L2]` at node 2, on the rows that follow
the stitched rule pair. I fitted one panel. The node-2 regression's 580 followers hold both
levels of `A1` and both of `A2`, and the node-1 regression's 1,127 followers hold both levels of
`A1`. Among followers, `a1 = d1(W)` and `a2 = d2(H2)`. The true regression is therefore the
four stratum logits glued at the learned thresholds. Across the node-1 boundary the
`a1 (0.3 + 1.2 W1)` term jumps by about 0.58 on the logit scale. A main-terms logistic on
`(W1, W2, L2)` cannot represent that jump, and the cubic cannot represent the carried value's
jump at node 1.

So "Node 2: `LogisticRegression` per stratum on `(W1, W2, L2)`, a correct model" holds for the
Q-learning that learns the rules, not for the estimator. The Q-learning is fitted per stratum,
and L4 pins it. The estimator's regressions are misspecified. With a parametric learner they
must be, because the strata depend on the learned thresholds.

This blocks nothing:
- The treatment and censoring models are correct (`g2` and `c1` have their `A1` block), so the
  estimate is consistent through `g`. By Cor 3 the curve without `D_g` is conservative.
- **How large it is.** At n = 100,000, the reported SE·√n over the oracle at the fit's rules
  reads 1.0185, 1.0073 and 1.0005 (3 fits), against 1.0174 at n = 2,000. The asymptotic SE
  ratio therefore lies between 1.00 and about 1.02, inside the calibration band. The band
  remains a valid claim for this cell, but it is the claim for g correct and Q approximate,
  not for both correct.
- The limit of the estimator's own node-1 plug-in under the cubic is 0.012 SE from the value of
  its rule. That is my Simpson projection with the true node-2 value carried. The declared
  plug-in's +0.85 own-SD bias at n = 2,000 is therefore a finite-sample effect, not a
  limit bias (finding 5).

Required changes (hashed text, so free now): in the law module docstring ("The learners"), the
study docstring, `CONFIGURATION["learners"]` and `"law"`, the README "learners" row and "What
registration must state", and the record, say this: the node-2 learner is a correct model of
each stratum in the Q-learning that learns the rules. The estimator's own outcome regressions
pool the followers' strata with no treatment column, so the main-terms logistic and the cubic
are approximations there. The treatment and censoring models are correct, and coverage rests on
them (Cor 3, conservative). Replace "correct node-2 ... models" in the README's registration
bullet with that wording.

### 3. NOTE: the 0.9695 SE ratio is a finite-sample cross-fold excess, not an estimator or variance defect

| candidate cause | check | result |
| --- | --- | --- |
| the variance estimator | mean SE / mean oracle | **1.0174** (pooled). The reported SE slightly exceeds the fixed-rule efficient SD, as expected from finding 2. The deficit is in the error's spread: oracle/sd = **0.953** |
| the `n/(n−1)` factor | arithmetic | It raises the SE by a factor of 1.00025. It cannot cause a 3% shortfall, and it acts in the other direction |
| estimated `g` without `D_g` | Cor 3 | Omitting `D_g` makes the curve conservative (a larger SE) when `g` is a correct parametric MLE. It cannot cause a shortfall |
| a missing curve term | n = 100,000 | SE·√n/oracle·√n reads 1.000 to 1.019. A dropped `H1` or `H2` term would read far below 1 |
| heavy tails, SE–error coupling | pilot rows | Skew −0.07 and +0.02, excess kurtosis −0.03 and −0.11, corr(SE, \|e\|) −0.04 and −0.05, mean SE equal to RMS SE |
| pilot noise | halves and bootstrap | Halves read 0.981 and 0.968, then 0.953 and 0.976. The pilot-to-probe split is 0.0099, or 0.65 SD. The bootstrap SD is 0.0107 against the model's 0.0120, so the model is slightly conservative |
| between-fold rule variation (T39) | asymptotic bracket | Any RAL estimator has variance at least the bound, and here SE_∞ ≤ 1.02 × bound. So the asymptotic SE/SD lies in [1.00, about 1.02]. At n = 2,000, SD/oracle = 1.049, so at least about 3% of excess spread is finite-sample. It matches T39's mechanism: each fold's rule is fitted on the others' validation rows. corr(error, truth) is −0.067 and −0.045, as in J (−0.07). T39's plug-in and learner cells read 0.95 to 0.99 at n = 2,000 |

Two learned nodes, and a cubic with 7 effective terms per branch learned on about 450 rows per
arm and level, make the rule noisier than a single point-treatment rule. A slightly larger
deficit than J's 0.98 is expected. Do not quote the pilot on the page (J finding 8). The page
quotes the published ratio with its 99% interval and names the mechanism.

### 4. FIX, before the run: move `targeting_necessity` to `squared_w1` (open question 2: yes)

The `conservative_coverage` redesign is a legitimate stated condition. The plan's law clause
("a margin at each boundary") was fixed before any pilot. The record checked it only at the
declared learner's limit, so the `drop_w1` cell broke a design condition: a test or design bug
that makes the cell measure the wrong thing, the route `method-benchmarking.md` allows. The
replacement was chosen by quadrature before any draw of it, on plug-in bias and margin, not on
coverage. Its count rule and its no-second-redesign stop were fixed before the redesign pilot.
I verified the candidate table independently.

The same argument applies to `targeting_necessity`. The `drop_w1` limit treats everyone with an
arm gap of 0.015 to 0.027 everywhere, so the margin condition fails on the whole support. Its
fold rules flip (truth SD 0.018, five times the declared cell's), its SE ratio is 0.84, and its
coverage is 0.898. A registration condition should not rest on a cell the plan's law excludes,
even through bias legs alone. `squared_w1` has a margin (near share 0.078, crossing with a
nonzero slope) and a larger untargeted bias. On the redesign pilot the positive reads −0.024,
the control +2.571 own-SD and the displacement +2.646. The predicted pass at 1,200 is 0.999998.
The change cannot help a verdict, because both learners pass above 0.999. It removes a
non-regular cell.

Required changes:
- `NECESSITY_LABEL = "squared_w1"` with its own draws (label `squared_w1` under family
  `targeting_necessity`), 1,200 draws. `PROPERTY_CELLS`, `FAMILY_LEARNERS`, `DECLARED_SUFFIXES`
  and the docstrings follow.
- Design test: `PILOT_NECESSITY` takes the redesign pilot's readings (positive −0.0240, control
  +2.571, displacement +2.646; recompute them to six digits from `redesign/squared_w1.parquet`),
  and the count test reads them. Keep the `drop_w1` limit tests as the pinned reason for both
  moves.
- Seeds: I re-applied the record-seed rule with this label (and findings 1 and 5) against every
  X11 union, J's included, and the five pilot labels of K and J. 20271421 still clashes (4
  seeds) and **20271431 is still the first clean candidate**. No suffix arises, and the smoke
  record meets nothing. Pin the new counts.
- Record: pilot-driven choice 2 changes to "targeting_necessity moved to `squared_w1` for the
  plan's margin condition (design review)". README: drop the `drop_w1` row and its
  registration bullet, and keep the reason in the record.

### 5. FIX, before the run: add the untargeted plug-in on the declared learners (open question 4: yes)

The declared learners' plug-in is biased at n = 2,000. The first pilot reads +0.848 own-SD and
the probe +0.831, with displacement +0.766 and +0.764. By finding 2 the limit of this bias is
about 0. This is the bias a user of the default path meets, and its mechanism (optimism of a
plug-in maximised over the same fitted regressions, plus the approximate follower regressions)
differs from the confounding bias of `squared_w1`. The plan lists "the untargeted plug-in
(bias)" without naming a cell. Measuring it on the cell users run is the stronger evidence. It
is also what lets the limits say that targeting is load-bearing for the declared learners at
this n. The predicted pass at 1,200 is 0.9999995.

Required: a second `targeting_necessity` label, `two_node`, with arms `targeted` and
`untargeted`, under the same `Necessity` declaration (S12 minimum over the two labels). Give it
**its own 1,200 draws**. The study draws every family from its own seeds, and reading it off the
calibration fits would make one fit write two families' cells. That would enlarge `cells_of` and
couple the two verdicts. The cost, 1,200 fits (about 4 minutes at 4 jobs), is inside finding 1's
budget. Pin its pilot reading from the pooled declared rows. Add it to G47's condition and to the
seed totals. Its limits text must say that the bias it resolves is a finite-sample bias at
n = 2,000 whose limit is about 0, not a confounding bias.

### 6. NOTE: honest counts after findings 1, 4 and 5

| part | draws | fits | predicted pass |
| --- | --- | --- | --- |
| primary `two_node` | 1,200 | 1,200 | 0.992 (the SE sanity leg cannot fail at 0.97) |
| `interval_calibration` | 9,200 | 9,200 | 0.952 |
| `conservative_coverage` `squared_w1` | 2,400 | 2,400 | 0.972 |
| `targeting_necessity` `squared_w1`, `two_node` | 1,200 + 1,200 | 2,400 | above 0.99999 each |
| `fold_locality` `two_node` | 1,200 | 2,400 | above 0.9999 |
| total | 16,400 seeds | 17,600 | |

### 7. FIX, before the run: name the plug-in that the limit numbers describe

`node1_limit`'s `plug_in` is the Q-learning's branch plug-in (each arm's projection, evaluated
at the chosen arm). The study's untargeted control is a different quantity: the mean of the
estimator's node-1 initial values (`untargeted_estimate`), one regression over the followers of
the stitched rule. For `drop_w1` they agree, because the limit treats everyone: 2.648 SE both
ways. For `squared_w1` the estimator's plug-in limit is 0.551979, a bias of 0.04736 (2.23 SE),
against the branch plug-in's 2.17. Required: in the law docstring, the `node1_limit` docstring,
the study docstring and the README, call 2.17 "the Q-learning plug-in's limit bias". Either add
the estimator's plug-in limit (2.23) or say that the untargeted control reads a different
regression whose bias is measured, not pinned. No count changes.

### 8. NOTE: the gates are read by code

- **Rule L4.** `harness` raises `HarnessMismatch` (a `RuntimeError` subclass) on any row of any
  fold. `recordable()` records only a listed class or a plain `ValueError`/`RuntimeError` raised
  inside a listed library, so the mismatch stops the run and the 1% failure bound cannot absorb
  it. `measured` raises a plain `RuntimeError` from a `tests` module on a non-finite estimate or
  SE, which is not recordable either. It also raises `HarnessMismatch` on a wrong parameter or a
  missing `learned` kind. Every primary and property fit goes through `measured`.
- **Exactness.** `curve_variance` rebuilds `sum (Z − ψ̂)² / (n(n−1))` from the stored node steps,
  and `harness` raises beyond 1e-8 relative. It checks assembly (centring, factor, scale), not
  the nuisances. The n = 100,000 fits in finding 3 are the independent check of substance. The
  in-test mutation (variance moved by 1e-6) is refused.
- `rule_rows_checked` is set to `n` unconditionally because any mismatch has already raised.
  This is the RM30 convention. Solver warnings are counted and read by no gate, as rule L4
  states.
- Optional (J finding 14): add a `variance_relative_gap` harness column so the page can quote
  the maximum gap. If not added, the page says only "the run would have stopped on a gap above
  1e-8".

### 9. NOTE: the controls fail for the right reason

| control | reading | why it fails |
| --- | --- | --- |
| `validation_rows` (fold locality) | +4.29 own-SD, coverage 0.010, SE ratio 0.994, displacement +4.24 | Optimism: each fold's rules are learned on the rows that then evaluate them. The control's own truth is lower (0.5151 against 0.5524, rules from 200 rows) and its error is positive. Its SE is calibrated, so the failure is bias, as intended. corr(error, truth) is −0.33, which is the overfitting signature |
| SE × 0.80 (calibration) | 0.7796 = 0.8 × 0.9745, coverage 0.874 | Mechanical. It fails for any true ratio below 1.16. `control_pass` = 1.0 at 9,200 |
| noise, one bound unit | 0.7019, coverage 0.8235 | The added SD of 0.0200 equals the error SD, so the ratio is about 0.97/√2. `control_pass` = 1.0 |
| SE × 0.80 (coverage) | 0.8833 [0.870, 0.896] | It shows that the coverage instrument resolves an interval 20% too narrow at 2,400 |
| untargeted, `squared_w1` (finding 4) | +2.571 own-SD, displacement +2.646 | Node-1 misspecification that omits `W1`'s linear effect on a confounded node. The limit bias is 2.23 SE (finding 7) |
| untargeted, `two_node` (finding 5) | +0.848 own-SD, displacement +0.766 | Finite-sample plug-in optimism. The limit bias is about 0 |

### 10. FIX, before merge: seeds and the interaction with J

**Facts.** J has run (`06c0c721`, "Add learned-rule-intermediate study results", pushed to
`origin/claude/project-thread-6siw1b`, not merged). The merge base of J and K is `8e7c4076`.
J's union holds 425,352 seeds and K's 402,952. K's 10,000 own seeds meet J's union nowhere, and
neither do K's proposed 16,400. K's three pilot labels draw no J seed, J's two pilot labels draw
no K seed, and neither smoke record meets either union. The record seeds (20271431/2 and
20271311/2) and their named streams differ. **No seed moves.**

Both branches change `declared_sample_seeds()`, the same `learned-rule-strata` ledger row, the
X11 design tests' `_x11_modules` and `_other_x11_sample_seeds` lists, and the count in
`test_learned_rule_study_harness.py`. The branch that merges second must:
- union both studies in `declared_sample_seeds()`: both import pairs, both `|=` blocks, and a
  docstring naming J and K;
- write one ledger row whose `current` is the `sha256sum` of the merged file, with both
  sentences ("X11 PR J adds …", "X11 PR K adds …");
- add the other study to every X11 design test's study list, including K's
  `test_learned_regimen_ltmle_design._x11_modules()` and J's equivalent, and set the harness
  count to the sum of both studies (J +32,400; K +16,400 after findings 1, 4 and 5);
- update `test_the_first_seed_candidate_was_refused`. With J in the union, 20271421 meets 4
  seeds under the proposed design and 3 under the declared one, so `== 1` fails. Assert the
  recomputed number, and keep the assertion that 20271431 meets none;
- re-run every X11 design test and `test_learned_rule_study_harness.py`.

**Order.** J is ahead, because it has run. Prefer to merge J first, rebase K onto main, apply the
union, and run K from that commit. If K must run first, its declared run is unaffected, because
it never reads `declared_sample_seeds()`. The union edits after the run are then driver- and
test-only, and the ledger row records them.

### 11. NOTE: G47's key, condition and text

- `long_row("G47", ["learned-regimen-ltmle"], regimens=("learned",), splitting=("cross_fitted",))`
  equals the code's form, because `missing=("censoring",)` is the default. A declared fit's key
  differs from G47's on no axis, and no `LONGITUDINAL_ROWS` row covers it. `"G47"` appears on no
  other branch, local or remote (searched with `git grep` on every ref).
- Node bounds and `ratio_trim` key apart (`options`), and so does an uncensored panel
  (`missing=()`). **A stopping rule does not key apart.** `stopping="sample_size"` gives G47's key
  exactly. It reads experimental through a fit condition (`stopping_conditions`), so the effect
  is right, but the `SUPPORT_ROWS` comment and the README's "keyed apart" are wrong for it.
  Required (small FIX): "admitted experimental, keyed apart or, for a stopping rule, made
  experimental by its fit condition".
- The key holds neither `n_folds` nor `n`: an `n_folds=3` fit has G47's key. The limits must name
  10 folds and n = 2,000.
- The registration condition names every family. With findings 4 and 5 it names both
  `targeting_necessity` labels. The red route is declared.

### 12. FIX, before the run: the runtime, the run form and L7

- **The pilots and the smoke did not run on L7.** The venv is Python 3.13.17, numpy 2.5.4,
  scipy 1.18.1, pandas 3.1.0, scikit-learn 1.9.1 and joblib 1.6.0. Rule L7 pins 3.13.7, 2.4.6,
  1.18.0, 3.0.5, 1.9.0 and 1.5.3. That is acceptable for sizing, but the record must state it.
  A smoke never calls `runtime_refusals`, so run it again on L7 before the declared run.
- **The run form in the record and README will be refused as written.** A declared run needs:
  the L7 interpreter; all five thread variables at 1; `cleverly` imported from the tree's
  `src`; a clean tree; and `HEAD` equal to its upstream. `x11-pr-k` has **no upstream
  configured**, so push the fixes and set one. Replace the run block with:

  ```bash
  cd /home/user/x11-pr-k
  export PYTHONPATH=$PWD/src:$PWD OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
  <L7 python> -u -m tests.canonical.learned_regimen_ltmle.regenerate \
      --replicates 4 --jobs 4 --allow-failures --output /tmp/k-smoke --property-harness-check 3
  mkdir /tmp/k-out   # empty, outside the repository
  <L7 python> -u -m tests.canonical.learned_regimen_ltmle.regenerate --jobs 4 --output /tmp/k-out
  ```

  Read finding 1's timing condition off the smoke's harness-check wall time before the declared
  run.
- **Runtime.** At 0.75 to 0.84 s per fit, 17,600 fits take 55 to 62 minutes at 4 jobs. The
  summary bootstraps over the 9,200-row cells add a few minutes. Allow 70 to 80 minutes. Keep the
  checkpoints until the PR merges, and run nothing else on the host.
- In L7 (scipy 1.18.0), repeat my Clopper–Pearson scan at the declared counts. For each `R` from
  0.99·R0 to R0, `betainc(h, R − h + 1, beta.ppf(0.005, h, R − h + 1))` must be 0.005 for every
  `h`, and likewise for the upper bound. Record the result.

### 13. NOTE: design-test details (test-only, free)

- `PILOT["misspecified"]` holds the `squared_w1` redesign readings, while `misspecified.parquet`
  is `drop_w1`. Rename the key to `squared_w1`.
- `test_the_stress_test` says "conditional on the readings as known", but it calls
  `primary_pass(...)` with the pilot error. Pass `pilot=None` through, or reword the docstring.
- `primary_pass` omits the SE sanity leg. It cannot fail at a ratio of 0.97 with the band
  (0.80, 1.20), so say so in its docstring.

## Limits text registration must carry

1. The cross-fitted LTMLE of a learned two-node regimen (`LTMLE(LearnedRegimen())`), measured on
   one law at n = 2,000 with ten equal folds. The law has binary treatments at two nodes,
   censoring after each, an end-of-study binary outcome, and `L2` lowered by `A1`. Pooled
   logistic targeting, `repeats=1`, no weights, no `id=`, no node bounds, no `ratio_trim`, no
   stopping rule, no known mechanism. Neither `n` nor the fold count is in the key, so a smaller
   fit or another fold count also reads supported. Another law, `n` or learner rests on the
   theory alone (JCI Thm 6, Cor 3).
2. The interval targets the stacked value of the fit's own fold rule pairs,
   `sum_v (n_v/n) Psi_{d_nv}(P0)`. That is not the value of the optimal pair (0.5579). The pair's
   truth is checked by a scikit-learn refit on every row (rule L4) and integrated by quadrature.
3. The treatment and censoring models are correctly specified main-terms logistic models in
   every cell. The node-2 learner is a correct model of each stratum in the Q-learning that
   learns the rules. The estimator's own outcome regressions pool the followers' strata with no
   treatment column, so the main-terms logistic and the cubic node-1 learner are approximations
   there. Coverage rests on the correct `g` (Cor 3: the curve omits `D_g` and is conservative).
   At n = 100,000 the reported SE exceeds the efficient SD by 0% to 2%. A misspecified treatment
   or censoring model is not measured.
4. Quote the published SE ratio and coverage with their 99% intervals. A learned regimen's
   interval reads slightly narrow at n = 2,000. The cause is the between-fold covariance of rules
   fitted on each other's validation rows (as T39), a second-order term whose rate the study does
   not measure. The reported SE matches the oracle at the fit's rules within about 2%. Do not
   quote pilot readings.
5. `conservative_coverage` measures one misspecified node-1 learner, `(W1², W2)`, whose limit
   rule is worth 0.053 less than the optimum and crosses its boundary with a margin. It claims a
   coverage floor only, with `g` correct, not calibration.
6. `targeting_necessity` shows that targeting removes the plug-in's bias in two settings: the
   misspecified node-1 learner (a limit bias of about 2.2 SEs), and the declared learners, whose
   plug-in bias at n = 2,000 is a finite-sample bias whose limit is about 0. The fold-locality
   control shows that the instrument resolves rules learned on the rows that evaluate them.
7. The weak-margin diagnostic at the optimal pair is disclosed and not gated: 5.6% of followers
   lie within 0.1 logit of the node-2 boundary, and 4.0% have a node-1 value gap below 0.01. A
   learner whose limit rule has no margin (for example one that drops `W1`, whose arm gap is
   0.015 to 0.027 everywhere) gives a non-regular cell that under-covers. No cell measures that
   regime. The design record keeps the first pilot's reading.
8. Positivity: `g1` lies in [0.25, 0.69] and `c1` in [0.90, 0.94]. The four-factor product exceeds
   0.05 at the 0.1% quantiles of `L2`. A law nearer the boundary is not measured.
9. Refused: more than two nodes, survival, competing or repeated outcomes, stochastic nodes,
   `msm=`, SDR, IPSI and the baselines, `repeats > 1`, `n_folds=1`, `weights=`, `id=`, a Markov
   order, the band and one-step targeting, a selector as the node-1 regression, refit,
   truncation and the bootstrap. Experimental and keyed apart: node bounds, `ratio_trim`, a known
   mechanism, a continuous outcome with `q_bounds`, and an uncensored panel. A stopping rule reads
   experimental through its fit condition.
10. No comparator exists: no package fits a learned two-node regimen by cross-validated TMLE.

## Plan items

- Before the run: findings 1, 2, 4, 5, 7, 11 (comment text) and 12, plus finding 13's test
  edits. This means the record, the README, the two study modules, the law docstrings, the
  design test and the seed totals. Then the L7 smoke, the timing condition, the scipy scan, a
  push with an upstream set, and the run.
- Before merge: finding 10.
- At registration: findings 8 (optional column) and 11, and the limits text above.
