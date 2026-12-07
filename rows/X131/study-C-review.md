# X131 Part C study design review: `longitudinal-calibration`

Reviewed at cleverly-tmle `claude/x131c` (working tree clean). Read: plan-C rev 4 (sections 2-6),
plan-C-review{,-2,-3}.md, impl-review-C.md; `tests/studies/longitudinal_calibration.py`,
`_longitudinal_calibration_laws.py`, `longitudinal_calibration_properties.py`,
`longitudinal_calibration_pilot.py`, `tests/canonical/longitudinal_calibration/regenerate.py`,
`tests/unit/test_longitudinal_calibration_design.py`; `_path_calibration.py`, `_pit.py`
(`null_wald`, `pit_reading`, `path_intervals`, `step_test`), `diagnostics.py` (`_path_clocks`,
`_path_pit`, `_path_local`, `_local_seed`, `default_regressor`), `survival/longitudinal.py`
(`_caps`, `_fit_cap`, `_clock_rows`), `_longitudinal_nuisance.visit_cap`, `cox.py`,
`longitudinal/hazard.py:fit_hazards`; Part B's `survival_calibration_local.py` for comparison.

Probes (single process, `OMP_NUM_THREADS=1`, scratchpad scripts `probe_design.py` and `co1.py`
under the session scratchpad; smoke-free stream `x131c-review-probe`):

- **LD node designs.** A recording learner on an LD draw: the hazard design at node k is
  `[W, L1, ..., Lk, A]` on the rows uncensored through k and event-free before k; the retention
  design is the same on the rows uncensored before k; the treatment design is `[W, L1]`. Every LD
  law's logits (`-2 + β_h L_k - 0.5 A + 0.2 W`, `2.6 + β_c L_k + 0.3 A`, `0.3 W`) are inside them, and
  `OmitL`'s columns `[0, -1]` are `W` and `A`.
- **CO1**, 400 keys: survival global 0.048 / step 0.055, censoring 0.052 / 0.050, visit 0.042 /
  0.042; 0.26 s per key.
- **LC at the placeholder frailty 1.0**, 321 keys: cluster sums survival 0.047 / 0.037, censoring
  0.037 / 0.040; unit sums survival global **0.156**, step 0.056; 0.47 s per key.
- **LO1**, 2,600 keys over two batches of 600 and 2,000: survival global 0.053 / step **0.058**,
  censoring 0.054 / 0.053; 0.23 s per key. The first 600 keys alone read survival global 0.065,
  and the SE at 2,600 keys is about 0.0045.
- **P0's finished chunks** (`/tmp/claude-0/x131c/p0run`, 100 keys per LD-h and LD-c candidate):
  per-step power LD-h 0.61 / 0.93 / 1.00 / 1.00 at 0.3 to 0.6, LD-c 0.34 / 0.79 / 1.00 / 1.00 at
  −0.3 to −0.6. The correctly specified clocks of those fits read 0.00 to 0.02 on both forms. M4
  baseline reads 0.00 to 0.02 and M4 permuted 0.03 to 0.09. Fits take 4.4 to 6.2 s per key.

## What I checked and found sound

- **The fitted nuisances contain the truth.**
  - **LD.** See the probe.
  - **LT.** The engine fits `ρ_j` node by node on the rows at risk with no earlier-cause event,
    and the law draws sequential logits (`hazard.py:1372-1378`). Each `ρ_j` is logistic in
    `(W1, A)`, the censoring is logistic in `(W2, A)`, and the design `(W1, W2, A)` holds both.
    The node intercepts are node-specific, and the default `hazard_pooling="node"` fits them so.
  - **CT.** Each cause, the censoring and the visits are fitted as their own Cox model on the
    window `[A, W1, W2, L, A_prev, k, s_k]` (`_fit_cap`). The intensities are log-linear in
    `A, L, W1, W2` and constant in calendar time between visits, so the Breslow baseline is flat
    and `A_prev`, `k` and `s_k` have coefficient 0. The visit rate is 0 after the third visit, but
    the visit model trains only on `seg.k < cap`, which is the positive-rate segments when
    `cap = 3`.
  - **`CoxWithout`.** It overrides `fit`, `linear_predictor` and `_standardized_eta`, so
    `cumulative_hazard` and `hazard_factors` read the reduced window, and `cox._clone` rebuilds the
    subclass.
- **CO1's at-risk rules match the fit's in continuous time.**
  - **Death.** Over `(start, min(stop, 20)]`, firing at a final event row with `stop ≤ 20`.
  - **Censoring.** Over the same intervals. The fit's closed entry and its "less a death or visit
    at the stop" act only on ties, which have probability 0 under law CT.
  - **Visits.** Gaps with `k < VISITS`, firing at a non-final row with `stop ≤ 20`. This equals
    the fit's `k < cap` whenever `cap = VISITS`.
  - **Readings.** Point PITs `before = through = exp(−Λ)`. A censored path reads `[0, S]` in the
    survival orientation (`_intervals`). Each segment's residual is `dN − ΔΛ`, and the histories
    come from the shipped `_visit_history`.
- **LC's oracle.** `draw_ld` updates the two-point posterior with `log1p(−h_u)` at every earlier
  node. A unit at risk at node k survived every earlier node and was retained at each, and L and the
  censoring do not read u. So `Σ_u post(u) h_u` is the hazard given the unit's own history (decision
  4 holds). The cluster-sum Wald uses the null-centred covariance. At 200 clusters and 9 df it is
  conservative under normal sums: `T²/(1+T²/m)` against χ² gives 0.045 at m = 200, 0.039 at m =
  100. The probe agrees: 0.047.
- **Decision 1.** `ct_fit` reads `_clock_rows(cap_fits[max(caps)])`, which is what
  `record.clocks` holds. Every library has one member, so the inner-fold draws cannot move a
  selection. The design test checks equality on one draw (finding 7 asks for more).
- **Decision 2.** At R = 1,000 the gate passes at k ≤ 59 (P = 0.89 at 0.05). At 3,000 it passes
  up to about 0.066 (P = 0.99995 at 0.05).
- **Decision 3.** Sequential logits: see the LT check above.
- **Decision 5.** `ld_risk` simulates LD's node recursion with the censoring removed.
- **Decision 6.** `gate_verdicts` reads a derived cell over its source's rows, and
  `family_pass_probability` uses the source's R.
- **M2 is a fair "gaps not reset" mutation.** A visit clock not restarted at each visit
  accumulates its product from time 0, firing factors included. That is exactly
  `before_g·Π_{g'<g} through_{g'}`. In `_clock_rows` the gap rows and their step rows come from the
  same `visit_rows` in the same order, so the lexsort on `(history[:,0], group)` lines up (see
  nit 11).
- **M3** uses `default_regressor()` with early stopping off, so same-half overfitting is
  guaranteed. **M1** reads level 0 of `.hazards`. The design test and impl-review 3 check that it
  differs only on treated units.
- **Withheld readings.** They count on the unfavourable side. A withheld M2 or M4 clock (cap 0)
  raises in `visit_not_reset` or `baseline_history` and becomes a lost fit, which the 1%
  failure bound reads.
- **Seeds.** The sample seed is a 64-bit `SeedSequence` on (SEED, stream, group, index), and the
  fit seed is a separate `stream_seed`. Each drawing cell has its own stream, P0 and the smoke have
  theirs, and the primary phase uses `replicate_seed` (the repo convention: the same seed draws and
  fits). The per-step split derives from the fit seed through `SeedSequence([seed, key, clock])`,
  disjoint from the fold draw.

## Findings

### 1. blocker: LC's unit-sum contrast is gated as a correctly specified clock and will fail the study

- **Location.** `longitudinal_calibration.py`, `Cell.null` and `reading_verdict`; the properties
  module, `summarize_properties`.
- **Problem.** `CELLS["LC"].null("survival_global_unit")` is True, because the clock is
  "survival" and LC is not a power law. `reading_verdict` therefore returns `"defect suspect"`
  whenever that reading's Wilson lower limit exceeds 0.075. `summarize_properties` sets
  `passed = verdict in ("pass", "reading")`, so the row fails, and `gates.csv` prints a defect.
  The design wants this reading to be high. P0 selects LC's frailty as the smallest one whose
  unit-sum global rejection has a Wilson lower limit above 0.075, and the docstring reads a high
  contrast as "clustering matters".
- **Evidence.** `reading_verdict(CELLS["LC"], "survival_global_unit", 400, 3000)` returns
  `defect suspect`. The probe at frailty 1.0 reads 0.156 on 321 keys, so at 3,000 keys the Wilson
  lower limit is about 0.14.
- **Fix.**
  - Give the `_unit` readings their own role, `contrast`: never null, never a defect suspect,
    with a nan counted as no rejection. The simplest form is to make `Cell.null` return False
    for any reading ending in `_unit`.
  - Declare its reading in the docstring. "Shown to matter" means a Wilson lower limit above
    0.075. "Not shown" means anything else, which narrows the LC claim and does not block.
  - Add a design-test assertion that `reading_verdict` on a high LC unit count is `"reading"`
    (or `"contrast"`).

### 2. blocker: LF6's censoring clock is gated as correctly specified; the plan says it carries no verdict

- **Location.** `Cell.null` for `LF6`, `censoring_global` and `censoring_step`; plan-C section
  2.2 (`SurvivalCTMLE`) and the section 6 row LF6 ("censoring descriptive").
- **Problem.** LF6's censoring model is the last horizon's collaborative `g2` selection, chosen by
  the outcome's penalized risk. On LT1 the outcome reads `(W1, A)`, and the censoring reads
  `(W2, A)` with logit slope 0.5 on W2. A selection that drops W2, which is the expected case since
  W2 does not help the outcome, is rejected by design. The rejection is strongest on the per-step
  form, whose history holds W2 (compare LF3: 0.79 at slope −0.4). `Cell.null` returns True for
  these readings, so a rate with Wilson lower above 0.075 becomes `"defect suspect"` and fails
  the property summary. The run would then report a defect for behaviour the plan and the shipped
  note (`COLLABORATIVE_CENSORING_TEXT`) declare intended.
- **Evidence.** The list of null `reading` rows printed by `[(c.name, r) for c in CELLS.values()
  for r in c.readings() if c.role(r) == READING and c.null(r)]` includes `('LF6',
  'censoring_global')` and `('LF6', 'censoring_step')`.
- **Fix.** Make `Cell.null` False for LF6's censoring clock, for example a `descriptive_clocks`
  field on `Cell`, set to `("censoring",)` on LF6. Record LF6's censoring readings as plain
  descriptive rates and assert this in `test_the_null_of_each_reading_follows_its_model`. P0's
  screen already runs LF6, so its censoring rates show what the selection does before the run.

### 3. major: the defect-suspect rule is an undeclared gate on 38 readings

- **Location.** `reading_verdict` (`elif cell.null(reading) and low > SIZE_CEILING`); the properties
  module, `summarize_properties`; the driver docstring's red-cell readings;
  `family_pass_probability`.
- **Problem.** Every recorded reading of a "correctly specified" clock fails the summary when
  its Wilson lower limit exceeds 0.075. Those are:
  - the non-target clocks of LF2-LF4c and CF2-CF5;
  - LF6's and LC's censoring clocks;
  - every reading of L1LD and L1CT;
  - LC's unit sums (findings 1 and 2).

  The docstring lists no reading for a defect suspect, and the plan declares L1 as "reading" only.
  `family_pass_probability` omits these readings, and so does its test. Of the 56 counted gates,
  38 more readings act as gates. At a true rate of 0.05 each passes with probability about 1, so
  the issue is the undeclared reading, not the odds. The project rule "no threshold ... moves after
  a verdict is seen" needs the consequence written down now.
- **Fix.**
  - After findings 1 and 2, add a red-cell sentence to the docstring: "a recorded reading of a
    correctly specified clock whose Wilson lower limit exceeds 0.075 is a defect suspect; it fails
    the cell's property row and blocks until diagnosed".
  - Name L1's readings as gated this way, if that is intended. Otherwise give L1 the descriptive
    role.
  - Have `family_pass_probability` include them, or say why it does not.

### 4. major: CO1 does not exercise the shipped continuous-time clock pass

- **Location.** `ct_oracle_clocks`; plan-C section 2.4 ("the oracle cells LO1 and CO1 are the
  binding size checks").
- **Problem.** LO1 runs the true arrays through the shipped `array_clocks`, so its at-risk rules
  are under the binding check. CO1 rebuilds the CT clocks in the study driver from its own
  compensator over its own intervals. `_clock_rows` (the δ-shifts, the firing jump, the
  `k < cap` visit rows, the `min(stop, last)` end, `_model_index`, the jump clips and
  `_clock_block`'s survived and firing split) is read only by CF1-CF5. Those cells are
  conservative by design (plan 2.4; P0's correct clocks read 0.00 to 0.02). An error in
  `_clock_rows` that inflates the size by up to about 0.05 would hide under that margin. An error
  that only costs power shows only as weaker CF2-CF5 power. The unit tie test checks the masks on
  constant jumps, not the size.
- **Fix.** Read CO1, or a second oracle cell CO2 on CF1's keys or its own stream, through the
  shipped pass with true intensities.
  - Add a `TrueIntensity(CoxHazard)` learner for each process. Its `fit` is a no-op, and
    `hazard_factors` and `cumulative_hazard` return `rate(X)·t`, with `rate` read off the window
    columns `A=0, W1=1, W2=2, L=3` through `ct_law.Coefficients.rates`.
  - For the deaths, give each cause half the combined rate. `_clock_rows` sums the cause jumps,
    and the clocks read only the sum.
  - Run `ct_fit` with these libraries. That needs no Cox fit and costs about one CT clock pass per
    key.
  - Gate its six readings as size, with the same red-cell reading as CO1.
  - Minimum version, if the cell is not wanted: a design test on one CT draw at n = 2,000.
    `_clock_rows` with `TrueIntensity` against `ct_oracle_clocks` should agree on `fired`, on each
    path's `before` and `through` (to the grid's discretization, about 1e-3), and on each
    segment's residual.

### 5. major: the binding oracle gates have no pilot large enough to see a 0.055 size

- **Location.** `longitudinal_calibration_pilot.py`, `SCREEN` (LO1 and CO1 at 200 keys, LC not
  screened); `family_pass_probability`.
- **Problem.** With R = 3,000 a size reading passes only up to a true rate of about 0.06. The
  pass probability is 0.995 at 0.055, 0.90 at 0.06 and 0.55 at 0.065.
  - **Pooled pass probability.** For the 30 size readings taken together, `family_pass_probability`
    gives 0.997 at 0.05, 0.81 at 0.055 and 0.04 at 0.06.
  - **Where the risk sits.** The fitted cells are conservative, so the risk is the 12 oracle
    readings (LO1 4, CO1 6, LC 2). Part A's oracle Wald sat at 0.054 to 0.056 at n = 2,000 and
    fired that study's stop rule (progress.md, 2026-12-02). The one-sided per-step t on 100 test
    clusters (LC) carries an Edgeworth error of order 0.005.
  - **This review's probe.** It already reads LO1's per-step survival at 0.058 on 2,600 keys,
    1.8 SE above 0.05. At a true rate of 0.058 a 3,000-key cell passes with probability about
    0.96.
  - **What the screen can see.** A 200-key screen has an SE of 0.015 and cannot separate 0.05
    from 0.06.
  - **Cost of a larger screen.** Oracle keys are cheap: 0.26 s (CO1) and 0.47 s (LC) in the
    probe.
- **Fix.**
  - Raise P0's oracle screen to 3,000 keys each for LO1, CO1, LC (at the selected frailty) and CO2
    if it is adopted (finding 4). That is about 15 to 25 core-minutes per cell, on the pilot
    stream.
  - Declare a stop rule before reading it, as Part A did. For example: any oracle reading above
    0.058 on the pilot is diagnosed before the declaration.
  - Record the pilot rates in `p0-summary.json`.

### 6. minor: a key whose visit cap falls below `VISITS` has no declared reading

- **Location.** `read_key` (records `cap`), `test_p0_fixes_the_effects_or_the_run_is_pending`
  (P0 caps must all equal 3), `VISITS`.
- **Problem.** The cap is set per regime by `visit_cap` (at least 5 followers with visit K in
  every training fold) and capped at 3 by the law. A declared key with `max(caps) < 3` reads past
  its cap on a frozen window and gives visit gaps `k < cap` only. That is a real misfit, and it
  counts against the size of CF1 and L1CT. The probability is tiny at n = 2,000, but nothing says
  how such a key is read.
- **Fix.** State it in the docstring: such keys are read as fitted (the shipped behaviour) and
  counted, and `gates.csv` reports the number of keys with `cap < VISITS` per CT cell. Add a
  `cap_short` column to `gate_verdicts` or its summary.

### 7. minor: the CT stand-in is checked on one small draw of one cell

- **Location.** `test_the_continuous_time_cells_read_what_a_full_fit_reads` (CF1, n = 500,
  seed 11).
- **Problem.** The readings of 13,000 CT keys rest on `ct_fit` matching a full fit. The
  equivalence is argued (one-member libraries, `record.clocks` built from the same
  `cap_fits`), but it is checked once, on CF1's libraries only and at a quarter of the study's n.
  The stand-in also bypasses whatever a full `fit` refuses after `_cap_fits`, so a key the shipped
  fit would refuse is read anyway.
- **Fix.**
  - Have P0 (or a one-off recorded check) run `ct_standin_matches` at n = 2,000 on a few keys of
    each CT cell: CF1, and CF2 to CF4 with `CoxWithout`. This needs a cell argument on
    `ct_standin_matches`.
  - Say in the docstring that a full fit's later refusals are not applied, or catch them by
    running the full fit on that subset.

### 8. minor: the primary sanity row is gated but not piloted

- **Location.** `primary_rows`, `STUDY.margins = Margins()`.
- **Problem.** The primary row is gated by the registry margins: standardized bias ≤ 0.25 SD,
  coverage floor 0.90 and SE-ratio band 0.80 to 1.20. Its LTMLE regresses the continuations with
  `LinearRegression`, which is a misspecified Q, so its influence-curve SE can be conservative by
  an unknown amount. P0 does not fit it.
- **Fix.** Add 100 to 200 primary fits to P0 (about 15 core-minutes) and record the SE ratio and
  the coverage. If the SE ratio is near the band edge, change the pseudo-learner before the
  declaration, not after.

### 9. minor: P0 should report M4 rates; CT M4 may sit near its ceiling

- **Location.** `summarize` in the pilot; `BASELINE_HISTORY`; the CF2-CF4 laws.
- **Problem.**
  - **LD.** The wrong per-node logistic on `(W, A)` is close to the coarse hazard, and P0 reads
    M4-LF* at 0.00 to 0.09.
  - **CT.** The wrong pooled Cox without L, with linear `k` and `s_k`, is not the coarse
    intensity: survivor and visit selection on L changes the L mix by segment. `A@0`, which
    `BASELINE_HISTORY` keeps, is also a proxy for L(0), because A(0)'s logit reads 0.8·L(0).
  - **Consequence.** M4-CF* may reject well above 0.05. That is a legitimate red under the
    declared reading, but it is foreseeable. P0 already records `m4_*` on every power key, and
    `summarize` does not report them.
- **Fix.** Add the M4 rates of the selected candidate to `p0-summary.json`, so the narrowing
  is known before the run (no threshold moves).

### 10. nit: LC sits exactly at the per-step minimum

- **Location.** `CLUSTER_SIZE = 10`, `N = 2000`; `_pit.LOCAL_MIN_ROWS = 200`.
- **Problem.** There are 200 clusters, so the per-step test runs at its minimum, with 100 test
  clusters. Any change to n or the cluster size withholds LC's per-step reading, which counts as
  a rejection.
- **Fix.** Assert `N // CLUSTER_SIZE >= LOCAL_MIN_ROWS` in the design test.

### 11. nit: M2 assumes one step row per gap in the same order

- **Location.** `visit_not_reset`.
- **Problem.** The lexsort pairs `history[:, 0]` (step rows) with `group` (paths). The two have
  equal length and order only because `_clock_rows` builds both from `visit_rows`.
- **Fix.** Assert `clock.history.shape[0] == clock.before.size` and
  `np.array_equal(clock.step_group, clock.group)` in `visit_not_reset`.

### 12. nit: the pass-probability statement uses a common size

- **Location.** `family_pass_probability` and its docstring.
- **Problem.** The fitted size cells read 0.00 to 0.02 (P0), so the family-wise risk is the
  oracle readings', and the docstring's "0.9999 each" hides that.
- **Fix.** Report the family probability with the fitted readings at 0.02 and the oracle readings
  at 0.05, 0.055 and 0.06. Over the 12 oracle size readings it is 0.999, 0.921 and 0.27.

## Verdict

**Amend, then run.** Findings 1 and 2 must be fixed before the declaration: as written, the run
is certain (LC) or likely (LF6) to report defect suspects for behaviour the design intends.

- **Finding 3** is a docstring and accounting change that goes with them.
- **Finding 4** adds the true-intensity route through `_clock_rows`, as a cell or at least as a
  witness. It closes the one shipped component the binding oracle does not exercise.
- **Finding 5** costs about an hour of oracle keys. It turns the oracle gates from a coin
  near 0.055 into a known quantity.
- **Findings 6 to 12** are cheap and can ride along.

The laws, the learners' containment of the truth, decisions 1 to 6, the mutations and the seeds
are otherwise sound. P0 can continue: none of these findings moves a P0 key or its rule. Findings
5, 7, 8 and 9 add groups or fields to P0's summary.

## Remediation (cleverly-tmle `claude/x131c` 041a383f)

| finding | disposition |
| --- | --- |
| 1 blocker | adopted: `Cell.null` is false for LC's `_unit` readings, which are a descriptive contrast; design test pins the verdict "reading" at a high rate |
| 2 blocker | adopted: LF6's censoring clock is `descriptive`; its readings carry no verdict |
| 3 major | adopted: the docstring declares the defect-suspect rule (fails the summary, blocks that clock's rule until diagnosed) and its probability at a true rate of 0.05 (below 0.001), so the family-wise number does not move; the L1 readings stay recorded under that rule |
| 4 major | adopted: cell CO2 runs the shipped clock pass through `ct_fit` with `TrueIntensity` learners (each cause half the combined death rate); a design test matches its paths to CO1's on one draw at n = 1000 (through within 0.01, residuals within 0.02, fired and histories equal) |
| 5 major | adopted: P0 screens LO1, CO1 and LC at 3,000 keys and CO2 at 1,000; the stop rule is declared in the pilot module before the screen is read (an oracle reading with Wilson upper above 0.075 holds the declaration for diagnosis; nothing moves to pass) |
| 6 minor | adopted: `gates.csv` counts each CT cell's keys with a visit cap below `VISITS`; such keys are read as they are |
| 7 minor | adopted: P0 checks the stand-in against a full fit on one n = 2000 key of each of CF1 to CF5; the docstring states that the stand-in skips refusals a full fit raises after its nuisance fits |
| 8 minor | adopted: P0 fits 200 primary keys and reports bias, coverage and SE ratio |
| 9 minor | adopted: the P0 summary reports each candidate's M4 rates |
| 10 nit | adopted: design test asserts 200 clusters at the per-step minimum |
| 11 nit | adopted: `visit_not_reset` asserts one step row per gap |
| 12 nit | adopted: the declaration states the family-wise pass probability at the oracle readings' screened rates |
