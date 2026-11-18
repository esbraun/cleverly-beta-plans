# Fix-9 `mtp-density-tails`: study design review

Reviewed at cleverly-tmle `b053ebca` (worktree `/tmp/claude-0/fix9-dr`, `PYTHONPATH=src`), against
plan rev 3.4 (5.1, Table 5b), `study-cells.md`, `guide/studies.md` and the repo's
`method-benchmarking.md` and `testing-strategy.md`. Probes and their outputs are in
`rows/Fix-9/probes/design-review/` (each `out_*.txt` is the output of the script of the same stem).

## Verdict: fix then run

The laws, truths, routes, controls and the 16 clause bindings are sound. B and U use a shift of 1,
which is correct: the plan's 1.2 in 5.1 is a typo. Every control fails its clause with power near
1. That holds for the DR controls at the measured biases (deviation d). The design test, the
property differential and the declared-rule tests pass.

The sizing is not sound. Three gated pass probabilities are overstated: G's 20,000 `ic_gap`
clause, the classifier arm on S, and C's fall clause. So the whole-study chance of a false red is
well above the declared 0.18, and the red-cell reading gives a non-calibration red no exit. One
reported guard, the booster ceiling, cannot fire as coded, and the ceilings must be frozen before
the booster pilots see data. The declared run as listed would not fit on one runner.

**Pilots that may run now:** `calibration_classifier_{G,T,S}`, `calibration_LTMLE`,
`calibration_SDR`, `classifier_*`, `calibration_density_*`, `calibration_dr_*`, `ic_gap_*` and
`logistic_*`. None of them reads the booster ceilings. Each 400-draw calibration pilot is read
under finding 5's stopping rule. Hold `boosting_*`, `stacked_*` and `learned_*` until finding 1
is fixed. Add the 20,000 tail label of finding 2 before reading the `ic_gap` pilots.

## Counts

| severity | count |
| --- | --- |
| blocker | 1 |
| major | 7 |
| minor | 7 |
| nit | 3 |

## Tests run

| command (worktree, `PYTHONPATH=src`, `OMP_NUM_THREADS=1`) | result |
| --- | --- |
| `pytest tests/unit/test_mtp_density_tails_study_design.py` | 30 passed, 5 skipped (the pilot tests, no `pilot.csv.gz`) |
| `pytest -n 2 tests/canonical/property_differential.py -k mtp_density_tails` | 81 passed |
| `pytest -n 2 tests/unit/test_study_provenance.py tests/unit/test_property_failures.py tests/unit/test_declared_run.py` | 630 passed |
| `pytest tests/unit/test_method_evidence.py -k "TestDeclaredRules or TestPropertyDifferential"` | 10 passed |

## Gated cells

Each "review" figure gives the probe that produced it.

| gated cell | declared pass | review estimate | control and its power | smallest cell |
| --- | --- | --- | --- | --- |
| density calibration G, T, C | 0.9975 each | G: 80 of 80 simulated studies pass at R = 3,200 (`s_tails.py`) | shrunken SE and noise, derived: about 1 | n = 2,000, in sample |
| density DR G, T (n = 8,000) | 0.9975 each | not re-simulated | both wrong, as built (TMLE): G z = +1.96, coverage 0.467; T z = +1.82, coverage 0.550 (60 draws each). Pre-fix, G: z = -1.60, coverage 0.620 (300 draws). Power above 0.9999 at R = 1,000 for each (`dr_controls.py`, `passprob.py`) | n = 8,000 |
| classifier G, T | 0.9975 each | pilot decides | G: derived controls (finding 6) | 5 folds of 400 |
| classifier S | 0.9975 | **0.91** [0.84, 0.96]: 73 of 80 oracle studies pass (finding 3) | none | 5 folds of 400 |
| `LTMLE`, `SDR` on `ate_regimen[up vs natural]` | 0.9975 each | pilot decides | `LTMLE`: derived controls | 5 folds of 400 |
| `ic_gap` G | fall 1.0, 2,000 bound 1.0, 20,000 clause 0.980 | 20,000 clause **0.74** (1 of 135 draws above 0.10; finding 2) | pre-fix: 2,000 median 0.35 vs 0.10; fall 1.39 vs 0.6 | 2,000 |
| `ic_gap` T | 1.0, 1.0, 0.936 | 1.0, 1.0, 0.982 (plug-in, 15 draws) | pre-fix 2,000 median 0.073 vs 0.05 (smallest of 6 draws 0.066) | 2,000 |
| `ic_gap` C | 1.0, 1.0, 0.999 | fall **0.917**, 1.0, 1.0 (40 and 15 draws) | pre-fix 2.46 vs 0.10; at 20,000 2.47 to 2.58 vs 0.10 | 2,000 (1 to 6 far rows) |
| `ic_gap` B | 1.0, 1.0, 0.987 | 1.0, 1.0, 0.999 | pre-fix 0.092 vs 0.04; at 20,000 0.037 to 0.110 vs 0.03. Support ignored at 20,000: 1 of 3 draws above 0.03 (the clause reads the maximum of 30). No row break: 234 vs 0.04 | 2,000 |
| `ic_gap` U | 1.0, 1.0, 0.996 | 1.0, 1.0, 1.0 | pre-fix 0.305 vs 0.04; at 20,000 0.29 to 0.48. Support ignored: 0.051 to 0.270 vs 0.03. No row break: 8.6e4 | 2,000 |
| `cluster_warning` C (at least 26 of 30) | 0.977 | 0.977 | gap disabled: 1.0 | 20,000 |
| `cluster_warning` G and T (at most 6 of 220) | 0.961 | 0.961 | eager: passes with 4e-9 | 2,000 |
| whole study | 0.825 predictive, 0.897 plug-in | about **0.56** (finding 4) | | |

`passprob.py` reproduces the declared figures: arm 0.9975, ten arms 0.9753, cluster 0.9774 and
0.9609, `ic_gap` family 0.9008 predictive and 0.9790 plug-in, and the whole study 0.8252 and 0.8967.

## Findings

### 1. Blocker: the booster ceiling guard is recomputed from the draws it judges

`test_mtp_density_tails_study_design.py:548-560` reads the `boosting_<law>_n2000` pilot rows. Those
rows are the reported booster cells themselves: `regenerate.py` lists the reported cells as
`pilot.csv.gz` labels. The test rebuilds Table 5b's posterior from those same 20 draws and asserts
`ceiling <= 20`, which always holds. A 0.95 predictive quantile computed from `k` of 20 is never
below `k`, so the guard "if the 2,000 draws above 1.0 exceed the ceiling, reopen the grid"
(`regenerate.py:68-71`, plan 5.1) can never fire. As declared ("recomputed from the pilot") it would
be set after the data are seen. The same test also asserts `value >= 0.5` for G, C, S and U
(line 559). A breach-heavy pilot would then fail the design test, and no route is declared for that
outcome: the reading is reported, and its breaches go to the signature.

Remedy (changes the declaration): freeze the ceilings at the probe values (G 3, T 6, C 2, S 2, B 8,
U 4, from probe counts that predate these draws). Make them module constants and commit them
before any `boosting_*`, `stacked_*` or `learned_*` label runs. Have code compare each law's count
with its frozen ceiling (finding 7). Drop the `>= 0.5` assertion, or state its route in
`regenerate.py`.

### 2. Major: G's 20,000 `ic_gap` clause has a rare-event tail that the lognormal model misses

The clause requires every one of 30 draws at or below 0.10. On 15 fresh draws (`ic_gap_pos.py`), one
draw read **0.1206**. `g20k_outlier.py` shows the cause. The grid put the sample maximum
(A = 7.901) alone in a one-row end bin [7.775, 7.901], beyond an empty bin [6.892, 7.775]. That row
reads `r_n` = 1.55 against `r0` = 14.57 with a residual of +2.83, and it carries 99% of the squared
gap. A second draw read 0.069 through the same mechanism.

This is the behaviour plan 2.5 states ("the price is paid at that row alone"; one thin bin in 20
draws on G at 20,000). The per-draw bound still turns it into a red row. On 120 more draws
(`g20k_rate.py`), 5 had a one-row end bin and none exceeded 0.10; the largest was 0.067. Over
1 exceedance in 135 draws, the clause passes with **0.74** (Jeffreys predictive; 0.80 plug-in),
against the declared 0.980 and the 0.90 per-law floor. The lognormal fitted in `gap_pass` (design
test 453-476) to 30 pilot gaps will usually see no such draw and report about 0.98. So the pilot
check would pass a clause that is red about one run in four.

C's fall clause also reads lower than declared: 0.528 against 0.6 on 40 and 15 draws, which passes
with 0.917 by resampling, against the declared 1.0.

Remedy: add a cheap oracle-hazard tail pilot at 20,000 on the gated laws (about 300 draws per law,
2 to 3 s each, about 1 CPU-h). In the design test, compute the 20,000 clause from its exceedance
count with a Jeffreys beta-binomial instead of the lognormal. If G stays below 0.90, the row
decides before the declaration whether the isolated end-bin reading is a defect to fix (code) or
whether the clause needs restating under Eric's rule. The bound stays where it is.

### 3. Major: the classifier arm on S is not sized at target, because law S has heavy tails

The at-target formula `2 Phi(0.07 sqrt(2R) - 2.576) - 1` assumes the SE ratio has SD
`1/sqrt(2R)`. On S, `A = c + 1.5 t_5` and `Q0` holds an `a^2` term, so the influence curve has tail
index 2.5. Its fourth moment, which the spread of both the empirical SD and the mean SE needs, is
infinite. `s_tails.py` simulates an oracle one-step under perfect calibration, with estimate
`mean(D0)` and SE `sd(D0)/sqrt(n)`, at n = 2,000 and R = 3,200, and reads the shared 99%
percentile-bootstrap interval:

- G: 80 of 80 pass; SE-ratio SD 0.0125 (theory 0.0125); widest interval 0.076.
- S: **73 of 80 pass** (0.91, Jeffreys 95% [0.84, 0.96]); SD **0.0206**; mean ratio 0.989;
  widest interval 0.32.

The gated `S_classifier` arm therefore passes with about 0.91, not 0.9975. The ten-arm family drops
from 0.975 to about 0.89, below the guide's 0.95 (Sizing, "Calibration budgets across arms"). The
pilot's `calibration_plug_in` (design test 442-451) uses the same normal SD, so it would not catch
this.

Remedy (changes the declaration): size the S arm by simulation or by bootstrapping its pilot
draws, not by the normal formula. If the family cannot reach 0.95 at any affordable R, gate a
normal-tailed law in S's place (classifier T and G stay) and report S. Decide this before the
declaration. Law S is unchanged.

### 4. Major: a whole-study pass of 0.82 is not acceptable as declared, and the true figure is lower

The guide sets no whole-study floor. It requires 0.90 per calibration cell, a calibration family of
at least 0.95 and power floors (Sizing), and the review template asks for "the probability of at
least one false red" (step-prompts section 7, check 4). The problem is where a false red goes. The
guide's finite-sample route ("goes to `reporting` with an owner") exists only for calibration rows
(Red cells). `regenerate.py:30-33, 41-45` makes a red `ic_gap` row a defect suspect, and gives a red
`cluster_warning` row no disposition. So the declared 0.18, of which about 0.16 comes from the
non-calibration families, is mostly a chance of a red row that has neither an exit nor a rerun
("rerun at most the affected cell, only when the diagnosis points at a code defect").

With findings 2 and 3 the indicative figure is 0.975 x (0.91/0.9975) x (0.74 x 0.982 x 0.917 x
0.999 x 1.0) x 0.977 x 0.961, about **0.56**, from small review samples.

Remedy, with no threshold moved:

- (a) Fix findings 2 and 3, then recompute every clause from the pilot: the GT ceiling at 0 of 220
  pilot draws passes with 0.998, and the C floor at 30 of 30 with 0.992 (`passprob.py`).
- (b) Have the design test compute and state the whole-study designed pass.
- (c) Before the declaration, the coordinator records a decision (a guide matter, one home) on the
  route for a non-calibration gated row that reads red when the diagnosis finds no defect. One
  option is a whole-study floor, which the guide does not yet state, so it cannot be applied
  silently here.

### 5. Major: the calibration extension rule has no stopping rule and an undersized reserve

The plug-in reaches 0.90 at R = 3,200 only when the pilot's SE ratio lies in [0.977, 1.021]
(`passprob.py`). A perfectly calibrated arm with a 400-draw pilot (SD 0.035) falls outside that
range with probability 0.54. Expect 5.4 of the 10 arms to need an extension, and still 3.9 after
the first 400-draw extension. All ten pass first time with probability below 0.001.

`test_each_calibration_arm_passes_with_090_or_is_extended` (design test 479-505) asserts 0.90 and
does not extend. Nothing defines "a confirmed departure" (guide, Sizing), nor when extending stops.
The plan reserves one extension per arm. Two extensions of `SDR` alone cost about 56 CPU-h at the
smoke's 252 s per draw.

Remedy: declare in the design test the extension step (400), a cap, and "confirmed departure", for
example the pilot's 99% SE-ratio interval excluding 1 or its coverage interval excluding 0.95.
Budget the expected extensions. The guide's rule is applied as written.

### 6. Major: the derived controls read the positive draws, against `guide/studies.md:102`

Deviation (b). The shrunken-SE and noise controls on G, `G_classifier` and `LTMLE` are derived from
the positive arm's rows (`mtp_density_tails_properties.py:126`, `calibration_controls`). The noise
draws from its own stream (`efficiency_noise`).

So each control's verdict is a function of the positive's draws:

- The shrunken control's ratio is 0.70 times the positive's. It "passes its clause" unless the
  positive's upper SE-ratio limit exceeds 0.93/0.70 = 1.33, and a positive that far off is
  already red.
- The noise control's ratio is the positive's divided by `sqrt(1 + (s/SD)^2)`.

Neither can make a gate pass for the wrong reason, because the dependence only removes the
controls' power when the positive is grossly red. The repo endorses the pattern
(`method-benchmarking.md:111,115`; 88 property modules use it), and earlier design reviews
accepted it (X6 review C, X91-F, X77). Two caveats. The verdict reads only the SE-ratio clause
(`property_verdicts.py:1284-1287`, `SE_CONTROL_SIDES`), while plan 5.1 says the shrunken control "fails both
clauses". And the guide's rule as written ("Check and control cases get their own cells with
distinct seeds, or the method cannot get a validation-grid row") is not met for these six cells.
The other controls (DR both wrong, pre-fix, the `ic_gap` controls and the cluster controls) do
have their own cells and seeds.

Remedy: the coordinator records a decision before the declaration, because a grid row depends on
it. My recommendation is to keep the derived controls. An own-seed shrunken control is the same
arithmetic on other draws and adds no power. Clarify guide line 102 to say instrument controls
derived by `calibration_controls` qualify, and amend the plan's 5.1 table. The alternative is
own-seed control cells at 1,000 draws, about 48 CPU-h at the smoke's times (classifier G 14.7,
`LTMLE` 33.6).

### 7. Major: no code reads the reported readings or the breach routing

`regenerate.py` declares readings for every reported cell, "a statement the evidence page checks".
These cover the booster tail reading and the three-mark routing, the steps readings, the B and U
support readings, and the classifier DR remainder readings. No code computes them:
`learner_limitation` is read only by the signature control test. The evidence page does not exist
yet. The routing decides whether a breach is a learner limitation or a defect suspect, so reading
it by eye is the guide's "read by code, not by eye" failure in spirit.

Remedy: add `reported_readings(pilot_rows)` in the pilot module. It computes each declared
reading, the frozen ceilings of finding 1 and the signature routing of every breach. Add a fast
test that recomputes it from the committed `pilot.csv.gz`, which the evidence page then cites.

### 8. Major: the declared run as listed does not fit on one runner

`study-cells.md` lists the classifier calibration and classifier DR streams as "declared run".
`RUNNER_PARTS` (`mtp_density_tails_properties.py:601`) splits only the longitudinal streams.
Classifier G, T and S plus the three classifier DR cells cost 47.2 + 54.1 + 44.4 + 6.0 + 6.8 + 8.9
= 167.4 CPU-h at the smoke's times. With the density and `ic_gap` cells the run is about 170 CPU-h,
or 42 h on 4 cores, against one runner's 96 CPU-h (24 h). Plan section 7 had planned about 18
parts, including the classifier arms.

Remedy (brief only): run each classifier stream as a `--parts --streams` part. Each fits under
80 CPU-h whole. Then the declared run reuses the checkpoints. Recompute the parts from the pilot's
times.

### 9. Minor: (a) is a plan typo; the code is right

`tests/mtp_density_tails_law.py` sets `DELTA = 1.0`. `assign` adds one below `u - 1`, and
`fits.policy` is `ModifiedPolicy` p2 with the knee `u(h) - 1`. Plan 1.2's law table (line 230)
says `a + 1`, the probe law `probes/rev3/lawsb.py:14` has `SD, WB, DELTA = 1.2, 2.5, 1.0`, and
`mtp-boundaries` p2 uses `STEP = 1.0`. Plan 5.1 line 1637 ("the row-capped shift of 1.2") confuses
the shift with the SD. The support is right: `pdf` is zero outside `[0, u]`, `r0` adds the held
indicator on `[u - 1, u]`, and `E[r0]` = 0.9992 (B) and 1.0002 (U) by independent Monte Carlo
(`truth_indep.py`). Remedy: correct line 1637.

### 10. Minor: the B and U truths sit about 2 Monte Carlo SEs from quadrature, and S's SD(D0) is 6.6% high

The truths are independent of the estimator: closed forms, no `src/` code, quadrature in the
design test. `truth_quad.py` gives the design test's quadrature value against each module truth:

| law | quadrature minus module truth | in Monte Carlo SEs |
| --- | --- | --- |
| G | +0.0004 | 0.46 |
| T | +0.0005 | 0.57 |
| C | +0.0001 | 0.13 |
| S | +0.0014 | 1.33 |
| B | -0.0027 | -2.01 |
| U | -0.0025 | -2.23 |

G and S match their closed form, 0.7625 and 0.6125. An independent sampler written from the plan's
table (`truth_indep.py`, 2,000,000 draws, scipy distributions) agrees with the quadrature, not the
module, on B (-0.4088) and U (-0.2712). The errors are about 0.04 of a calibration SE, so coverage
does not move. B's and U's 3,200-draw reported rows would show an apparent bias of about 2 MC SEs,
and the 5-MC-SE test tolerance (0.0074) is loose.

S's `EFFICIENCY_SD` of 2.533 is 6.6% above the quadrature value of 2.376 (`s_tails.py`; Monte
Carlo 2.367). The cause is the same infinite fourth moment as in finding 3. It scales only S's
reported ratio errors and `ic_gap`.

Remedy: replace the six `psi0` with the quadrature values, and S's SD with its quadrature value;
tighten the test to quadrature accuracy.

### 11. Minor: (d) the DR controls are powered; the plan's numbers need updating

As built, at n = 8,000 (`dr_controls.py`):

- both wrong (TMLE), G: mean z +1.96 (SE 0.11), coverage 0.467;
- both wrong (TMLE), T: mean z +1.82 (SE 0.14), coverage 0.550;
- pre-fix one-step, G: mean z -1.60 (SE 0.06), coverage 0.620 over 300 draws.

The implementer's 1.83 and 1.69 are one-step limits. Any bias above 0.85 SE gives power of at least
0.999 at R = 1,000 (`passprob.py`). So the both-wrong contrast keeps its power at 1.83 and 1.69 SE,
and at the measured 1.96 and 1.82.

The pre-fix test (design test 296-309) bounds the bias by its lower 95% limit over 20 draws. At a
true bias of 1.6 that limit is about 1.15, so the test passes with room, but it would sit near its
0.85 floor if the bias were 1.3. Remedy: put the measured values in plan 5.1, and use 100 draws in
that test; each costs 0.02 s.

### 12. Minor: the noise control's power depends on the arm's efficiency, and nothing checks it

The noise control is detected only if the arm's empirical SD is below about 2.07 times
`SD(D0)/sqrt(n)`, which gives an upper SE-ratio limit under 0.93 at a ratio of 1. The
longitudinal-mtp classifier-route cell read 0.968 with its noise control at 0.679
(`tests/canonical/longitudinal_mtp/properties.csv`), so the `LTMLE` arm is likely powered. Remedy:
add the check to `TestThePilot`, reading the pilot's SD over the bound for G, `G_classifier` and
`LTMLE`.

### 13. Minor: the signature control does not test the booster's breaches

`test_the_signature_fails_a_broken_reading` (design test 345-351) uses the pooled logistic, on 3
draws. It does not check that those draws are breaches (error above 1.0). The plan asks that the
marks fail "on those breaches". Remedy: run the control with the booster and assert the draws
breach.

### 14. Minor: the stacked pilots do not hang; they are slow, and the lasso is why

Deviation (e). The profile of `stacked_C`, draw 0 (`stacked_profile.py`; `out_stackedC.txt`) gives
these times per call on the pooled design of 27,591 records by 41 columns:

- `HistGradientBoostingClassifier`: 1.5 s;
- `RandomForestClassifier`: 6 s;
- `LogisticRegressionCV(saga, l1, 8 Cs, cv=5)`: **31 to 44 s**, with `n_iter` 268 to 388 of its
  2,000 cap, so it is not stuck at the cap.

The super learner fits each candidate 10 times plus once on the whole fold, so one outer fold takes
about 530 s. The draw takes 5 folds times 2 readings, about 5,300 s (1.5 h), and the lasso is about
80% of it. `stacked_S` (`out_stackedS.txt`, design 32,256 by 43, two processes sharing the machine)
runs its lasso at 80 to 85 s, about 10,000 s per draw. The smoke stopped both runs before the first
draw ended. Rare tail-bin indicator columns standardize to |z| up to 117, which slows saga.

The cells are needed as declared reported readings: the density route's default learner when a
user pins `ratio="density"`. Any change to the library or to the lasso settings would change what
they measure. Remedy: budget about 7 CPU-h (C) and 14 CPU-h (S) for 5 draws each, against the
plan's 7.2 for all four laws, and run them with 4 jobs. The `n_jobs` of `LogisticRegressionCV`
changes nothing statistically, but it does not help when the jobs already fill the cores.

### 15. Minor: the cluster red-cell reading leaves a red G-and-T row without a route

`regenerate.py:41-45`: "a G or T draw that warns is reported with its cluster". This states no
disposition for a red `GT__pooled` row, and "reported" reads as an exit that the guide allows only
for calibration rows. Remedy: state that a red `GT__pooled` row is a defect suspect, diagnosed on
each warning draw's doses. Any finite-sample exit waits for finding 4(c).

### 16. Nit: seeds

Within the study, 62,660 declared seeds are distinct. They cover the primaries, every property
stream at its full count, and every pilot label with one 400-draw extension (`seeds_all.py`). The
cluster cells reuse the `ic_gap` draws, as designed. `SEED` and `RESAMPLING_SEED` are used by no
other record.

Against 1,009,600 primary seeds of the other registered studies, 16 32-bit values coincide. Chance
predicts about 15, and every pair draws a different law, so the coincidence is harmless.
`test_the_seeds_are_distinct` checks only `r < 50`. Remedy: check the full counts, which takes
about 20 s.

### 17. Nit: (c) the DR arms are filed and classified correctly

The density DR arms (`G_dr__wrong_outcome`, `T_dr__wrong_outcome`) are gated positives under the
calibration rule, as plan 5.1 says ("rule: as calibration"). `double_robustness`'s shared rule
reads a bias margin instead (`method-benchmarking.md:198`). The classifier DR cells are reported
(settled). Remedy: rename the plan table's `double_robustness` row to
`interval_calibration (DR arms)`.

### 18. Nit: the design test's family floor and the whole-study figure

`test_the_ic_gap_clauses_pass_with_090_predictive` asserts `family >= 0.85` (line 521), a floor
the plan does not state. No test computes the whole-study pass that `regenerate.py:37-40` declares.
Remedy: state the floor in the plan, and see finding 4(b).

## Not reopened

The settled items were left alone: the estimators and routes, the default flip, the classifier DR
cells as reported at 2,000, gated `LTMLE` and `SDR` on `ate_regimen[up vs natural]`, R = 3,200, and
T and B at risk with the three-mark signature. Finding 3 concerns S's sizing, not the routes.
