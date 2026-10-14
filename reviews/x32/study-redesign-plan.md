# X32a fourth declaration: `longitudinal-repeated-outcome` redesign plan

Scope: a fresh declaration (fourth) of the repeated-outcome LTMLE study, on fresh seeds, that
makes every evidence check measure something. Written against branch
`claude/project-thread-hk5ncx` at `938b0452` (third run committed at `52cb8596`).
Nothing in the repository was edited while writing this plan. Prototype code and pilot outputs
live beside this file in `scratchpad/redesign/` (`proto_law.py`, `s3.py`, `climb2.py`,
`evalc.py`, `pilot.py`, `analyze.py`, `remul.py`, `specL4.json`, `pilot_*.pkl`).

Owner rule applied throughout: every choice below is the one that is best on theoretical and
statistical merit; nothing is deferred to a roadmap item; the run is a fresh declaration on
fresh seeds.

---------------------------------------------------------------------------------------------

## 0. Findings -> fixes (one line each)

| # | finding (design review) | fix in this plan | section |
|---|---|---|---|
| 1 | paired gate passes an untargeted plug-in; no `targeting_necessity` | new `targeting_necessity` family (targeted mechanism-correct fit vs longhand W-only plug-in, the control reads its own exact limit) **and** a fast-tier parity-ratio gate on the paired rows: cleverly reproduces R's targeted estimate to within 1% (RMS) of R's own targeting move, with a 10%-short-targeting mutation control | 3, 4, 5.8 |
| 2 | law is first-order Markov; Q history never tested | second-order law: `Y_{t-2}` and `L_{t-1}` enter `Y_t`; `Y_{t-2}` enters `A_t` and `C_t`; new `full_history_necessity` family (full-history vs Markov-history saturated Q, intercept-only g so the pair differs in Q's columns only; control reads an exact population-TMLE limit) | 1, 2, 5.7 |
| 3 | binary W saturates node 1 | `W` uniform on {0, 1, 2}; node-1 `~ W` main-terms regression is unsaturated (3 cells, 2 parameters) so node-1 fluctuation moves; cleverly's `initial_estimate` becomes `NaN` (single-fold fits expose no untargeted plug-in) and R keeps its `gcomp = TRUE` plug-in | 1, 3 |
| 4 | primary coverage pass prob ~0.56 at R=1600 | positivity raised (rule followers 4.6% -> 15.8%; min cumulative g 0.0137 -> 0.0246, P(G<0.05 \| followed) 0.42 -> 0.02); primary R sized by a declared rule that includes coverage (pilot-anchored) | 1, 6 |
| 5 | 28 calibration cells, family-wise pass prob ~0.93, continuous arm not piloted at n = 8,000 | `CALIBRATION_REPLICATES` sized so the family-wise pass probability (product bound) is >= 0.95 at the worst piloted ratio, documented on the page; every calibration arm (including `continuous_gaussian`) piloted at n = 8,000 before declaring | 6, 7 |
| 6 | reversed-rule and both-wrong controls do not read their limits; rule-vs-never truth ~0.1 SD | `rule_necessity` uses `alternative_target_necessity_verdicts` with the reversed rule's own truth; `both_wrong` now covers all five labels and reads `BOTH_WRONG_LIMIT` (exact population-TMLE limit) through a new shared `alternative_target_verdicts` helper; every t = 2, 3 contrast truth is >= 2.5 SD at the primary n (rule vs never t=3: 3.1 SD) | 1, 5 |
| 7 | false page statements | full correction list | 9 |

---------------------------------------------------------------------------------------------

## 1. The revised law (generator change)

### 1.1 Declared coefficients (one decimal, chosen by a constrained search, `climb2.py`/`climb4.py`, objective in `climb2.metrics`)

`W ~ Uniform{0, 1, 2}`. `Y_0 = Y_{-1} = L_1 = L_0 = A_0 = 0`, so the second-order terms are
active at node 3 only (`Y_{t-2} = Y_1`, `L_{t-1} = L_2`). All indices are logits.

| conditional | intercept | W | L_t | Y_{t-1} | A_{t-1} | A_t | A_t*Y_{t-1} | Y_{t-2} | L_{t-1} |
|---|---|---|---|---|---|---|---|---|---|
| `A1` (`_REPEATED_A1`) | 0.2 | 0.2 | | | | | | | |
| `A_t`, t>=2 (`_REPEATED_A`) | -1.2 | 0.2 | 0.5 | -0.2 | 0.7 | | | **1.6** | 0.0 (omit key) |
| `C1` stay (`_REPEATED_C1`) | 2.4 | 0.2 | | | | -0.3 | | | |
| `C_t` stay, t>=2 (`_REPEATED_C`) | 3.6 | | 0.3 | -0.2 | | 0.3 | | **-1.4** | |
| `L_t`, t>=2 (`_REPEATED_L`) | -0.4 | 0.3 | | 1.4 | -2.0 | | | | **0.9** |
| `Y_t` (`_REPEATED_Y`) | -1.6 | 0.3 | 0.4 | 0.3 | | -0.7 | -1.1 | **1.8** | **0.2** |

Keys: add `"y2"` (Y_{t-2}) and `"l1"` (L_{t-1}) to the coefficient dicts; `_repeated_logit`
already skips nothing, so pass `y2=` and `l1=` explicitly at every call site. Drop the
`al1 = 0.0` term rather than declaring a zero coefficient (the existing test
`test_censoring_reads_the_history_and_never_the_current_outcome` asserts every declared
coefficient is nonzero; keep that rule for every dict).

### 1.2 Exact properties of this law (from `evalc.py specL4.json`; the design tests in section 8 assert each)

| quantity | value |
|---|---|
| truths t=3: never / always / rule | 0.3950 / 0.1661 / 0.2678 |
| contrasts: always-never t=1,2,3 | -0.0954 / -0.1521 / -0.2289 (5.3 / 6.1 / 6.0 EIF SD at n=2,000) |
| contrasts: rule-never t=2,3 | -0.0662 / -0.1272 (2.5 / 3.1 EIF SD at n=2,000) |
| reversed rule truth t=2,3 | 0.1490 / 0.2084; gap to the rule -0.0567 / -0.0594 (3.6 / 2.3 SD of the reversed arm at n=2,000) |
| followers through node 3 (never / always / rule / reversed) | 14.4% / 11.2% / 15.8% / 11.3% (old law: 9.1% / 11.6% / 4.6%) |
| min cumulative g on followed paths, node 3 | 0.0402 / 0.0587 / 0.0246 / 0.0595 |
| P(G < 0.05 \| followed through 3) | 0.020 / 0 / 0.022 / 0 (old rule: 0.424) |
| treatment probability range, t>=2 | 0.198 to 0.881 |
| min P(Y_t = 0 \| Y_{t-1} = 1) over cells | 0.154 (outcome stays non-absorbing) |
| Markov-history limit gap, t=3, in EIF SD at n=8,000 (never/always/rule/aVn/rVn) | -3.28 / 1.80 / -1.90 / 3.69 / 1.11 |
| W-only untargeted plug-in gap, t=3, EIF SD at n=2,000 | -1.82 / 1.03 / -0.79 / 2.07 / 0.80 |
| both-wrong (W cell means, intercept g) limit gap, t=3, EIF SD at n=2,000 | -1.82 / 1.03 / -0.74 / 2.07 / 0.83 |
| history-free (N2) gap, static t=3, EIF SD at n=2,000 | -1.42 / 0.73 / aVn 1.56 |
| absorbing (N1) gap, EIF SD at n=8,000, t=2 / t=3 | >= 11.9 for every plan |

Pilot-measured arm SDs replace EIF SDs for every power statement in section 6 (section 7).

### 1.3 Files that change for the law

* `src/cleverly/datasets/longitudinal.py`
  * `_REPEATED_*` dicts per 1.1; new `_REPEATED_W = (0.0, 1.0, 2.0)` and `_REPEATED_W_PROBABILITY = 1/3`.
  * `_repeated_outcome(w, a, l, y, y2, l1)`.
  * `repeated_truth`: forward composition over `w in _REPEATED_W` with weight 1/3; the state
    carries `(Y_{t-1}, Y_{t-2}, A_{t-1}, L_{t-1})` (see `proto_law.Law.counterfactual` for a
    checked implementation). Update the docstring's formula.
  * `make_longitudinal_repeated`: `w = rng.integers(0, 3, size=n).astype(float)`; carry
    `y_prev2`, `l_prev`; pass them to treatment (`y2`), censoring (`y2`), covariate (`l1`)
    and outcome (`y2`, `l1`). Docstring: W takes three values; "returns to zero with
    probability at least 0.15"; `L_t`, `A_t`, `C_t`, `Y_t` read `Y_{t-1}`, and `Y_t`, `A_t`,
    `C_t` also read `Y_{t-2}`, `L_t` and `Y_t` read `L_{t-1}`; censoring never reads `Y_t`.
  * `REPEATED_RULE_LABEL` unchanged; truth keys unchanged.
* Every caller (grep `make_longitudinal_repeated|repeated_truth|_REPEATED_|_repeated_` over
  `src tests docs`):
  * `tests/unit/test_datasets_longitudinal_repeated.py`: rewrite `_outcome` and
    `_counterfactual_draw` longhand with the new coefficients, three-valued W, second-order
    state; `test_the_outcome_returns_to_zero_in_every_cell` asserts `>= 0.15` over all
    `(w, a, l, y2, l1)` cells; keep the forward-simulation agreement test.
  * `docs/user-guide/longitudinal.md` (example still runs: W is numeric; rewrite "The generator
    sets every node to binary" -> W takes three values and every later node is binary).
  * `tests/studies/ltmle_repeated_law.py`, `tests/studies/canonical_ltmle_repeated.py`,
    `tests/studies/ltmle_repeated_properties.py`, `tests/canonical/ltmle_repeated_adapter.R`,
    `tests/unit/test_ltmle_repeated_method_study.py` (sections 2-8).
  * `tests/studies/evidence/descriptions.py` scenario text: "three-time-point law with a
    three-valued baseline covariate, a repeated binary outcome that reads the two previous
    nodes, and monotone censoring".
  * No other `src/`, notebook or docs caller exists (`docs/api/*` only lists the name;
    `tests/unit/test_repeated_outcome_*` and `tests/discrete_law_repeated.py` use their own
    laws and are untouched).

---------------------------------------------------------------------------------------------

## 2. The enumeration module `tests/studies/ltmle_repeated_law.py`

Port `scratchpad/redesign/proto_law.py` into the existing `RepeatedOutcomeLaw` (keep its public
names). Changes:

1. `paths`: W levels from the generator (`_REPEATED_W`), probability 1/3; add latent
   zero columns `Y-1`, `L0` (or index guards) so node 3 reads `Y_{t-2}`, `L_{t-1}`. Grid
   size 3 * 2^9 * levels^3 (6,144 binary paths, 41,472 continuous).
2. Conditionals take `(w, l, y, a, y2, l1)`; `treatment`, `stay`, `covariate`, outcome
   tables read the generator dicts (single source of coefficients).
3. `history(time, kind)`: kinds `full`, `markov` (`[W, Y_{t-1}, L_t]`, `[W]` at t=1),
   `free` (no `Y_s`), `baseline` (`[W]`). `regressions()` refuses only `free` for a plan that
   reads `Y` (the rule cannot be evaluated without `Y_{t-1}`); `markov` and `baseline` are
   allowed for the rule (the follower mask is computed on observed `Y`).
4. `counterfactual`: state `(y_prev, y_prev2, a_prev, l_prev)`, loop over the three W values.
5. `cumulative`, `eif`, `eif_sd`: unchanged formulas with second-order mechanisms.
6. NEW `tmle_limit(plan, horizon, *, q_history, mechanisms)`: the population limit of a
   single-fold LTMLE whose outcome regressions are cell means on `q_history` columns and whose
   mechanisms are `"intercept"` (prior-only, fitted on the at-risk rows `C_{t-1} = 1`) or
   `"true"`. Backward from `h`: `Q_t = E[Q*_{t+1} | q_history, followed through t]`;
   weight `w = p * 1{followed through t} / G_t` with `G_t` the plan-evaluated cumulative
   product of the mechanism limits; `epsilon_t` solves
   `sum w (Q*_{t+1} - expit(logit Q_t + eps)) = 0` (one-dimensional `brentq`; zero when the
   score at 0 is below 1e-14, which is the inert case); `Q*_t = expit(logit Q_t + eps_t)`;
   return `sum p Q*_1`. This mirrors `cleverly.longitudinal.sequential._fluctuate_node`
   (intercept fluctuation, inverse cumulative probability in the *loss weight*,
   `ltmle::UpdateQ`). Implementation in `proto_law.tmle_limit` / `intercept_cumulative`.
   Write it as a module function over `(frame, weights)` so the same code evaluates the law
   (`paths`, `p`) and an empirical sample (`rows.fillna(0)`, `1/n`), which the exactness test
   in 8.2 needs.
   *Why it is needed:* with intercept-only g the clever covariate is constant on the
   followers of a **static** plan, so the fluctuation is exactly inert and the limit is the
   coarse g-formula. For the **rule** the weight is `1/g` or `1/(1-g)` depending on
   `d_t = Y_{t-1}`, which a W-only or Markov Q does not read, so the fluctuation moves: on the
   prototype law `tmle_limit(rule, 3, baseline)` = 0.3907 against the coarse g-formula 0.3743.
   Checked against cleverly: on two draws of n = 400,000 the both-wrong and Markov rule fits
   sit 0.0001 and 0.0009-0.0014 from `tmle_limit` (SE 0.0025), and on one n = 5,000 sample the
   empirical functional reproduces cleverly to 1e-15 (section 8.2).
7. `CONTINUOUS`: the cumulative-logit outcome reads the same index with `y2`, `l1`;
   mechanisms read the *value* of `Y_{t-1}` and `Y_{t-2}` linearly (as now for `Y_{t-1}`).
8. `sample()`: unchanged except W levels.

---------------------------------------------------------------------------------------------

## 3. Runner `tests/studies/canonical_ltmle_repeated.py` and the R side

1. **Seeds**: new `SEED = 20263204`, `RESAMPLING_SEED = 2026320401` (fourth declaration;
   the existing record test checks they collide with no registered study; also confirm with
   `rg 2026320[34]` before choosing). Docstring: append the third-run record (52cb8596, all
   gates green, review findings) and the fourth-declaration reasons.
2. **Sizes**: `PRIMARY_N = 2_000`; `PRIMARY_REPLICATES` from the rule in 6.1 (the prototype
   pilot puts it at 3,200; re-derive after the implementation pilot).
3. **`initial_estimate`**: cleverly publishes `math.nan`. Delete `horizon_initials`; pass
   `dict.fromkeys(ESTIMANDS, math.nan)` to `regimen_rows`. Reason: a single-fold `LTMLE` fit
   exposes no untargeted plug-in (`untargeted_fold_recursions` exists only for the outer
   cross-fit path, `sequential.py:2402`, and requires >= 2 folds by contract), and
   `steps[0].initial` is the node-1 regression of the already targeted chain, a different
   quantity from R's `gcomp` column. One column, one meaning per study. The convention is
   established (`canonical_tmle.py`, `canonical_ctmle_*` publish `nan`).
   `claims.max/median_targeting_displacement` then read NaN for the subject: remove those
   rows from the page's measured table if present (they are not present now) and do not quote
   them. R keeps `initial = gcomp` (`test_the_reference_moved_its_estimates_off_the_plug_in`
   still reads it).
4. **`KnownRepeatedMechanism`**: build each index from the generator dicts by **column name**
   per design width instead of hand-written positions:
   width 1 `[W]`; 4 `[W, Y1, L2, A1]`; 7 `[W, Y1, L2, Y2, L3, A1, A2]` (node 3: `y=Y2`,
   `y2=Y1`, `l=L3`, `l1=L2`, `a=A2`); censoring widths 2, 5, 8 add the current arm last.
   Keep the width refusal. The two existing tests (law agreement at every node; a column swap
   moves the probabilities) stay; extend the swap test to swap `Y1` with `Y2` at node 3
   (moves only because of the second-order term: nonzero witness for `y2`).
5. **`tests/canonical/ltmle_repeated_adapter.R`**: `repeated_mechanism` adds at `t == 3`
   `y2 <- fill("Y1")`, `l1 <- fill("L2")` and the new coefficients:
   `p_a <- plogis(-1.2 + 0.2*w + 0.5*l - 0.2*y + 0.7*abar[, t-1] + 1.6*y2)`,
   `p_c <- plogis(3.6 + 0.3*l - 0.2*y + 0.3*abar[, t] - 1.4*y2)`, node 1
   `plogis(0.2 + 0.2*w)` and `plogis(2.4 + 0.2*w - 0.3*abar[,1])`. (`y2` and `l1` are 0 at
   t = 2 by construction, so one formula per kind is fine.) Update the header comment.
   `run_study.R` is unchanged (`Qform` main terms on the same histories). The rank-deficiency
   note in `repeated_ltmle_call` is updated with the emulation in 3.7.
6. **Mechanism transcription guard (new fast test)**: parse the numeric literals of each
   `plogis(...)` line in `repeated_mechanism` and compare them with the generator dicts; a
   deliberate mutation (one literal changed in a temporary copy of the text) must fail the
   helper. This replaces "a paired run would show it" with a pre-run check.
7. **R expressibility (emulated)**: `scratchpad/redesign/remul.py specL4.json 2000 1000 S` checks
   every stratified main-terms design (`plan x horizon x block`) for rank deficiency and counts
   quasi-separated terminal fits. RESULT (prototype, 1,000 draws): 0 rank-deficient designs;
   92 of 8,000 terminal fits quasi-separated, mostly `always` t = 3 (7.6). Re-run it on the
   implemented generator (1,000 draws at n = 2,000) before queuing and record it in the
   adapter comment.

---------------------------------------------------------------------------------------------

## 4. Parity witness on the paired rows (fast tier, `tests/unit/test_ltmle_repeated_method_study.py`)

The framework's comparison (`tests/studies/evidence/comparison.py`) has no parity leg, and its
margins cannot separate a plug-in (the third run's R `gcomp` passes all 13 cells). The
existing framework mechanism for an exact-parity witness is the fast-tier test on committed rows
(`tests/unit/test_arm_indexed_cvtmle_method_study.py::test_the_r_parity_reproduces_every_targeting_move`
and its mutation). Use the same mechanism, with R's own targeting move as the denominator
(cleverly publishes no plug-in):

```python
PARITY_RMS_BOUND = 0.01        # declared before the run
PARITY_MAX_SE_FRACTION = 0.01  # declared before the run

def _paired_primary_rows(): ...  # as in the arm-indexed study: align on (scenario, replicate, estimand)

def test_cleverly_reproduces_r_targeting_move_in_every_cell():
    for estimand, cell in paired.groupby("estimand"):
        move = cell.r_estimate - cell.r_initial               # R's whole targeting step
        diff = cell.cl_estimate - cell.r_estimate
        assert rms(move) > 100 * 1e-9                          # the step exists in every cell
        assert rms(diff) <= PARITY_RMS_BOUND * rms(move)
        assert abs(diff).max() <= PARITY_MAX_SE_FRACTION * cell.r_std_error.mean()

def test_a_short_or_missing_targeting_step_fails_the_parity_gate():
    # mutation 1: cleverly skipped targeting -> cl := r_initial (ratio 1)
    # mutation 2: targeting 10% short -> cl := r_initial + 0.9 * move (ratio 0.1)
    for mutated in (...):
        assert every cell fails the RMS clause
```

Calibration of the bounds on the third run's committed rows (old law): per-cell RMS ratio
<= 7e-5 (rule t=3, driven by 3 replicates at 6e-7 to 4e-5), every other cell <= 1e-6; worst
`max|diff| / mean SE` = 8e-4. The bounds leave >= 100x headroom over observed numerical
disagreement and sit 10x below a 10%-short targeting step. The t = 1 cells had zero R move on
the old law (saturated node 1); on the new law the node-1 `~ W` regression is unsaturated, and
the pilot's median node-1 move is reported in 7.1 (median about 4e-5, nonzero in every draw), so the "step exists" clause holds
in all 13 cells.

---------------------------------------------------------------------------------------------

## 5. Property families (`tests/studies/ltmle_repeated_properties.py`)

Labels: `GATED_LABELS` = never_t3, always_t3, rule_t3, always_vs_never_t3, rule_vs_never_t3.
Every family draws its own stream `stream_seed(STUDY, "property_sample", family, configuration,
replicate)` (unchanged rule). New learners in the module:

* `CellMeansOn(columns)` - wrapper selecting design columns by width then fitting
  `CellMeans` (or `CellMeansBackoff`); kinds `baseline` (`[0]`) and `markov`
  (`[0, width-2, width-1]` at widths 3 and 5, `[0]` at width 1). Outcome designs have widths
  1 / 3 / 5 (`[W]`, `[W,Y1,L2]`, `[W,Y1,L2,Y2,L3]`; verified on a fit). Supplies
  `predict_proba` only when the inner learner has it (the pilot hit this).
* `BaselineOnly(QuasiBinomialGLM())` stays for the W-only mechanism of `outcome_correct`.
* `DummyClassifier(strategy="prior")` for intercept-only mechanisms (unchanged).

| # | family | cells (arms) | configuration | n | R | verdict function and limit |
|---|---|---|---|---|---|---|
| 5.1 | `interval_calibration` (C1) | 5 gated + 8 earlier labels `__estimated_mechanisms`; derived `shrunken_se_control`, `noise_control` | in sample; GLM g/c on the full design (correct for the new law: every logit is main terms in the design columns); quasibinomial GLM Q; `simultaneous=True` | 8,000 | `CALIBRATION_REPLICATES` (6.2) | unchanged |
| 5.2 | `interval_calibration` C3 / C5 / C6 | `__crossfit_glm`, `__crossfit_boosted`, `__continuous_gaussian` | as now | 8,000 | same | unchanged two-sided |
| 5.3 | `small_sample_calibration` | in-sample and continuous arms | as now, role `diagnostic` | 2,000 | 2,000 | reported |
| 5.4 | `double_robustness` | `mechanism_correct` (5 labels), **`outcome_correct` (5, new)**, `both_wrong` (**5**, rule added) | mechanism_correct: Q = W cell means (`CellMeansOn(baseline)`), g = GLM full; outcome_correct: Q = `CellMeansBackoff` full history, g = `BaselineOnly(GLM)` (W-only, misspecified, non-constant so the fluctuation moves); both_wrong: Q = W cell means, g = intercept | 2,000 (pilot 7.3: `outcome_correct` bias <= 0.04 SD) | 1,000 | `robustness_verdicts` (positives, union SE band) + new `alternative_target_verdicts` on the `both_wrong` cells with `BOTH_WRONG_LIMIT = tmle_limit(q=baseline, mechanisms=intercept)` |
| 5.5 | `simultaneous_coverage` | unchanged | from C1 | 8,000 | C1 | unchanged |
| 5.6 | `rule_necessity` (C7) | `rule_t{2,3}__declared` / `__reversed_rule` | as now | 2,000 | 1,000 | **`alternative_target_necessity_verdicts`** with `REVERSED_TRUTH[label] = law.counterfactual("reversed", h)` |
| 5.7 | **`full_history_necessity` (N3, new)** | 5 labels `__full_history` / `__markov_history` | both arms intercept g; Q = `CellMeansBackoff` on the full history vs on `[W, Y_{t-1}, L_t]` | 8,000 | 1,000 | `alternative_target_necessity_verdicts`, `MARKOV_LIMIT = tmle_limit(q=markov, mechanisms=intercept)`, threshold `NECESSITY_DISPLACEMENT` |
| 5.8 | **`targeting_necessity` (new)** | 5 labels `__targeted` / `__untargeted` | targeted: the 5.4 `mechanism_correct` fit on this family's own draw; untargeted: longhand `untargeted(frame, plan, h)` = follower-stratified iterated **W cell means** with no fluctuation (written independently of cleverly, like `ltmle_properties.untargeted`); the contrast's plug-in is the difference of two | 2,000 | 1,000 | `alternative_target_necessity_verdicts(column="targeting_displacement", threshold=TARGETING_DISPLACEMENT=0.25)`, `PLUG_IN_LIMIT = g_formula(history="baseline")` (exact: no fluctuation) |
| 5.9 | `repeated_outcome_necessity` (N1) | unchanged 6 labels | unchanged | 8,000 | 1,000 | unchanged; `ABSORBING_LIMIT` recomputed |
| 5.10 | `outcome_history_necessity` (N2) | static 3 labels `__repeated` / `__history_free` | unchanged (limit exact: the free history is nested, so `G_t` is a function of the Q cell and the fluctuation is inert for static plans) | 2,000 | 1,000 | unchanged; description corrected (it measures the earlier outcomes as **confounders**, not Q's depth; N3 measures depth) |

Why each control has an exact, read limit:

* `both_wrong` and N3 control: intercept g makes the fluctuation inert for static plans and
  non-inert for the rule; `tmle_limit` handles both and is verified exactly against cleverly
  (8.2). The old `BOTH_WRONG_LIMIT` (declared, unread, static only) is replaced.
* targeting control: no fluctuation, so the limit is the W-only g-formula exactly.
* reversed rule: a correctly specified fit of another plan; its limit is its own truth.
* N1/N2: unchanged, already read.

The `__full_history` positive arm isolates Q's depth: it differs from the control only in the
columns Q reads, both arms use the same (uninformative) mechanisms, and its own consistency
rests on Q alone (DR with g wrong), so a fit that dropped `Y_1`/`L_2` from node 3 fails it.

---------------------------------------------------------------------------------------------

## 6. Sizing rules, pass probabilities, and the pilot plan

### 6.1 Primary (`PRIMARY_REPLICATES`)

Declared rule: the smallest multiple of 400 such that (a) `_equivalent(0.15, R) >= 0.90`
(existing bias rule) **and** (b) the coverage-floor gate passes with probability >= 0.99 per
cell at coverage 0.93, and (c) the family-wise product over the 26 coverage tests (13 cells
x 2 implementations; R's cells are taken equal to cleverly's, which parity makes exact up to
the R-side SE) is >= 0.95 when each cell sits at its pilot coverage's one-sided 80% lower
bound. Clause (c) prices the pilot's own sampling error, so a pilot that happens to read high
cannot under-size R. Exact Clopper-Pearson pass probabilities (computed this session with the
repo's `clopper_pearson` gate, lower 99% bound >= 0.90):

| R | p(pass) at coverage 0.920 | 0.925 | 0.930 | 0.935 | 0.940 |
|---|---|---|---|---|---|
| 1,600 | 0.560 | 0.817 | 0.954 | 0.994 | 0.9996 |
| 2,000 | 0.678 | 0.905 | 0.986 | 0.999 | 1.000 |
| 2,400 | 0.786 | 0.958 | 0.996 | 1.000 | 1.000 |
| 3,200 | 0.908 | 0.992 | 1.000 | 1.000 | 1.000 |

Family-wise product (clause c) on the prototype pilot (1,000 draws, section 7), 13 cleverly
cells; square it for 26:

| R | at pilot point coverage | at pilot 80% lower bounds | same, squared (26 tests) | at coverage implied by the pilot SE ratio |
|---|---|---|---|---|
| 1,600 | 0.987 | 0.607 | 0.37 | 0.9998 |
| 2,000 | 0.998 | 0.792 | 0.63 | 1.000 |
| 2,400 | 0.9998 | 0.908 | 0.82 | 1.000 |
| 3,200 | 1.000 | 0.983 | 0.966 | 1.000 |

Rules (a) and (b) give 2,400; clause (c) gives **R = 3,200** on the prototype pilot. The
declared P1 pilot (2,000 draws, tighter lower bounds) re-derives it; the rule, not the number,
is declared. The declared pilot P1 must show every primary cell's coverage
>= 0.935 at n = 2,000; if any cell is below, raise `PRIMARY_N` (to 3,000, then 4,000) rather
than R, because a true coverage below 0.935 is the in-sample finite-sample shortfall that n
removes (deficit ~ 1/n, measured in the third declaration's pilot). The prototype pilot
reads 0.935 to 0.958 (7.1), so n stays 2,000. Paired legs are not
binding: with parity the paired difference, RMSE ratio, coverage difference and calibration
excess are ~0 (family-wise ~1).

Not gaming: the law changes and the rule is fixed before the run on a pilot stream no
published cell reads; R does not follow the third run's verdicts.

### 6.2 Calibration (`CALIBRATION_REPLICATES`)

Per-cell pass probability (`calibration_pass_probability`, two-sided SE-ratio band and
coverage band; pass `coverage = 2*Phi(1.96*ratio) - 1` rather than the default 0.95):

| R | ratio 0.97 | 0.98 | 0.99 | 1.00 | 1.01 | 1.02 |
|---|---|---|---|---|---|---|
| 3,200 | 0.765 | 0.934 | 0.988 | 0.998 | 0.985 | 0.911 |
| 4,800 | 0.928 | 0.992 | 0.9996 | 1.000 | 0.9994 | 0.987 |
| 6,400 | 0.982 | 0.9993 | 1.000 | 1.000 | 1.000 | 0.9985 |

(values at coverage 0.95; recompute with the implied coverage in the design test.)
Declared rule: the smallest multiple of 400 such that the product over all 28 gated
calibration cells of the per-cell pass probability is >= 0.95, each cell evaluated at the end of
its pilot SE-ratio 80% interval farther from 1 (pilot P2: 2,000 draws per arm, so the
half-width is about 1.28 / sqrt(2 * 2,000) = 0.020). The product is a lower bound because cells
that share fits are positively dependent. With every pilot point estimate at 1.00 the evaluated ratios are 0.98 / 1.02 and the rule
gives 6,400 (product 0.9985^28 = 0.959; 8,000 gives 0.996, 9,600 gives 1.000);
a point estimate 0.01 off 1 moves the evaluated ratio to 0.97 or 1.03 and the rule then
returns a larger R (it is applied, not capped). Publish the product on the page and in the
module docstring. The third run's pilot read every binary in-sample ratio in 0.995 to 1.006
at n = 8,000, and this session's 300-draw prototype read 0.965 to 1.066 (precision +/- 0.04,
uninformative for sizing; section 7), so 6,400 is the expected outcome, not a declared one.
The derived controls stay powered at any R >= 3,200 (`test_the_shrunken_error_control_leaves_the_band`,
noise control).

### 6.3 Property families

Positive arms: P(bias-equivalent) = `_equivalent(b, R)`; at R = 1,000 it is >= 0.985 for a
true standardized bias b <= 0.10 and >= 0.999 for b <= 0.05. Controls: P(discriminated) =
`_discriminated(gap, sd_arm, R)` >= 0.99 needs gap/sd >= 0.41 at R = 1,000; the existing
displacement rule needs gap/sd(positive) >= 2 * 0.25. Alternative target: the control's own
bias around its limit must be equivalent (pilot gives it). Every control gap in 1.2 exceeds
0.74 SD at its family n; the pilot replaces EIF SDs by arm SDs.

### 6.4 Pilot plan (run on the implemented code, stream `stream_seed(STUDY, "pilot", ...)`)

| pilot | purpose | size | what is recorded in the declaration commit |
|---|---|---|---|
| P1 primary (cleverly only) | coverage, SE ratio, bias per cell at n = 2,000; R-style `gcomp` move per cell (`untargeted` GLM chain) | 2,000 draws | sizes R by 6.1 (clause c reads its 80% lower bounds) |
| P2 `pilot_se_ratios` per calibration arm | SE ratio per arm at n = 8,000, including `continuous_gaussian` and `crossfit_boosted` | 2,000 draws per arm (1,000 leaves a +/- 0.028 80% half-width; evaluated at 0.972 / 1.028 the rule then needs 9,600, product 0.972, while 6,400 gives 0.56) | sizes `CALIBRATION_REPLICATES` by 6.2 |
| P3 n-scaling | in-sample ratio at n = 2,000 (2,000 draws) to confirm the 1/n deficit extrapolates to <= 0.01 at 8,000 | 2,000 | supports P2 |
| P4 DR / targeting / N3 / N1 arms | arm SDs, positive-arm biases, control bias around its limit, `CellMeansBackoff` fallback rate for full-history Q | 300 draws per family at its n | confirms 6.3; if `outcome_correct` bias > 0.10 SD at n = 2,000, move the whole DR family to n = 4,000 (do not mix n within a family) |
| P5 R emulation | `remul.py` on the implemented generator | 1,000 draws at n = 2,000 | zero rank-deficient designs required |
| P6 smoke | `python -m tests.canonical.ltmle_repeated.regenerate --smoke` at the declared n (with R) | per README | parity test passes on the smoke rows |

---------------------------------------------------------------------------------------------

## 7. Results of this session's prototype pilots (law `specL4.json`, prototype harness, NOT the declared stream)

All draws below come from `proto_law.Law.sample` (the prototype generator of `specL4.json`) with
cleverly at `938b0452`, single thread, seeds 500000 onward. They are design evidence for
sections 1, 5 and 6, not the declared pilot; the declared pilots P1-P6 repeat them on the
implemented generator and the `pilot` stream. Bias is in each arm's empirical SD; "ratio" is
mean reported SE / empirical SD; coverage is the nominal 95% Wald interval.

### 7.1 Primary (P1 analogue): cleverly, known mechanisms, quasibinomial GLM Q, n = 2,000, 1,000 draws

| cell | bias | ratio | coverage | R-style `gcomp` move, median / SE | `gcomp` plug-in bias |
|---|---|---|---|---|---|
| never_t3 | 0.007 | 0.993 | 0.938 | 0.090 | 0.004 |
| always_t3 | -0.014 | 1.036 | 0.949 | 0.066 | -0.015 |
| rule_t3 | 0.004 | 0.978 | 0.935 | 0.224 | 0.032 |
| always_vs_never_t3 | -0.014 | 0.999 | 0.947 | | |
| rule_vs_never_t3 | -0.002 | 0.964 | 0.935 | | |
| never_t2 | -0.011 | 1.017 | 0.958 | 0.015 | -0.009 |
| always_t2 | 0.059 | 1.006 | 0.947 | 0.019 | 0.059 |
| rule_t2 | -0.036 | 0.983 | 0.950 | 0.046 | -0.036 |
| always_vs_never_t2 | 0.044 | 0.998 | 0.944 | | |
| rule_vs_never_t2 | -0.015 | 1.020 | 0.956 | | |
| never_t1 | -0.012 | 1.003 | 0.946 | 0.004 (median 5.4e-5) | -0.012 |
| always_t1 | 0.001 | 1.002 | 0.947 | 0.004 (median 3.4e-5) | 0.001 |
| always_vs_never_t1 | 0.011 | 1.021 | 0.957 | | |

Followers through node 3 per draw (min / median): never 225 / 289, always 177 / 222, rule
264 / 315 (old law: about 91 rule followers at n = 2,000).

Readings:

* Every cell's coverage is >= 0.935 and every bias is <= 0.06 SD, so `PRIMARY_N = 2,000`
  stands; 6.1 gives R = 3,200 from these coverages.
* The node-1 targeting move is now nonzero in every draw (min 1.4e-9, median about 4e-5): W is
  three-valued, so the `~ W` regression is unsaturated. The "step exists" clause of section 4
  holds in all 13 cells, and a 10%-short mutation at t = 1 yields an RMS ratio of 0.1, ten
  times the bound.
* The untargeted GLM chain is itself nearly unbiased on this law (<= 0.06 SD). This is why the
  paired margins cannot separate targeting from a plug-in (finding 1), and why targeting is
  established by the parity gate and by `targeting_necessity` with a misspecified (W-only) Q.

### 7.2 `targeting_necessity` / DR `mechanism_correct` and `both_wrong` (n = 2,000, 400 draws)

Targeted arm: Q = W cell means, g and c = quasibinomial GLM on the full design. Control:
longhand W-cell-means plug-in, limit `g_formula(history="baseline")`. Both-wrong: Q = W cell
means, intercept g and c, limit `tmle_limit(q=baseline, mechanisms=intercept)`.

| label | targeted bias | targeted ratio | plug-in bias around its limit | plug-in gap to truth (plug-in SD) | displacement (targeted SD) | both-wrong bias around its limit | both-wrong gap to truth (its SD) |
|---|---|---|---|---|---|---|---|
| never_t3 | 0.078 | 1.046 | 0.108 | -1.95 | 1.71 | 0.108 | -1.95 |
| always_t3 | 0.021 | 1.014 | 0.001 | 0.96 | 1.01 | 0.001 | 0.96 |
| rule_t3 | -0.099 | 0.987 | -0.057 | -0.90 | 0.64 | -0.062 | -0.83 |
| always_vs_never_t3 | -0.051 | 1.061 | -0.080 | 2.13 | 2.02 | -0.080 | 2.13 |
| rule_vs_never_t3 | -0.122 | 0.997 | -0.117 | 0.87 | 0.74 | -0.121 | 0.90 |

* The static both-wrong fit equals the longhand plug-in to 2e-15 in every draw (inert
  fluctuation, test 15); for the rule the two differ by up to 0.018 (the fluctuation moves
  because `d_t` reads `Y_{t-1}`, test 9). Against `tmle_limit` the both-wrong rule control
  sits at -0.06 SD around its limit.
* Minimum displacement 0.64 against `TARGETING_DISPLACEMENT = 0.25`; weakest control gap 0.83
  SD (both-wrong `rule_t3`), above the 0.41 that `_discriminated` needs at R = 1,000.
* Largest positive-arm bias 0.122 SD: `_equivalent(0.122, 1,000)` = 0.98 per cell.

### 7.3 DR `outcome_correct` (n = 2,000, 500 draws): Q = `CellMeansBackoff` full history, g and c = `BaselineOnly(GLM)`

| label | bias | ratio | coverage |
|---|---|---|---|
| never_t3 | -0.001 | 0.934 | 0.930 |
| always_t3 | 0.039 | 1.171 | 0.976 |
| rule_t3 | -0.015 | 0.747 | 0.850 |
| always_vs_never_t3 | 0.024 | 1.039 | 0.960 |
| rule_vs_never_t3 | -0.009 | 0.844 | 0.908 |

Bias <= 0.04 SD, so the DR family stays at n = 2,000 (the 6.4 switch to 4,000 is not
triggered). The SE is not valid under a misspecified g (ratio 0.75 to 1.17); the union-model
band (0.1 to 10) is the right gate and the page must not quote these coverages as evidence.

### 7.4 N3 `full_history_necessity` (n = 8,000, 800 draws): intercept g and c in both arms

| label | full-history bias | full ratio | Markov bias around `MARKOV_LIMIT` | Markov gap to truth (Markov SD, vs `tmle_limit`) | displacement (full SD) |
|---|---|---|---|---|---|
| never_t3 | 0.031 | 1.018 | 0.006 | -3.1 | 3.19 |
| always_t3 | -0.009 | 1.318 | -0.025 | 1.7 | 1.78 |
| rule_t3 | -0.024 | 0.791 | -0.044 | -2.2 | 1.90 |
| always_vs_never_t3 | -0.029 | 1.125 | -0.021 | 3.3 | 3.57 |
| rule_vs_never_t3 | -0.040 | 0.940 | -0.033 | 1.1 | 1.12 |

(bias SE +/- 0.035 at 800 draws). A first 200-draw batch read the full-history rule bias as
-0.145; the 800-draw value is -0.024, so that reading was sampling noise. Measured against the
static Markov g-formula instead of `tmle_limit`, the rule control appears biased by 0.62 SD: the
exact functional is required. Intercept-g SEs are invalid (ratios 0.79 to 1.32), so N3 gates
bias and displacement only, as `necessity_verdicts` already does.

### 7.5 Calibration in-sample arm (n = 8,000, 300 draws; GLM g/c, GLM Q, `simultaneous=True`)

SE ratios 0.965 to 1.066, coverage 0.933 to 0.970, bias <= 0.07 SD over 13 cells. At 300 draws
the ratio's SE is about 0.041, so this pilot only rules out a gross defect; P2 (2,000 draws per
arm) sizes `CALIBRATION_REPLICATES`.

### 7.6 R expressibility (P5 analogue, `remul.py specL4.json 2000 1000 1000000`; per-cell counts from `remul2.py`)

* Rank-deficient stratified main-terms designs: **0** of 1,000 draws (every plan x horizon x
  block). Smallest stratified fit: 182 rows (`always`, t = 3, block 3).
* Quasi-separated terminal fits (`QuasiBinomialSeparationWarning`): 92 of 8,000 (1.15%):
  always t=3 49, rule t=3 21, always t=2 11, rule t=2 11. R's `glm` stops at 25 iterations
  there and the Python IRLS at deviance convergence, so the fitted probabilities on the
  separated rows differ at about the 1e-8 level. The parity bound (1% of R's move, which is
  >= 1e-3 in median in those cells) leaves wide headroom; P6 confirms it on rows before the
  run, and the adapter comment records the count.

### 7.7 Timings (this machine, one thread per process, 4 processes)

| fit set | seconds per replicate |
|---|---|
| primary cleverly (1 fit + 9 longhand plug-ins), n = 2,000 | 0.116 |
| in-sample calibration fit, n = 8,000 | 0.20 |
| targeting / DR pair (2 fits + 3 plug-ins), n = 2,000 | 0.17 |
| DR `outcome_correct`, n = 2,000 | 0.11 |
| N3 pair, n = 8,000 | 0.51 |

---------------------------------------------------------------------------------------------

## 8. Tests: design tests, nonzero witnesses, mutation controls

All in `tests/unit/test_ltmle_repeated_method_study.py` unless named. Rewrite the module
docstring (it now also reads committed artifacts for the parity gate).

### 8.1 Law and generator
1. `test_the_truth_agrees_three_ways` (keep; three W levels).
2. NEW `test_the_outcome_reads_two_nodes_back`: on the law, `E[Y3 | full history]` varies with
   `Y1` at fixed `(W, Y2, L3, A3)` by >= 0.2 and with `L2` by >= 0.02 (nonzero witness that
   the second-order terms are live).
3. NEW `test_a_markov_reading_misses_the_truth`: `g_formula(plan, 3, history="markov") - truth`
   >= 0.5 SD (EIF at `FULL_HISTORY_N`) for every gated label and **exactly 0 at t <= 2**
   (the Markov and full histories coincide there: a witness that the comparison is about depth,
   not columns).
4. NEW `test_node_one_is_unsaturated`: W has three levels and the node-1 design has one
   column (2 parameters < 3 cells).
5. `test_every_plan_keeps_positivity_through_the_last_node`: thresholds become
   min cumulative g > 0.02 and follower share > 0.10 for never/always/rule/reversed, and
   P(G < 0.05 | followed) < 0.05.
6. NEW `test_every_contrast_is_far_from_zero`: |truth| / EIF SD at `PRIMARY_N` >= 2.5 for every
   t = 2, 3 contrast and >= 5 at t = 1 (sign errors visible).
7. `test_censoring_reads_the_history_and_never_the_current_outcome`: key sets now include
   `y2`; still every coefficient nonzero and `C_t` independent of `Y_t` given history.
8. `test_the_continuous_truths_are_identified` (keep; new law).

### 8.2 Limits and the functional
9. NEW `test_the_tmle_limit_is_inert_exactly_where_theory_says`: for never/always,
   `tmle_limit(q=baseline|markov, intercept) == g_formula(history=...)` to 1e-12; for the rule
   it differs by > 0.005 (nonzero witness that the limit needs the fluctuation term).
10. NEW `test_the_limit_functional_reproduces_cleverly_on_a_sample` (exact): draw n = 5,000;
    run the both-wrong and Markov-control fits; evaluate the same functional on the sample's
    empirical measure; assert agreement to 1e-10 for all 3 plans x 2 kinds, restricted to a
    seed where every predicted Markov cell is seen (or use `CellMeans` without backoff on a
    seed where it is; the prototype showed 1e-15 except one unseen-cell case at 8e-6). Mutation:
    the functional without the fluctuation step disagrees for the rule by > 1e-3.
11. `test_each_control_limit_sits_away_from_the_truth` -> every control family's limit, every
    label, `abs(gap) >= 0.5 * sd_at_family_n`.
12. `test_every_control_is_powered` (extend `_control_designs` to both_wrong x 5, N3 x 5,
    targeting x 5, reversed rule with its own SD) and
    `test_the_smallest_control_gap_is_the_one_the_design_reports` (recompute the weakest
    pair: expected `("double_robustness", "rule_t3")` both_wrong, 0.74 EIF SD exact and 0.83
    pilot SD, 7.2).
13. NEW `test_the_untargeted_arm_is_the_w_only_plug_in`: on one sample `untargeted()` equals
    the empirical `g_formula(history="baseline")` to 1e-12; and the targeted
    mechanism-correct fit differs from it by > 0.25 empirical SD units on average over a few
    draws is a run property, so here only assert `abs(targeted - untargeted) > 1e-3` on the
    sample (nonzero witness).
14. NEW `test_the_markov_wrapper_reads_the_declared_columns`: widths 1/3/5 select `[0]`,
    `[0,1,2]`, `[0,3,4]`; mutation: a wrapper keeping all columns makes the control equal the
    positive arm on a sample (so the family would fail its displacement).
15. NEW `test_the_both_wrong_fluctuation_is_exactly_zero_for_static_plans`: cleverly's
    both-wrong static estimate equals `untargeted()` to 1e-12 (the prototype shows 0.0).

### 8.3 Runner, R side, parity
16. `test_the_known_mechanisms_read_the_declared_history_design` and
    `test_a_column_swap_moves_the_known_mechanisms` (extend with a `Y1`<->`Y2` swap at node 3).
17. NEW `test_the_r_adapter_restates_the_generator_coefficients` (+ mutation) - 3.6.
18. NEW `test_the_subject_publishes_no_plug_in`: cleverly rows' `initial_estimate` is all NaN;
    R's is all finite.
19. NEW parity gate + mutation tests - section 4.
20. `test_the_record_is_registered_with_its_own_seeds`: new `(replicates, n)`.
21. `test_the_primary_budget_tolerates_a_small_second_order_bias` -> also asserts the
    coverage clause of 6.1 (`R` minimal for both).
22. `test_the_calibration_budget_passes_at_the_piloted_ratio` -> asserts the family-wise
    product >= 0.95 at the recorded pilot ratios and that `R - 400` fails it.
23. `test_one_replication_of_each_fit_set_emits_exactly_the_declared_cells` (new families).

### 8.4 Framework (`tests/studies/evidence/`, `tests/unit/test_method_evidence.py`)
24. `property_verdicts.py`: factor the second half of `alternative_target_necessity_verdicts`
    into `alternative_target_verdicts(summary, rows, record, *, family, alternative_truths: Mapping[cell, float])`
    which ANDs the alternative-target verdict into the named control rows and fills the four
    `alternative_*` columns; `alternative_target_necessity_verdicts` calls it (behavior
    unchanged for N1, N2, weight necessity). The repeated study calls it for
    `double_robustness` `__both_wrong` cells after `apply_shared_verdicts`; it also ANDs into
    the family's `property_passed`.
25. `test_method_evidence.py`:
    * `test_no_property_row_publishes_another_row_s_verdict`: the BIAS_GATED control clause and
      the union-model clause become `endpoint and (alternative_bias_equivalent if notna else True)`.
    * `BIAS_GATED_PROPERTIES` += `"full_history_necessity"`; the alternative-target block's
      family tuple += `("full_history_necessity", "NECESSITY_DISPLACEMENT")`; `rule_necessity`
      handled by the same generalized clause; `targeting_necessity` block already checks the
      displacement and now reads `alternative_ok` the same way.
    * a mutation test in the style of the existing `double_robustness` mutation (~line 1574):
      flip one both-wrong row's `alternative_bias_equivalent` and confirm the check fires.
26. `descriptions.py`: entries for `("double_robustness", "outcome_correct")`, per-label
    `ARM_CELLS` for this study's `both_wrong` ("...and inside it around the W-only limit"),
    `("full_history_necessity", "full_history"|"markov_history")`, per-label
    `("targeting_necessity", label, "untargeted")` with "...and inside it around the W-only
    plug-in limit", `("rule_necessity", label, "reversed_rule")` with "...and inside it around
    the reversed rule's own truth", and the N2 text "...no earlier outcome in any history: the
    earlier outcomes are confounders". Family description for `full_history_necessity`.
27. `claims.py`: nothing new (`margin:targeting_displacement` is published automatically once
    the family exists; quote it on the page).
28. `canonical_ltmle_repeated._property_cells()` declares all new cells; `FIT_SETS` gains
    `("double_robustness","outcome_correct")`, `("full_history_necessity","paired")`,
    `("targeting_necessity","targeted")`.

---------------------------------------------------------------------------------------------

## 9. Documentation corrections

Page `docs/technical-reference/method-evidence/repeated-outcome-longitudinal-tmle.md`
(regenerated tables come from `tests.studies.evidence.document`; the prose below is hand-written):

1. "What was compared": datasets row (3,200 x 2,000 if the declared pilot confirms 6.1; three-valued W; second-order
   law); initial-estimate row -> cleverly "not published: a single-fold fit has no untargeted
   plug-in"; R "`gcomp = TRUE` call". Delete the paragraph "The two initial estimates differ
   by design ... W is binary ... saturated" (false after the change, and "no verdict reads
   them" becomes false: the parity gate reads R's).
2. New short section "Parity of the targeting step": the parity rule (section 4), the test
   names, the bounds, and the measured worst RMS ratio and max |diff|/SE (quote values from a
   committed CSV or state them as checked by the test).
3. Law paragraph: W on {0,1,2}; second-order dependence; truths enumerated; positivity numbers
   from 1.2 (min cumulative g, follower shares, P(G<0.05)).
4. Family table: add `targeting_necessity`, `full_history_necessity`, DR `outcome_correct`,
   both-wrong reading its limit, reversed rule reading its truth; N2 re-described as the
   confounding claim; sizes.
5. "The in-sample cells use n = 8,000. At n = 2,000 the standard error runs a few percent below"
   -> state the measured `small_sample_calibration` range from the new run (third run:
   rule_t3 SE-ratio interval 0.8728-0.9445, i.e. 6-13% below).
6. Measured values: remove "No cell of this study reads it" from
   `margin:calibration_coverage_lower/upper`, `margin:calibration_se_ratio_lower/upper`
   (`interval_calibration` reads them) and `margin:union_model_se_lower/upper`
   (`double_robustness` reads them). Keep it on `excluded_slope`, `minimum_power`,
   `root_n_slope*`, `type_i_ceiling` (no such cells). Add `margin:targeting_displacement`.
   Do not quote `max/median_targeting_displacement` (NaN for the subject).
7. Limitations: replace "it isolates the sequential regressions, targeting and inference" with
   what holds: the paired margins alone cannot separate an untargeted plug-in; targeting is
   established by the parity gate and `targeting_necessity`. Replace "positivity is
   comfortable" with the quantified statement (1.2) and "no cell validates truncation". Replace
   the "absorbing and history-free controls" row with the three controls and their exact
   limits (N1, N2, N3). Add: the second-order dependence reaches node 3 only (T = 3).
8. Validation grid row (`docs/technical-reference/method-evidence/validation-grid.md:88`):
   counts; "double robustness" -> "double robustness (mechanism-correct and outcome-correct legs,
   both-wrong at its exact limit)"; add targeting necessity, full-history necessity, parity gate.
9. `tests/canonical/ltmle_repeated/README.md`: remove "The study is declared and not yet run";
   describe the committed run and the commands.
10. `tests/unit/test_ltmle_repeated_method_study.py` docstring: remove "declared and not run,
    so nothing here reads a committed artifact".
11. `docs/user-guide/longitudinal.md`: generator description (W three-valued).
12. Generator docstring (1.3), law-module docstring, properties-module docstring (declaration
    table, Budgets with the 6.x rules and pilot numbers, revision note for the fourth
    declaration listing findings 1-7), runner docstring.
13. `docs/technical-reference/evidence.md:375`: append the new families to the registered-study
    cell (one clause).
14. Run `python -m tests.prose`, judge every finding, `python -m tests.prose --update`, record
    `accepted:` reasons in `tests/prose-report.md`; `nox -s docs` before handoff.

---------------------------------------------------------------------------------------------

## 10. Compute budget (core-seconds)

Per-replicate costs: 7.7 for the fits timed on the new law; the earlier session's timings on
the old law (under load) for the rest: `crossfit_glm` 0.83 s, `crossfit_boosted` 4.67 s,
`continuous_gaussian` 0.29 s, small-sample arms 0.13 s each, rule pair 0.28 s, N1 0.87 s,
N2 0.18 s. R is not installed in this container, so the R side is bounded from the third
run instead of timed: that run took 25 minutes wall on 12 jobs (commit 52cb8596), at most
18,000 core-s for everything, and its primary R was 1,600.

| component | replicates | s / replicate | core-s |
|---|---|---|---|
| calibration (in-sample 0.20 + cross-fit GLM 0.83 + boosted 4.67 + continuous 0.29) | 6,400 | 5.99 | 38,300 |
| primary, cleverly | 3,200 | 0.12 | 380 |
| primary, R (`gcomp` and TMLE calls) | 3,200 | <= 2 x third run's share | <= 36,000 (bound) |
| small-sample calibration (2 arms) | 2,000 | 0.26 | 520 |
| double robustness (3 legs) | 1,000 | 0.25 | 250 |
| targeting necessity | 1,000 | 0.17 | 170 |
| rule necessity | 1,000 | 0.28 | 280 |
| N1 / N2 / N3 | 1,000 each | 0.87 / 0.18 / 0.51 | 1,560 |
| **declared run, Python** | | | **about 41,500 (11.5 core-h)** |
| **declared run, total upper bound** | | | **about 77,500 (21.5 core-h; under 1.8 h wall at 12 jobs)** |

Pilots before declaring (6.4): P1 2,000 x 0.12 = 240; P2 2,000 x 5.99 = 12,000; P3 520;
P4 300 draws per family, about 600; P5 about 300; P6 smoke per README. Total about 13,700
core-s (about 20 minutes wall at 12 jobs). The calibration family dominates (about 92% of the
Python cost), and the boosted cross-fit arm is 78% of it. That cost buys the family-wise pass
probability of 6.2 and is not traded down.

---------------------------------------------------------------------------------------------

## 11. Order of work

1. Generator + its unit test (1.3); law module (2) with `tmle_limit`; design tests 8.1-8.2.
2. Runner/R adapter/known mechanism (3) + tests 8.3 (except parity, which needs rows).
3. Properties module (5) + framework (8.4) + `test_one_replication_of_each_fit_set...`.
4. Pilots P1-P5 (6.4) on the pilot stream; set `PRIMARY_REPLICATES`, `CALIBRATION_REPLICATES`,
   any n change; record numbers in docstrings; design tests 8.3.20-22.
5. Fast suite (`pytest -q -n auto --dist loadgroup`), ruff, mypy; declaration commit.
6. Smoke P6, then the declared run; commit artifacts; parity tests (section 4) go green on the
   committed rows; regenerate the page; docs corrections (9); prose ledger; `nox -s docs`.

---------------------------------------------------------------------------------------------

## 12. Open decisions for the owner

None. Every choice above follows from a declared rule and the measurements in section 7:

* `PRIMARY_N` stays 2,000 (every pilot coverage >= 0.935); `PRIMARY_REPLICATES` and
  `CALIBRATION_REPLICATES` come out of the rules in 6.1 and 6.2 on the declared pilots P1/P2.
  The rules are declared; the numbers (prototype: 3,200 and 6,400) are their outputs.
* The DR family stays at n = 2,000 (`outcome_correct` bias <= 0.04 SD); N3 at 8,000.
* The conditional branches the implementer may meet are mechanical, not decisions: if P1 shows
  a cell below 0.935, 6.1 raises `PRIMARY_N` (3,000, then 4,000); if P4 shows an
  `outcome_correct` bias above 0.10 SD, the DR family moves to 4,000.

For the reviewer, the two places where the plan departs from the brief's literal wording:
the parity criterion is a fast-tier gate on committed rows (the framework's comparison has no
parity leg, and the arm-indexed CV-TMLE study set this precedent), and cleverly's
`initial_estimate` is NaN rather than a second fit (a single-fold `LTMLE` exposes no
untargeted plug-in, and publishing a different quantity under R's column name would give one
column two meanings).
