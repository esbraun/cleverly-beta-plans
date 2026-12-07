# X131 Part C plan review 2 (plan-C.md rev 2)

**Verdict: amend then implement.**

Read: `rows/X131/plan-C.md` rev 2 (2026-12-06), review 1 and its remediation table, scope Part C,
Part A 2.1 and Part B 2.1-2.4 and 5. Code at cleverly-tmle `4e179ed7`
(`claude/project-thread-a3gr5k`). Every review-1 finding is addressed, and the remediations hold up
against the code and the checks below, with two gaps (findings 2 and 6). The new per-step test is
valid and powerful. The residual identity is right. The tie table matches the fit's δ-shifts.
LF4 and CF5 can show global power. Two things need amending. First, 2.1 overstates the global
reading's blindness: a history *window* is not a filtration, so the global test can reject a fit
that is correct given its window. Second, the per-step test enters the study with no control of
its own.

Counts: blocker 0, major 2, minor 5, nit 4.

## Checks run

The scripts are in `/tmp/claude-0/x131c-review2/`. Each ran from `/home/user/cleverly-tmle` with
`OMP_NUM_THREADS=1 PYTHONPATH=src .venv/bin/python`. The law is `seqpit_check.py`'s, which has
censoring that depends on the history through `L_k`. `common.py` adds options for a quadratic term,
a non-proportional term and a lagged term. Fits are out of fold: 10 folds, one logistic model per
node. The per-step test is 2.3's: residual rows, a split by unit, unit sums and a one-sided
studentized t. The default regressor is Part B's HGB. All runs use `n = 2000`.

- **V1, oracle size** (`oracle_size.py`, 1500 draws, true hazards). The global test rejects at
  0.045 (survival) and 0.044 (censoring). The per-step test with HGB on unit sums rejects at 0.042
  and 0.048. With HGB on rows it rejects at 0.041 and 0.047, and with a linear regressor at 0.042
  and 0.043. The `same_half` mutation (fit and test on the same half) rejects in 300 of 300 draws.
- **V2, fitted size and power** (`perstep.py`, 400 draws). Columns are the global test, then the
  per-step test with the regressors linear `(s, W, A, L_t, L_{t-1})`, HGB on the same,
  linear on `logit λ̂`, and HGB on `(s, λ̂)`. The first block of four is the survival clock, the
  second the censoring clock.
  ```
  true             global .052/.080  surv .068 .070 .065 .055  cens .055 .045 .062 .055
  oof correct      global .013/.018  surv .000 .020 .000 .013  cens .000 .018 .040 .028
  oof hazard no L  global .000/.028  surv 1.00 1.00 .075 .058  cens .000 .022 .025 .048
  oof retention noL global .018/.000 surv .000 .013 .000 .018  cens 1.00 1.00 .665 .395
  ```
  A regressor that is a function of the fitted hazard keeps its size. It has no power against an
  omitted covariate: it gets 0.075 and 0.058 against the coarse hazard. Its 0.665 on the coarse
  retention reflects the main-term form of the coarse model, not `L_k`. The `true` row at 400
  draws is noise; V1 is the precise reading.
- **V3, attribution** (`attrib.py`, 150 draws, out-of-fold coarse fits, HGB). On the hazard the
  full regressor rejects at 1.00, the baseline-only regressor `(s, W, A)` at 0.020, and a regressor
  with its rows permuted at 0.033. On the retention the rates are 1.00, 0.013 and 0.040.
- **V4, LF4-type misfit** (`lf4.py`, 120 draws). The truth adds `q L_k²` to the logit (the
  intercept is shifted by `−1.5q`). The fit is out of fold and linear in `L_k`. Rates are global
  survival, global censoring, then per-step survival and per-step censoring.
  - Quadratic term in the hazard: `q` = 0.2 gives .125/.000/.517/.017; `q` = 0.4 gives
    **.875**/.008/1.00/.025; `q` = 0.8 gives 1.00/.000/1.00/.017.
  - Quadratic term in the retention: `q` = 0.2 gives .017/.058/.000/.758; `q` = 0.4 gives
    .017/**.933**/.033/1.00; `q` = 0.8 gives .000/1.00/.017/1.00.
- **V5, CF5 proxy** (`lf4.py nph`, 120 draws). The coefficient on `L` drifts linearly over the
  nodes, and the fit is one pooled logistic model with node intercepts and a single `L`
  coefficient. Global survival rejects at 0.025 with no drift, 0.39 at a drift of ±0.4, and 1.00
  at ±0.8.
- **V6, history window** (`window.py`, 300 draws). The truth's hazard also reads `L_{k−1}`, with
  coefficient 1.0. The fitted hazard is the large-sample HGB fit of the hazard given
  `(W, A, L_k)`, which is correct given that window. Global survival rejects that fit at **1.00**.
  It rejects the coarse `(W, A)` fit at 0.07 and the truth at 0.093 (300 draws).
- **Algebra.** A one-step clock contributes `c = Y·u_fire(λ) + (1−Y)·u_stop(λ)`, with
  `w = λ u_fire + (1−λ) u_stop`. Then `c − w = (Y − λ)(u_fire − u_stop)`, which is 2.3's identity.

## Findings

### 1. major: a history window is not a filtration; the global reading is not blind to it, and the two families treat it differently

**Location.** 2.1, the paragraph that begins "The global reading therefore sees" (which says the
global reading is "blind to an omitted covariate (after baseline or not)"); 2.3, the `H_s`
paragraph; 2.7.

**Problem.** The coupling needs `λ_s = P(fire | F_s)` for a *nested* `F_s`. Dropping a covariate
at every step leaves a filtration, so the global test is blind to that omission. A window that
forgets older history does not leave a filtration. That covers `markov_order=` on `longitudinal`,
and on `continuous_longitudinal` the window
`x_k = (A(s_k), W, L(s_k), A(s_{k−1}), k, s_k)` (`continuous-time-longitudinal.md:51-59`), which
drops `L(s_{k−1})`. Through `M_{s−1}`, the path PIT weights each step's residual by the older
history. So the global test rejects a fit that is correct given its window whenever the law is not
window-Markov. V6: 1.00, against 0.07 for a fit that drops a covariate at every step.

The per-step test then makes inconsistent choices. On `longitudinal`, `H_s` "ignor[es]
`markov_order=`", so the per-step test checks the Markov restriction. On `continuous_longitudinal`,
`H_s = x_k`, so it cannot check the window restriction, while the global test can. A user who sees
a global rejection on a CT fit would be told it means a time-shape, form or link error. It may
instead mean that the window restriction failed, which is exactly the restriction the fit's
identification rests on (`:58-59`, and `:76-78` for the cap).

**Fix.**
1. In 2.1, say the global reading is blind to omissions that leave a filtration (a covariate
   dropped at every step). Add that it can reject a fit that is correct given a window
   (`markov_order=`, `x_k`, the frozen `x_{K*}` past the cap) when the law is not window-Markov.
   Put the same in 2.7, and in the reading's text for both families.
2. Pick one `H_s` rule for both families. On merit, use the observed history the data holds, so
   that the per-step test also checks the restriction the estimate depends on. For CT that means
   `x_k` plus the previous window's `L(s_{k−1})` (and `x_{k−1}`); for `longitudinal`, the full
   design as now. If CT keeps `x_k`, say that the per-step test there does not check the window,
   and that only the global test reacts to it.
3. Add a witness test, the V6 law shape on `longitudinal` with `markov_order=0`, that records the
   global rejection. CF1's law is Markov in `(W, L, A)`
   (`tests/canonical/continuous_time_longitudinal/pilot-diagnosis.md:341`), so CF1 is unaffected.
   P0 should record that fact.

### 2. major: the per-step test has no study control of its own

**Location.** Section 6, M1 and M2. Section 2.3, "it has no mutation control".

**Problem.** `step_reading` is new code: a residual design, a unit or cluster split, unit sums and
the studentized t. No cell shows that its size gates can fail, and no cell shows that its power
is carried by the history. M2's "gaps not reset" exists only in the global path's cumulative `M`;
the per-step residual has no cumulative term, so M2 never touches it. M1 does not say which
reading it gates. Part B registered both controls for the same statistic: `same_half` (M1) and
`permute_x` (M2). Both work here. In V1, `same_half` rejects in 300 of 300 draws. In V3,
permuting the rows or using only the baseline regressor gives 0.013 to 0.040 on LF2/LF3-type fits,
where the full regressor gives 1.00. V2 shows why the attribution matters: on a main-term coarse
retention, a regressor on `λ̂` alone rejects at 0.665, so a per-step power cell can be carried by
a form error rather than by `L_k`.

**Fix.** Add two cells, as in Part B.
- **M3**, `same_half` on the per-step test, oracle LD and CT arrays, both clocks: Wilson lower at
  least 0.90.
- **M4**, LF2's and LF3's fits (and CF2-CF4's) read with the regressor restricted to the baseline
  `(s, W, A)`, or with `X`'s rows permuted: Wilson upper at most 0.20. A failure means the cell's
  power is not history-borne.

Name M1's gated reading. The per-step reading fails for sure, because `A` is in `H_s`. Gate the
global reading too only if P0 shows it can fail. Keep the "no effect" control as a unit test.

### 3. minor: fitted size cells are strongly conservative; name the oracle cells binding and declare the red-cell readings

**Location.** Section 6, LF1, CF1, LO1, CO1. Section 2.4.

**Problem.** In V2, on correct out-of-fold fits, the per-step test rejects at 0.000 (linear) and
0.013 to 0.020 (HGB), and the global test at 0.013 to 0.018. This is Part B's leave-out effect
(Part B 2.4 item 1), and it is stronger here. LF1 therefore cannot see an anti-conservative
statistic. CF1's "default Cox library" includes `CoxHazard("treatment")` (`cox.py:1009-1017`),
which omits `L`. When the selector picks it, a per-step rejection is a true finding inside a
size cell.

**Fix.** Copy Part B 2.4's paragraph into 2.4: the O cells are the binding size check. Copy Part
B section 5's red-cell readings (O red is a blocker; F red narrows the rule; a power cell red
narrows or leaves the rule descriptive; a mutation red is a blocker) into section 6 now. Give
CF1 `CoxHazard("main")`, as Part B's fits use, or record the selection share in P0.

### 4. minor: the per-step design on `longitudinal` has variable width

**Location.** 2.3 (`H_s` is "`W`, `L̄_t`, `Ā_t`") and section 3, `step_reading(residual, design, ...)`.

**Problem.** One regressor runs over rows whose history length grows with `t`. The plan does not
say how the shorter histories are padded, or whether there is one regressor per node. The choice
changes power, and with a linear regressor it changes validity of the run itself (NaN).

**Fix.** State the layout: a pooled design with the node index and the not-yet-measured columns
missing (HGB takes NaN; refuse a regressor that does not), or, if the pooled design is not used,
one regression per node with an at-risk-rows floor. Add a construction test.

### 5. minor: the weights rule refuses an input that cannot exist, and the per-step weighting is not defined

**Location.** 2.6, the "observation weights" row. Section 3.

**Problem.** `LongitudinalData` weights are one value per unit (`data.py:662-663`), and the CT fit
indexes `data._weight` by unit (`survival/longitudinal.py:1361-1362`). A time-varying-weights
refusal can never fire, so it is untestable. The per-step statistic does not say whether the
regression is weighted or whether `f_i` becomes `ω_i f_i`. `path_intervals`, `pit_reading` and
`step_reading` have no weights argument, and Part A's `pit_reading` has none either.

**Fix.** Drop the refusal and say weights are per unit by construction. Define the weighted
statistics: the Wald on `ω_i Σ_g (c_ig − w)` with a weighted covariance, and the per-step test on
`ω_i f_i`, studentized, with an unweighted regression. Both have mean zero for baseline weights.
Add a `weights=` argument to the three helpers, and a witness test.

### 6. minor: remaining study and test gaps from the remediation

**Location.** Section 5, witnesses. Section 6.

**Problem.**
- Review 1 finding 6 added the repeated-outcome censoring clock. It has no witness and no cell,
  and LF7 covers only an end-of-study outcome.
- Clusters change the studentization (cluster sums) and the split. They have a witness only, and
  no size reading on a law with within-cluster correlation.
- LF4 gates both clocks on one law. V4 says the effect sizes differ: at `q = 0.4` the hazard term
  gives 0.875 and the retention term gives 0.933. So P0 needs a separate coefficient for each
  clock.

**Fix.**
- Add a repeated-outcome witness.
- Add an oracle size reading (not gated, or gated as an O cell) on LD with a shared cluster
  frailty under `id=`.
- Say that P0 tunes LF4's two coefficients separately. Start near 0.4 each: V4 reads 0.875 and
  0.933 there at 120 draws. CF5 near a drift of ±0.6 to 0.8 (V5).

### 7. minor: inherited caveat contradicts 2.1 on coarsening at random

**Location.** 2.7, "Part A's caveats, plus". scope.md:92.

**Problem.** The printed caveat reads "the test reads only under the estimator's own
coarsening-at-random assumption". 2.1 now says the reading keeps its level when coarsening at
random fails, and cannot detect that failure.

**Fix.** Name the replaced sentence in 2.7 and give the new text: "the reading tests the fitted
hazard against the observed-data hazard; coarsening at random is what makes that the full-data
hazard, and the reading cannot check it."

## Nits

1. **2.5 tie table.** It has no end row for the censoring clock (follow-up past the last target
   time: through that time). It names only the death bounding. The censoring jumps are clipped to
   `[0, 1]` (`_longitudinal_stream.retained`, `survival/longitudinal.py:1082`), and the visit jumps
   have their own bound (`visit_bound_share`). Say that each clock uses its own process's bounding.
   The rest of the table matches the code: `stop_v` shifts on death only, `stop_c` and
   `entry − δ` shift on death and visit, death is unshifted, and `jumps(closed=True)` keeps the
   jump at entry.
2. **Section 4.** `tests/unit/test_continuous_longitudinal_memory.py` does not exist. Name the
   check the plan actually changes: the predicted peak behind `check_longitudinal_memory`
   (`survival/longitudinal.py:612`, `:1850`).
3. **2.3.** "`Ā_t`, and `A_t` for the censoring clock" reads as if the survival clock omits `A_t`.
   `Ā_t` already holds it, and both clocks read it. Also say that a declared node's rows are not
   at-risk rows of the censoring clock's per-step design.
4. **2.2, `no_censoring_folds`.** A fold whose training rows hold no censoring predicts retention 1
   (`sequential.py:1683`, `:1691`, `:1717`). A held-out unit censored there fires at hazard 0, which is a real
   misfit. The reading's text should name it so that the user is not left guessing.

## Remediation check (review 1)

| finding | holds? |
| --- | --- |
| 1 | yes. The per-step test is sized (V1) and has power against the omission (V2, V3). The global readings on LF2 and LF3 sit near or below α (V2). 2.1's general claim needs finding 1's narrowing |
| 2 | yes. Rows and unit sums have the same size (V1: 0.041 and 0.042), so the absence of a control is right |
| 3 | yes. Reads `_CapFits` at the design `_fit_cap` trains on, `:1347` |
| 4 | yes, apart from nit 1 |
| 5 | yes. The not-at-risk treatment is valid by the coupling. Tilted retentions are composed out of fold, including the observed key (`sequential.py:2160-2166`) |
| 6 | partly: repeated outcomes have no witness and no cell (finding 6) |
| 7-9, 12, nits | yes |
| 10, 11 | partly: per-step weighting (finding 5); M1's gated reading not named (finding 2) |

## Remediation (rev 3, 2026-12-06)

| finding | outcome |
| --- | --- |
| 1 major | adopted: 2.1 narrowed (blind only to a covariate omitted at every step; a window is seen); one regressor rule for both families, the full observed history (up to the cap on `continuous_longitudinal`), so both window restrictions are tested; `markov_order=0` witness |
| 2 major | adopted: M3 (`same_half`) and M4 (baseline-only and permuted regressor, Wilson upper at most 0.20); M1 and M2 name their gated readings |
| 3 minor | adopted: 2.4 names the oracle cells binding; red-cell readings declared in section 6; CF1 and CF5 use `CoxHazard("main")` |
| 4 minor | adopted: one pooled regression with missing columns as NaN; a user regressor that refuses NaN is refused; construction test |
| 5 minor | adopted: weights per unit by construction, the refusal dropped; weighted statistics defined; `weights=` on the helpers; witness |
| 6 minor | adopted: repeated-outcome witness; LC cluster size reading; LF4's two coefficients tuned separately |
| 7 minor | adopted: 2.7 replaces the coarsening-at-random caveat on these families |
| nits 1-4 | adopted |
