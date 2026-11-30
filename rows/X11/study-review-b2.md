# X11 (b2)(1) study design review: `learned-regimen-ltmle-three-node`

Reviewed: cleverly-tmle `claude/project-thread-kw0z0u` at `a663c2e3` (`/home/user/cleverly-tmle`),
plan `rows/X11/plan-b2.md` rev 8 section 5, `rows/X11/impl-notes-b2.md` and the pilot in
`rows/X11/scripts/b2-pilot/` (plans `406d4755`), against `guide/studies.md`,
`guide/process.md` and `guide/step-prompts.md` section 7.

**Verdict: amend, then run.** The law, truths, harness and controls are sound. The truth
integrator matches breakpoint-free adaptive quadrature to 1e-10, and a Monte Carlo of 2·10⁶ draws
within 1.7 SE, at fitted fold rules. Every control sits far from its positive. The SE-ratio
dispersion that the sizing assumes (c = 1.069) is larger than the pilot's (c ≈ 1.02), even at a
Kish size of 25 to 40. Two things need fixing before the run costs 20 to 24 CPU-hours:

- The `conservative_coverage` cell has a predictive pass of only about 0.67 at its declared
  2,000 draws. After a red there, buying more replications is not allowed.
- The pinned pilot coverage readings measure a symmetric identity-scale Wald interval. The run
  gates the reported interval, which is range-logit.

The counts do not move, but the design test sizes on a statistic that the verdict does not read.

Counts: **0 blocker, 2 should-fix, 4 minor, 5 nit.**

Every fix below leaves the law, the learners, the cells and the verdict rules unchanged. S1 may
change `COVERAGE_REPLICATES`, which changes the declaration. S2 changes pinned readings only.

## Gated cells at a glance

Pass probabilities are computed with the design test's own helpers
(`tests/unit/test_learned_regimen_ltmle_design.py`). The coverage readings are the
range-logit readings of S2. The calibration readings use C_FIT = 1.069.

- **Predictive**: carries each arm's pilot error.
- **Plug-in**: treats the pilot readings as known.
- **Smallest cell**: the smallest per-fit group the cell's rule learning reads.

| cell | draws | predictive pass | plug-in pass | control margin | smallest cell |
| --- | --- | --- | --- | --- | --- |
| primary `three_node` | 1,200 | > 0.999 | > 0.999 | n/a | node-3 stratum ≥ 150 training rows with probability ≥ 0.99 |
| `interval_calibration` positive | 7,200 | 0.950 (0.963 at the pilot's c = 1.023) | 0.9998 | shrunken 0.812, noise 0.751 against 0.93; each control passes with probability > 0.9999 | as primary |
| `conservative_coverage` (`squared_w1_three_node`) | 2,000 | **0.671** (bias 0.996, floor 0.91, control ceiling 0.795) | 0.969 | control 0.89 against 0.92 | as primary |
| `targeting_necessity` `squared_w1_three_node` | 1,200 | 0.988 | ≈ 1 | control bias 4.65, displacement 3.20 | as primary |
| `targeting_necessity` `three_node` | 1,200 | > 0.9999 | ≈ 1 | control bias 1.06, displacement 0.90 | as primary |
| `fold_locality` | 1,200 (2,400 fits) | 0.997 | ≈ 1 | control bias 4.84, displacement 6.28 | about 320 validation rows per fold; node-3 strata of about 15 to 40 rows (one-class in 9 of 400) |

Across the gated families, the chance of at least one false red is **about 0.37 by the
predictive model** and 0.03 by the plug-in. Without `conservative_coverage` it is 0.064. The
design test computes neither family product.

## Should-fix

### S1. `conservative_coverage` is sized at target on a 400-draw pilot, and its predictive pass is 0.67

- **Where.** `learned_regimen_ltmle_three_node_properties.py` (`COVERAGE_REPLICATES = 2_000`).
  `test_learned_regimen_three_node_design.py::test_the_coverage_count`. Plan section 5,
  "Sizing".
- **What goes wrong.**
  - The plan sizes every count by the predictive rule. The code uses the at-target rule for this
    cell: bias 0, coverage 0.95, and the control at its plug-in pilot reading. Its fallback is
    `guide/studies.md`'s rule for *calibration budgets across arms*, where a few-hundred-draw
    pilot leaves the SE-ratio SD near half the band. This cell has no SE-ratio gate. Its legs are
    a coverage floor and a control ceiling.
  - On its own 400-draw pilot, the predictive pass is 0.737 (0.671 with the range-logit
    coverage of S2). By draw count:

    | draws | predictive pass |
    | --- | --- |
    | 2,000 | 0.67 |
    | 2,400 | 0.71 |
    | 3,200 | 0.76 |
    | 4,000 | 0.80 |
    | 8,000 | 0.88 |

  - The binding leg is the **control**. Its pilot coverage at SE × 0.8 is 0.89 on 400 draws
    (SD 0.016), only 0.03 below the 0.92 ceiling. At 2,000 draws the ceiling leg passes as
    follows:

    | true control coverage | ceiling pass |
    | --- | --- |
    | 0.890 | 0.976 |
    | 0.895 | 0.90 |
    | 0.900 | 0.72 |
    | 0.905 | 0.43 |

  - The positive's floor is the second leg. At a true coverage of 0.940 it passes 0.81. At
    0.935 it passes 0.49. The pilot reads 0.9475 ± 0.011.
  - A red in either leg reads "defect suspect" under the declared red-cell reading. It blocks
    G66. It cannot be cured afterwards by adding replications (guide, "Never game").
  - The sibling study sized the same cell on a 4,000-draw pilot.
- **Remediation.**
  - Recommended: extend the `squared_w1` pilot by 1,600 draws under a new label (about 1,600 ×
    5 s ≈ 2.3 CPU-h, about 40 minutes wall on 4 cores). Then re-size by the predictive rule, as
    plan section 5 says. If the readings hold, a 2,000-draw pilot gives 0.911 at 2,000 draws,
    0.946 at 2,400 and 0.961 at 2,800, so the expected count is 2,400 to 2,800 (+400 to 800
    fits).
  - Alternative: keep 2,000 draws, amend plan section 5 to declare the at-target departure
    with its 0.67 predictive pass, and accept that risk in writing.
  - Either way, add the family product to the design test.

### S2. The pinned pilot coverage reads a symmetric Wald interval, but the run gates the reported range-logit interval

- **Where.**
  - `rows/X11/scripts/b2-pilot/readings.py` (`calib`: `np.abs(err) <= z * se`).
  - `PILOT` in `test_learned_regimen_three_node_design.py`, which pins `coverage` 0.949 and
    0.9525.
  - The run's `covered` column is `low <= truth <= high` from `reported_inference(estimate)`
    (`learned_regimen_ltmle_three_node.py` `_primary`; `properties.replicate_row`).
  - `estimate.plugin_interval` is the range-logit interval on the scaler's [0, 1] range. On a
    fresh fit (seed 777031) it read [0.857114, 0.929248], against Wald [0.863088, 0.934403].
    `expit(logit(psi) ± 1.96·se/(psi(1 − psi)))` reproduces it to every printed digit.
- **What goes wrong.** The sizing is computed on readings of a different interval from the one
  the verdicts read. Recomputed from `pilot.jsonl` (99% exact intervals):

  | arm | Wald coverage (pinned) | range-logit coverage (gated) | miss below / above, Wald | miss below / above, range-logit |
  | --- | --- | --- | --- | --- |
  | `three_node`, 2,000 draws | 0.9490 | **0.9605** (0.948 to 0.971) | 1.05% / 4.05% | 1.95% / 2.00% |
  | `squared_w1_three_node`, 400 draws | 0.9525 | **0.9475** (0.912 to 0.972) | 2.00% / 2.75% | 2.50% / 2.75% |

  The calibration count stays 7,200 (predictive 0.9503), and the at-target coverage count stays
  2,000 (plug-in 0.969). The coverage cell's predictive pass falls from 0.737 to 0.671 (S1).
  The control readings (0.8845, 0.89) are right as pinned, because `control_row` and
  `calibration_controls` rebuild a symmetric Wald interval (but see m3).
- **Remediation.**
  - Read coverage in `readings.py` on the reported interval: the range-logit interval from
    `psi` and `se`, or store `ci_lower` and `ci_upper` in future pilot rows.
  - Re-pin `PILOT` (`three_node` coverage 0.9605, `squared_w1_three_node` 0.9475), and re-pin
    the pass values the tests assert (0.951 becomes 0.950, and 0.976 becomes 0.969).
  - Update the pilot paragraph of `impl-notes-b2.md`.

## Minor

### m1. The red-cell reading leaves a 5% high-side calibration red with no route

- **Where.** Plan section 5, "Red-cell reading". `guide/studies.md`, "Red cells".
- **What goes wrong.** The calibration ratio's predictive law at 7,200 draws is about
  N(1.015, 0.019²). A red row happens when the estimate leaves [0.953, 1.047]. It falls below
  that range with probability 0.0006 and above it with probability **0.048**. A high-side red
  has an interval of about [1.024, 1.071]. That interval excludes 1, so the row is not a
  finite-sample red. The plan declares no conservative reading, so the row is a defect suspect.
  The theory (JCI Cor 3: the curve omits D_g and is conservative under a correct g) predicts
  exactly that direction. A diagnosis that finds no defect then has no declared ending. The
  guide allows the conservative reading only on a pilot that places the departure. Here the
  pilot reads 1.015, with a 99% interval of about 0.973 to 1.057, so it does not.
- **Remediation.** State the 4.8% chance and its route in plan section 5 before the run.
  - Either: declare that such a row is diagnosed against the oracle SE and the omitted D_g
    term, and published red under `reporting` with an owner row if no defect is found.
  - Or: if the row thread judges that the pilot does place the departure, declare the
    conservative reading with the designed chances the guide requires.
  - Also replace the stale "no pilot places a departure on the conservative side yet" with the
    pilot's reading.

### m2. The integrator is checked against `quad` only at the optimal rules, not at a fitted sequence

- **Where.** `test_learned_regimen_three_node_harness.py::test_the_integrator_matches_quad_at_the_optimal_rules`.
  Plan section 5 says "at two W1-reading triples".
- **What goes wrong.** Every replicate's truth integrates fitted rules. At nodes 1 and 2 these
  are clipped cubic contrasts, with 17 to 21 breakpoints per W2 level and possible flat ties at
  a clip. The one `quad` check reads the optimal rules, and it passes `quad` the integrator's own
  breakpoints. My probe (folds 0 and 3 of seed 777001) agreed to 1e-10 with breakpoint-free
  `quad` (`limit=2000`) and with the integrator. The Monte Carlo agreed within 1.7 SE and 1.5 SE.
  So the instrument is right, but the committed test does not show it.
- **Remediation.** Add a breakpoint-free `quad` check at one fold's fitted rules from the
  `declared` fixture, to 1e-8. That makes the plan's two W1-reading triples.

### m3. The `conservative_coverage` control reads a different interval from its positive

- **Where.**
  - `properties.draw_rows` gives the control the identity-scale `control_row`:
    `estimate ± CRITICAL × 0.8 SE`.
  - The positive's `covered` reads the reported range-logit interval.
- **What goes wrong.** The control is meant to show that the coverage gate detects a 20% SE
  shortfall *in the interval the positive reports*. It does so for a symmetric Wald interval
  instead. On this pilot the two agree: 0.890 both ways for `squared_w1`, and 0.8845 against
  0.8845 for `three_node`. So no verdict moves, but the control does not test the gated
  interval. The sibling study has the same construction.
- **Remediation.** Either build the control's interval as the range-logit interval at SE × 0.8
  (logit centre, same scaler), or state in the page and in G66's limits that the control reads
  the symmetric Wald interval.

### m4. G66's limits must disclose the regime the pass was measured in

- **Where.** `SUPPORT_ROWS` comment in `learned_regimen_ltmle_three_node.py`. The G66 limits
  are written at registration.
- **What goes wrong.** Every fit raises `SparseInfluenceWarning`. My probes read:

  | probe | Kish | influence-curve kurtosis | skewness | Edgeworth loss |
  | --- | --- | --- | --- | --- |
  | 3 fits | 25 to 36 | 88 to 101 | about −8 | 0.004 to 0.007 |

  The warning tells the user "the Wald interval may under-cover". About 300 to 360 rows follow
  the learned triple and stay observed (2 fits).

  A pass would license `wald` in exactly this regime. It holds because the reported interval is
  range-logit, whose tails balance (2.0% and 2.0%). The identity-scale Wald misses 1.05% below
  and 4.05% above on 2,000 draws, each about 4 SE from 2.5%.

  As drafted, the limits say nothing about either point. A reader of G66 cannot tell that the
  validated interval is the range-logit one, or that a one-sided or identity-scale use is not
  covered.
- **Remediation.** Add a limits sentence at registration covering three points:
  - the Kish range and the warning on every fit;
  - which interval was validated;
  - the per-side miss rates.

  Publish the per-side miss rates of the primary and calibration positive as reported (not
  gated) readings.

## Nits

- **n1.** `PILOT_LABELS` in the design test checks labels 20271961 to 20271963 only. The
  positivity label 20271965 (100 draws) and the noise generator 20271964 in `readings.py` are
  not checked. I checked both words of each of the 100 positivity draws: no clash with the
  644,252 declared sample seeds, and neither label is a registered record seed. Add 20271965 to
  the test, with the draws it drew.
- **n2.** Neither the pilot rows nor the notes record the cleverly-tmle commit the pilot ran
  on. It predates `OutcomeLogistic` (`aee21388`, not `a663c2e3`). The notes' bit-for-bit
  reproduction of draw 28 covers that, but name the commit.
- **n3.** Plan section 5 still gives the pre-pilot expectations: calibration "near 9,200",
  coverage "near 2,400", 15 to 20 CPU-hours. It also says pilots of 400 each, and the
  "yet" sentence (m1). The plan holds only its current revision, so bring these to the declared
  7,200, 2,000 (or S1's count) and the 2,000-draw extension.
- **n4.** The 24 CPU-hour budget takes 5.63 s per fit from 5 processes on 4 cores. That is wall
  time per fit under 1.25× oversubscription. A single-process fit with its harness took 4.8 s
  here, so about 20 CPU-hours. This is harmless for placement because the first-checkpoint rate
  check applies, but say which figure the brief uses.
- **n5.** `OutcomeLogistic` would silently turn a one-class stratum in a *positive* fit into a
  constant. Under plain `LogisticRegression` that fit would fail. At n = 3,200 this is
  practically unreachable, because strata hold at least 150 training rows. Still, a harness
  column that counts fallback hits per fit would make any such fit visible.

## The departures from plan section 5

| departure | judgement |
| --- | --- |
| label `squared_w1_three_node` (learner key `squared_w1`) | sound. Plan rev 8 states it. The cell suffix `__declared` for the positive follows the sibling convention |
| `OutcomeLogistic`, the one-class fallback | sound. It equals `LogisticRegression` whenever both classes are present (draw 28 reproduces to the bit). Only the locality control meets it: 9 of 400 fits, whose control error (mean 0.117) matches the other 391 (0.120). The longhand uses the same learner, so rule L4 and the control's truth stay consistent. See n5 |
| calibration count by the predictive per-cell rule on a 2,000-draw pilot | sound. The at-target count on the first 400 (2,800) had a plug-in pass of 0.893, under 0.90, so the guide required the extension. The extension (1.0150) agrees with the first 400 (1.0153). At 2,000 draws the predictive SD (0.017) is well inside the band, so the predictive rule applies: 7,200 draws at 0.950. Measured c = 1.023 gives 0.963 |
| coverage count by the at-target rule | unsound as a gate sized for 0.95: see S1 |
| necessity labels on their own draws, not read off the primary | sound (distinct seeds per cell). It costs 2,400 fits that the plan allowed to be shared |

## Checks that passed

- **Design and harness tests.**
  `pytest -q -n 4 --dist loadgroup tests/unit/test_learned_regimen_three_node_design.py tests/unit/test_learned_regimen_three_node_harness.py`
  gave 36 passed in 133 s. This covers the limit readings and gates, the declared n, positivity,
  the cells, the seeds and the sizing.
- **Pilot readings.** `readings.py` on `pilot.jsonl` reproduces every pinned value: ratio
  1.01526, bias 0.003521, coverage 0.949, controls 0.812208 / 0.8845 and 0.750938 / 0.856,
  necessity 1.060941 / 0.90485 and 4.646931 / 3.202189, locality 4.835062 / 6.280534,
  `squared_w1` 0.980622 / −0.045391 / 0.9525 / 0.89, and 5.6345 s. The rows hold 2,800 fits.
  None failed, there were 0 solver warnings, and rule L4 held on 3,200 of 3,200 rows in every
  fit.
- **SE-ratio dispersion against the sizing model.** A bootstrap of mean(SE)/SD(error) on the
  pilot gives c = sqrt(2R)·SD:

  | arm | draws | c |
  | --- | --- | --- |
  | `three_node` | 2,000 | 1.023 |
  | `three_node` (first 400) | 400 | 1.024 |
  | `three_node` (extension) | 1,600 | 1.022 |
  | `squared_w1_three_node` | 400 | 0.886 |

  All are below C_FIT = 1.069, so the sizing is conservative in c. The error kurtosis is 3.00.
  The SE's coefficient of variation is 0.081, and corr(|error|, SE) is −0.03. The t-statistic
  kurtosis is 3.5. A Kish size of 25 to 40 does not show up in the dispersion the gate reads.
- **Truth integrator at fitted rules.** At folds 0 and 3 of a fresh fit (seed 777001), the
  integrator, breakpoint-free `quad` and `quad` with breakpoints agree to 1e-10 (0.8736266622
  and 0.8753874312). The Monte Carlo of 2·10⁶ draws reads 0.873778 ± 0.000090 and
  0.875527 ± 0.000090.
- **Harness and rule L4.** The longhand reads the rule along each row's own learned path, on
  all n rows of every fold. The exactness gate is relative 1e-8. `HarnessMismatch` is not
  recordable, so a mismatch stops the run. There were 0 mismatches in 2,800 pilot fits and 22
  smoke rows, and the library and the longhand fit the same scikit-learn models on the same
  arrays. The validation-row control's truth integrates its own rules, fallbacks included.
- **Positivity.** 0 of 100 fits truncate per learner (label 20271965). The largest weights,
  43.8 and 77.0, are under the 100 bound. Truncation would in any case be default behaviour
  inside G66's key.
- **Seeds.** Record seeds 20271971 and 20271972 are unused elsewhere. Pilot labels 20271961 to
  20271963 and the positivity label 20271965 clash with no declared sample seed and no record
  seed. The study's own sample seeds are distinct and disjoint from every other X11 study's.
- **G66 key.** The node count is in the key (`_support_rows.py`: "its node count is the length
  of the treatment axis"), so G66 is distinct from G47. `squared_w1` misspecifies the
  estimator's own regressions below the last node as well as the rule learning, because
  `pseudo_learner` feeds both (`learned.py`, the fold recursions). So `conservative_coverage`
  measures what G66 will claim for it.
- **Fit time.** A single process took 4.8 s per fit with its harness (2 fits).

Probe scripts (seeds 777001 to 777032, none declared or pilot):
`/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/` (`disp.py`,
`cov.py`, `cov2.py`, `resize.py`, `probe.py`, `follow.py`, `ci.py`, `seeds.py`).

## Remediation (plan rev 9, cleverly-tmle `8043c543`)

| finding | action |
| --- | --- |
| S1 | Done as recommended. Label 20271966 added 1,600 `squared_w1` draws (no failure, no solver warning, rule L4 on every row). On the 2,000 pooled draws the arm reads ratio 0.982, bias -0.044, coverage 0.941 (range-logit) and control coverage 0.8725, so the readings moved: the positive's floor now binds, not the control. The predictive per-cell rule gives **4,800** (0.958), not the 2,400 to 2,800 expected. `test_the_coverage_count` recomputes it, and `test_the_family_pass` pins the gated family's product at 0.907. At 4,800 the record seeds 20271971/72 drew 2 sample seeds of another X11 study, so the record moved to 20271989/90, and `test_the_first_seed_candidates_were_refused` pins the nine refused pairs. |
| S2 | Done. `readings.py` reads positives on the range-logit interval (checked against 1,600 recorded intervals to 2e-16) and controls on Wald. `PILOT` pins 0.9605 and 0.941; the calibration pass is pinned at 0.950. |
| m1 | Done. Plan section 5, "Red-cell reading", states the 0.048 high-side chance and its route: diagnosis against the oracle SE and the omitted $D_g$ term; a defect is fixed and rerun; with none, the row publishes red under `reporting` with an owner row and no green row. The stale "yet" sentence is replaced by the pilot's reading. |
| m2 | Done. `test_the_integrator_matches_quad_at_a_fitted_fold_sequence` checks one fold's fitted rules against `quad` to 1e-8. |
| m3 | Disclosed, not rebuilt. Plan section 5, "Intervals the cells read", and the G66 limits (plan section 7) state that the controls read Wald at SE x 0.80. On 2,000 draws per arm the two intervals agree (0.8845 both ways; 0.8725 against 0.873). The three-node module could build a range-logit control on its own; it keeps the two-node construction so that the two studies' controls read alike, and disclosure suffices while the intervals agree (repeat review n4). |
| m4 | Planned for registration: plan section 7 lists the limits sentence (warning and Kish range, the validated interval, per-side miss rates as readings). The pilot's per-side rates are in `impl-notes-b2.md`. |
| n1 | Done. `PILOT_LABELS` holds 20271965 and 20271966 with their draws. The noise generator 20271964 seeds a normal vector, not a sample. |
| n2 | Done. `impl-notes-b2.md` and plan section 5 name `aee21388` and `a663c2e3`. |
| n3 | Done. Plan section 5's pilot, sizing table and budget give the declared counts. |
| n4 | Done. The brief uses 4.27 s per fit from label 20271966 (4 processes on 4 cores): 18,000 fits, about 21 CPU-hours. |
| n5 | Not adopted. At n = 3,200 a positive fit's node-3 strata hold at least 150 training rows with probability at least 0.99 (design test), and on a probe draw (n = 3,200, seed 4242) the eight observed node-3 strata hold 201 to 460 rows with outcome means 0.32 to 0.74, the smallest minority class 67 rows. A one-class stratum in a positive fit is practically impossible, so a counter would read 0 in every one. In the locality control, where the fallback is reached, both the fit and the longhand use it and the control's truth integrates the same rules. |
