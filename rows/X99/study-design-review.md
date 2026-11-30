# X99 study design review: `blip-projection` and `blip-projection-ladder`

Reviewed 2026-11-30, before any cloud pilot or declared run. Code: worktree `/home/user/x99-study`,
branch `claude/x99-study-wt`, head `435da125` (read only). Plan rev 6.4 sections 5 and 6;
`progress.md` "2026-11-30 PR 4a" and "PR 4b"; `guide/studies.md`; `guide/decisions.md`
(2026-11-30 nuisance-learner lines). Checks run: `tests/unit/test_blip_projection_design.py` and
`test_blip_projection_run.py` at `-n 1` (66 passed, 69 s, `PYTHONPATH=src`); the sizing functions
at the rows' declared R; the committed plain pilot re-read; three small reads on the disposable
`smoke` streams (both-wrong limits of the robustness cells, 150 C-untargeted fits, 300 paired
P-is / P-cf fits); the law-Q curve with its pre-node part removed (`design_numbers.eif2`).

**Verdict: fix first.** One blocker (two gated bias readings sized at R = 1,000 against a
0.10 SD margin) makes the declared study fail with probability above 0.9 at a perfect estimator.
Four majors change what the N-sl pilot fits or what the pilots must read, so they belong before
the 78 CPU-h of N-sl pilots. The calibration sizing, the pilot path, the seed streams and the
sharded driver are sound. Counts: **1 blocker, 5 major, 8 minor, 5 nit.**

## What holds

- **Calibration sizing.** At r = 1 and c = 0.572 the 42 SE-ratio rows and 7 joint rows pass
  together with probability 0.985 at R = 4,400 (design test recomputes it; 0.997 at the shipped
  spread). The plain pilot measured pooled c-hat 0.480 (lower bound 0.441) over 37 rows and a
  largest row c_j of 0.615, so the anchor 0.572 is conservative and the tolerance limits of 5.4
  are not approached. Calibration rows carry no bias clause (`calibration_verdicts`), so the
  0.10 SD margin does not touch them.
- **Pilot path.** Steps 1 to 4 are coded as the plan fixes them (`blip_projection_sizing.py`,
  `pilot_readings`), the 91-leg Bonferroni level, the delta-method SE, both stops and their
  thresholds; the design test reruns the dispersion simulation and the confirmation rates. The
  plain pilot's reading (no leg confirmed, neither stop, every cell extended) is correct.
- **Controls fail for the reason named.** C-later's curve equals the exact drop-later curve to
  1e-8 and its SE ratio is 0.10 against a 0.93 bound (failure probability above 1 - 1e-12).
  C-pre's limit equals the complete-case projection to 1e-8, at -0.64 / +0.59 SD. C-V's declared
  intercept row sits at -0.45 SD, more than twice the 0.18 SD it needs at R = 1,000. C-untargeted
  and D-Q fit the same main-terms outcome, untargeted and targeted, which is the right paired
  witness for the targeting (margin on C-untargeted: minor 6).
- **Seed streams.** Every scene and stage draws `stream_seed(record, f"{stage}_sample", scene, r)`
  under the record's resampling seed; folds use a separate `_fit` label; the primary uses
  `replicate_seed` under the publication seed; the ladder has its own seeds. Fold splits use
  `RandomState`, the finite-law draws `default_rng`, and learner seeds pass through
  `seed_unset`, so the run is reproducible. Disjointness holds by construction (nit 2 on the test).
- **Sharded run and resume.** The partition `r * k // R == i - 1` covers every key once for
  k = 2 to 4 (run test); failed keys checkpoint their outcome, so a shard can complete; a shard
  refuses foreign files, another commit or another run key; the merge refuses gaps, overlaps,
  mixed totals, incomplete or smoke shards and any missing checkpoint, then runs the shared
  driver from the joined checkpoints. The primary sits in the last shard only.
- **Policy.** No learner reaches a support key, a label rule or a failure list; the learned cell
  is the estimator's adaptive arm and its red reading reads the rate condition, not the library.
  What the policy also asks, a reported nuisance error, is missing (major 3).

## Blocker

**B1. Two gated bias readings cannot pass at R = 1,000 under the 0.10 SD margin.**
`tests/studies/blip_projection_sizing.py:38` sets `Margins(standardized_bias=0.10)` on the
record, and the shared verdicts read every bias-equivalence row against it with a 99% Student
interval. At R = 1,000 that interval's half-width is 0.0816 SD, so an exactly unbiased row passes
only when its estimated bias is inside 0.018 SD: probability 0.442
(`repeated_sizing.bias_equivalent_probability`). Two gated readings sit at R = 1,000:

- the primary phase, `PRIMARY_REPLICATES = 1_000` (`tests/studies/blip_projection.py:116`):
  five estimands, each gated by `performance._cell` on `bias_equivalent`
  (`tests/canonical/regenerate.py:2662` fails the run on any `passed` false);
- SNM-P0's three paired `BlipProjection` rows, `positive` in family `bias`
  (`blip_projection.py:745`, `R_SNM_P0 = 1_000` at `:114`), read by `bias_role_verdicts`.

Eight rows at 0.442 each: the declared study passes with probability of order 0.001 to 0.1
(depending on their correlation) at a perfect estimator, against 0.985 for the calibration
family. The plan carries the same error (5.4, "SNM-P0: R = 1,000, the guide's floor for its
paired primaries" and "Primaries ... the guide's floor is 1,000"): the guide's floor of 1,000 was
set for the default margin 0.25, not 0.10.

*Fix.* Raise both to R = 4,400 (per row 0.99995 at zero bias, 0.981 at 0.03 SD; eight rows
0.9996), which costs about 1 CPU-h for the primary (4,400 × 0.81 s) and 0.7 CPU-h for SNM-P0
(4,400 × 0.57 s). R = 3,600 is the smallest multiple of 400 with eight rows at 0.995. Add a design
test that computes the designed pass probability of **every** gated row at its declared R (the
calibration family, the joint rows, 20 robustness rows, 8 control rows, the SNM-P0 positives and
the primary estimands) and asserts the product is at least 0.95; today only the calibration family
and the robustness rows are checked (`test_blip_projection_design.py:316`, `:400`). Amend plan 5.4.

## Major

**M1. P-is will most likely go red, and the cause is the in-sample variance estimate, not the
design.** The plain pilot read P-is at r-hat 0.920-1.002 and joint coverage 0.9225. A paired
read on 300 `smoke` draws (P-is and P-cf on the same draw and folds seed) gives:

| row | mean SE, P-is / P-cf | empirical SD, P-is / P-cf (bootstrap SD) | correlation of estimates |
| --- | --- | --- | --- |
| `a1_1_intercept` | 0.965 | 1.001 (0.005) | 0.997 |
| `a1_1_w` | 0.969 | 0.997 (0.005) | 0.997 |
| `a2_1_intercept` | 0.967 | 1.004 (0.005) | 0.998 |
| `a2_1_l2` | 0.968 | 0.998 (0.004) | 0.998 |
| `a2_1_a1` | 0.970 | 1.000 (0.004) | 0.997 |

The two estimators have the same sampling SD to within 0.5% (correlation 0.997), and P-is reports
an SE 3.0-3.5% smaller on every row. So P-is's true SE ratio is about 0.967 times P-cf's, and
P-cf is calibrated.

The committed pilot already shows the same thing on independent streams: P-is's mean reported SE
is 0.967-0.972 times P-cf's on all five rows (each about 10 Monte Carlo SE from 1, since the
reported SE varies by about 4% across draws), while the empirical SDs differ by 0.95-1.08, the
noise of two 400-draw SDs. P-cf is calibrated (r-hat mean 1.007). Same law, learners and code,
only `n_folds` differs (`blip_projection.py:474`), so the shortfall is the in-sample plug-in of
the curve: in-sample `CellMeans` residuals are shrunk by (n_c - 1)/n_c in each history cell, and
the curve's inverse-probability weights put most of the variance in the sparsest regimen-follower
cells, so the deficit is about (effective weighted cells)/n, a few percent at n = 4,000. The
design is right to test it: P-is is the configuration that G66.end_of_study's in-sample claim
covers, and the saturated model is the law's exact class.

At a true ratio of 0.965 a row passes with 0.69 at R = 4,400 (0.82 at 0.97, 0.52 at 0.96), so the
P-is cell passes with roughly 0.16 (rows independent) to 0.69 (perfectly correlated). The pilot
path will probably not stop it: step 3 confirms an SE-ratio row at 0.96-0.97 with 0.03-0.09 and a
df-5 joint row with 0.14-0.46. The likely red then reads, under `guide/studies.md`, as an
SE-ratio interval wholly below 1, a defect suspect that no owner row may absorb, at the end of a
284 CPU-h run.

*Fix, before the declaration.* (a) Add the paired diagnostic to the extended pilot: fit P-cf's
fit on P-is's 2,000 `extpilot` draws as a reported, non-gating diagnostic, and report SE_is/SE_cf,
the paired SD ratio and, on the same in-sample fit, the variance with cross-fitted (or
leave-one-out) residuals, which should close the gap if the cause is the residual shrinkage.
(b) Decide now, and write into plan 5.5 and `RED_READING`, what follows when P-is's departure is
confirmed: either a code fix (a degrees-of-freedom-corrected in-sample curve, a scientific change
that needs its own theory and tests and then fresh pilot streams), or G66.end_of_study's in-sample
configuration ships `experimental` with the measured shortfall in its limits and P-is moves to a
diagnostic row under a fresh declaration. Do not let the gated run discover it.

**M2. Most robustness rows witness nothing, and the strongest witnesses are near the detection
edge.** The design test requires the both-wrong limit to move by `FLOOR = 1e-3` in absolute units
(`test_blip_projection_design.py:40`, `:252`), about 0.02 SD. Recomputed: D-Q/D-g with Q and g
both wrong move node 2 by (-0.0080, +0.0090, +0.0014), that is (-0.18, +0.18, +0.03) SD, and node
1 by 3e-5 and 5e-5 (0.001 SD); D-pi/D-R with pi and R both wrong move (-0.0137, -0.0027, +0.0132,
-0.0014, -0.0005), at most 0.25 SD. Node 1's "wrong" Q is nearly saturated (three parameters for
four cells) and its g is right, so the four node-1 rows of D-Q and D-g, and about six of the
remaining rows, would pass even if double robustness failed outright. A 99% interval inside
0.10 SD at R = 4,400 needs a shift above about 0.14 SD to fail, so even the 0.18-0.25 SD rows
detect a total loss of robustness only part of the time.

*Fix.* Make each wrong nuisance clearly wrong at the rows it declares: for example an
intercept-only outcome at nodes 2 and 3 for D-Q, a mechanism ignoring `L2` and the earlier arm
for D-g, an intercept-only retention for D-pi and an intercept-only stage B for D-R, keeping
positivity. Replace the `FLOOR` test by a per-row test in SD units: each declared robustness row's
both-wrong gap at least 0.3 SD (and the single-wrong limit still the truth to 1e-8). Declare only
rows that carry a witness, or say in the plan which rows are robustness evidence and which are
bias checks. Re-run `test_each_robustness_cell_reaches_the_truth` and the controls' tests.

**M3. The learned cell has no correctly specified member where the plan says it has one, and no
nuisance error is reported.** `study_super_learner` (`blip_projection.py:251-292`) uses
`GLM(family="binomial", interactions=2)` as "the degree-2 logistic GLM". `GLM`'s design is the
columns and their products of two to `interactions` *distinct* columns
(`src/cleverly/learners/glm.py:24-25`): no squares. Law N's retention
`2 - 1.5 W2 + 1.5 A1 - W1^2`, its `A2` mechanism (`0.6 W1^2`) and its outcome (`0.4 W1^2`) all
carry `W1^2`, so only the depth-2 booster can represent the mechanisms, and the plan's argument
that a correctly specified parametric pi makes the pre-node remainder negligible (2.6) does not
apply. Plan 5.6 also says the fallback "restores rev 6.1's computed bound as a design check"; no
such check exists in the design test or `design_numbers.py`. And `guide/studies.md` ("Nuisances in
estimator studies") asks the adaptive arm to report its nuisance error "so a learner miss can be
told apart from an estimator defect"; N-sl's rows record only the coefficients, so a red N-sl row
(`RED_READING["learned"]`, `blip_projection.py:909`) cannot be diagnosed as the red reading says
it will be.

*Fix, before the N-sl pilot.* Add squared terms to the parametric members (a
`PolynomialFeatures(degree=2)` pipeline or a GLM option that includes them), and correct the
docstring and `CONFIGURATION`. Add a design check that fits the study Super Learner on a few large
draws of law N and reports each nuisance's L2 error against the law's exact conditionals (Q, g,
the node-1 retention and the stage-B target), and the implied product-remainder bound in SD units
at n = 4,000 (the restored rev 6.1 bound). Record per N-sl replicate, as a reported diagnostic
family, the RMSE of the fitted outcome, mechanism and retention against law N's conditionals on
the sample (the law module has them in closed form), so a red N-sl row reads against its own
nuisance errors. The ladder fits the same learners and gets the same columns.

**M4. The robustness cells, the controls, SNM-P0 and the primary are not piloted.** Plan 5.4
fixes the robustness R "not sized from the pilots". The robustness pass probability is quoted at
zero bias only (0.99995 per row); at a second-order bias of 0.03 SD a row passes with 0.981 and
the 20 rows with 0.68, at 0.05 SD with 0.77 per row. Bias of that size at n = 4,000 is plausible
with a wrong nuisance and the inverse weights it implies, and the plain pilot already shows K-cf's
`a2_1_a1` at -0.13 SD (2.6 Monte Carlo SE). Under B1's fix the primary and SNM-P0 positives have
the same exposure.

*Fix.* Add D-Q, D-g, D-pi, D-R, the four controls, SNM-P0 (both fits) and the primary's fit to the
extended pilot at 400 draws each on the `pilot` stream (about 2 CPU-h), read each row's
standardized bias and the control rows' own-SD gap, and report the designed pass probability of
the whole family at the pilot's biases. Read it as the calibration plug-in is read: reported, a
departure diagnosed before the declaration, R not moved.

**M5. The SL timing is half measured.** The 284 CPU-h total takes N-sl at 117 s a fit, which is
the 10-fold smoke (234 s) halved (`progress.md` PR 4b item 1), not a 5-fold measurement; N-sl
and its pilots are 221 of the 284 CPU-h. The total has no contingency left against the 285 budget
(the 285 was 228 plus 25%). *Fix.* Run the timing smoke with `--n-folds 5` on the cloud machine
that will run the pilots (the guide requires a cloud smoke anyway), put the measured rate in the
brief, and restate the budget as the measured total plus 25% (about 355 CPU-h at 117 s) in the
plan amendment (g).

## Minor

1. **Joint rows and the pre-node curve.** On law Q the whole pre-node part of the node-2 curve
   carries under 0.2% of the coefficients' SD (dropping its augmentation: SD ratios 0.9992,
   0.9979, 0.9997). Q-cf's calibration rows therefore test stage A's variance and cannot see an
   error in stage B's curve term; C-pre tests stage B's point only. That is information, not a
   defect, but G66.pre_node_censoring should say its interval evidence for the pre-node term
   rests on the exact-law unit tests (B1, B2, B11). Compute the same share on law N in the design
   test; if it is also small and a direct check is wanted, add a law where the projection misfit
   at node 2 varies with `L2` and retention is lower.
2. **Which adaptive arm each support row reads.** N-sl is assigned to G66.pre_node_censoring
   (plan 6, line 918), while plan 6 says every cross-fitted row covers any learner under the rate
   condition. State that N-sl is the adaptive arm of G66.end_of_study too (it runs stage A at
   node 1 with no pre-node stage), and either give G66.survival an adaptive argument (the
   survival outcome changes only the targets of the same stage-A machinery) or keep its adaptive
   claim out.
3. **SNM failures cost gated rows.** `fit_drawn` fits a scene's fits in one comprehension
   (`blip_projection_properties.py:227`), so an exception in `snm_s` or `snm_p0` fails the key
   and removes the replicate from S-cf's calibration rows and from the paired positives. Fit the
   structural fit in its own `try` and write its rows only, or give SNM its own key.
4. **`--read` can mix stages.** Rows carry no stage, and the pilot and extended pilot share cell
   names and replicate ids 0-399 (`blip_projection_properties.py:632`, `:512`); passing both
   files merges 2,400 rows per cell and duplicates the pivot index, which corrupts step 4. Add a
   `stage` column to pilot rows and refuse a duplicated `(cell, replicate)` in `pilot_readings`.
5. **The ladder's primary publishes a failed verdict by design.** The ladder record inherits the
   0.10 SD margin and reads its 1,000-replicate primary against it (pass 0.44 per estimand). The
   record is `reporting`, so nothing gates, but the page will show red bias rows that mean
   nothing. Declare `l_1000` in `reported_scenarios` (`blip_projection_ladder.py:46-73`).
6. **C-untargeted's margin is thin on its own SD.** The design test standardizes by the efficient
   SD; the reading standardizes by the control's own SD. 150 `smoke` fits give own SD / efficient
   SD of 1.07 and 1.04 on the two declared rows (about 6% noise), so the declared gaps become about
   0.214 SD each and the L2 row's power at R = 2,000 is about 0.99, falling below it if the SD
   ratio is near 1.10. Raise `R_UNTARGETED` to 4,000 (`blip_projection.py:113`, 0.15 CPU-h) or
   assert the power with a measured SD ratio and a margin.
7. **P-is and the Donsker gate.** Plan 6 says P-is "uses saturated GLMs, which pass" the X129
   Donsker gate; it uses the study's `CellMeans`. When the gate's declared marker lands,
   `CellMeans` needs it (or the plan must say P-is's label is read with the marker supplied),
   or P-is will test a configuration whose label reads `experimental`.
8. **The learned-cell choice is still open.** `guide/studies.md` says "a row that already declared
   a default-library arm keeps it", and plan rev 6.4 still declares N-dl; the code declares the
   study Super Learner at five folds pending Eric's choice. Record the choice in the plan
   (amendment (a)) before the N-sl pilot, since it fixes what the pilot fits.

## Nit

1. Docstrings cite "plan rev 6.3" (`blip_projection.py:1`, `blip_projection_properties.py:1`);
   the plan is rev 6.4.
2. `test_every_scene_and_stage_draws_its_own_stream` (`test_blip_projection_design.py:465`)
   checks replicates 0 and 1 of this record only. Add the ladder record's streams and the
   primary's `replicate_seed`, and say in its docstring that disjointness is by label hashing;
   32-bit seeds can still coincide across the run's roughly 1.1 x 10^5 sample and fit seeds
   (expected about 1.5 pairs, 0.4 among sample seeds), which is
   harmless because a coincidence across cells joins two independent readings.
3. `CellMeans.predict` sends a history cell absent from a fold's training rows to the overall
   mean (`blip_projection.py:178-189`). It is rare at n = 4,000 and the right mechanism protects
   the point, but a fallback to the cell's coarser margin would keep the outcome fit in its class.
4. The step-1 table in `progress.md` PR 4b item 11 reports `plug_in` without the joint half; the
   committed `pilot-cells.csv` carries both (V-cf 0.620 against 0.135 with its joint row). Quote
   `plug_in_with_joint` in the plan.
5. The pilot module docstring says N-sl's pilot "and every extended pilot run on a cloud runner";
   the fixed cells' extended pilots are about 3 CPU-h and can run locally beside the paired
   diagnostic of M1.

## Order of work

1. B1 (primary and SNM-P0 at R = 4,400; the whole-study pass test), M3 (squares, nuisance-error
   columns, the restored bound), M2 (stronger wrong nuisances, per-row witnesses), minors 3, 4, 5
   and 6. Re-run the design and run tests.
2. Eric's learner choice recorded (minor 8); the cloud 5-fold timing smoke (M5).
3. Extended pilot of the six fixed cells with the M1 paired diagnostic, and the M4 pilot of the
   robustness, control, SNM-P0 and primary fits (local, about 5 CPU-h). Decide P-is (M1).
4. Then the N-sl pilot and extended pilot in the cloud, step 3 and 4 over all 42 rows, and the
   declaration.

## Remediation

Done on `claude/x99-study-wt` (2026-11-30): b0c17d64 (code), cbab186b (extended pilot and the M1
paired diagnostic), 4fd37dea (the M4 pilot), 88c582e4 (the P-is decision) and 1e08d31c (a docstring
follow-up); pushed, head 1e08d31c. The design and run tests pass (78, about 75 s at `-n 1`), as does the property
differential for this subject (73) with all 8 clauses bound.

| finding | status | what changed |
| --- | --- | --- |
| B1 | fixed | `PRIMARY_REPLICATES` and `R_SNM_P0` are 4,400. `test_the_whole_study_passes_at_its_design_values` multiplies the designed pass probability of every gated reading: the calibration and joint rows, the robustness rows, the positive bias rows (14 unwitnessed D-* rows and 3 paired SNM-P0 rows), the 6 bias controls at their exact gaps, C-later's 3 controls and the primary's 5 estimands. It asserts the product is at least 0.95 and that a row at R = 1,000 passes with 0.442. |
| M1 | fixed, decided | The paired diagnostic (`--paired-is`, P-cf's fit on P-is's 2,000 extended-pilot draws with P-is's folds seed) gives SE_is/SE_cf 0.965-0.970 on every row. The draw-level 5th to 95th percentiles are 0.951-0.977. The SD ratio is 0.993-0.998 and the correlation 0.997. P-cf's SE on the same draws reads 0.982-0.995 of P-is's SD: the cross-fitted residual variance closes the gap. P-is's SE is 0.989-0.991 of the efficient SD, while its SD is 1.022-1.043. The confirmed cause is the in-sample curve's own-observation shrinkage. It is not a bug and not a finite-sample variance term of the estimator. Decision: P-is is a reporting cell (`REPORTING_CALIBRATION`, `RED_READING["in_sample"]`), and G66.end_of_study's in-sample configuration reads experimental with that reason. The library's curve is unchanged. |
| M2 | fixed | The wrong nuisances are intercept-only: the outcome for D-Q (and C-untargeted), treatment for D-g, node-1 retention for D-pi, and stage B for D-R. Single-wrong limits reach the truth to 2e-12 or better. With both wrong, Q and g move node 2's intercept by -0.67 SD (the other rows 0.27, 0.18, 0.11 and 0.01). With both wrong, pi and R move node 2's intercept and A1 rows by -0.64 and +0.59 SD (the other rows 0.05, 0.03 and 0.00). Only those six rows are robustness rows (`WITNESSED`). Each is tested per row at 0.3 SD or more, and the set is tested equal to the witnessed rows. The other 14 D-* rows are positive bias checks in `bias`. |
| M3 | fixed | The parametric members are `SquaresOfContinuous` + `GLM(interactions=2)`. The booster is an early-stopped CatBoost (depth 3, at most 300 trees, learning rate 0.08, 30-round patience on a weighted 20% held-out split, one thread), per Eric's guidance. Every law-N row records `rmse_g1`, `rmse_g2`, `rmse_retention` and `rmse_outcome` against law N's exact conditionals, and the summary publishes cell means. The restored computed bound (`learned_bound`, `learned-bound.json`, recomputed by a design test) **does not hold**. The Cauchy-Schwarz product bound is 43-87 SD at the measured errors (RMSE 0.015, 0.031, 0.022, 0.050) and the law's positivity floor 0.020. It cannot vouch for the rate regime, so N-sl's reading rests on its pilot's measured bias and the per-replicate nuisance columns. |
| M4 | fixed, run | The plain pilot reads any declared scene, with every row and each gated row's designed pass probability at its declared R. Results (400 draws, `m4-*`): no positive bias row is distinguishable from zero (the largest is D-pi's `a3_1_intercept` at +0.098 SD, 2.0 Monte Carlo SE). Every control is discriminated, and the primary passes with 0.989 at the extended pilot's P-cf biases. D-pi's SE ratios are 0.88-0.94 (a misspecified pi leaves the variance estimator inconsistent). That is read only by the union band. |
| M5 | to the cloud brief | Measured locally at 5 folds, 2 replicates, with 3 other study workers on the 4 vCPUs: CatBoost 60.6 s a fit, HistGB 108.6 s (against the 117 s estimate). The cloud 5-fold smoke and the budget restatement go in the runner brief. |
| minor 1 | deferred | Law N's pre-node share needs its node-2 curve, which the law module has only for finite laws. This is recorded for G66.pre_node_censoring's limits. |
| minor 2 | plan text | Amendment (k). |
| minor 3 | fixed | SNM-S (`snm_s`) and SNM-P0's paired fit (`p0_paired`) are keys of their own that read their source's stream (`Scene.stream`). |
| minor 4 | fixed | Pilot rows carry `stage`. `pilot_readings` refuses a repeated `(cell, replicate)`. |
| minor 5 | fixed | The ladder record has `reported_scenarios={"l_1000"}`. |
| minor 6 | fixed | With D-Q's intercept-only outcome, C-untargeted misses by -0.79, +0.71 and +1.04 SD. All three rows are declared, with power asserted at the efficient SD and at 1.10 times it. R stays 2,000. In the pilot the L2 and A1 rows are degenerate (a constant blip, own SD near 0), so they are discriminated trivially. The intercept row reads -1.27 SD. |
| minor 7 | plan text | Amendment (l). |
| minor 8 | recorded | The study docstring and amendment (a) record Eric's choice (2026-11-30 15:28Z): the study Super Learner at 5 outer folds. |
| nit 1 | fixed | The docstrings cite rev 6.4. |
| nit 2 | fixed | The stream test covers both records' sources and the primaries' `replicate_seed`, and states the hashing caveat. |
| nit 3 | not done | Changing `CellMeans` would change the six calibration cells' fit after their extended pilot. |
| nit 4 | plan text | Quote `plug_in_with_joint`. |
| nit 5 | fixed | The pilot docstring is fixed. |

**New from the extended pilot: V-cf's joint row is a confirmed step-3 leg.** Its coverage is 0.927, with a 1 - 0.01/91 interval wholly below 0.95. The red-reading diagnosis was run on 150 refits of the extended-pilot draws. The mean reported correlation matrix matches the empirical one to 0.029, within Monte Carlo error. The Wald size recomputed with the empirical SDs and the reported correlations is 0.9435 (0.9425 with the empirical covariance). This is the uniform-scale reading: two of V-cf's five SE ratios sit at 0.968 and 0.969, the other three at 0.984, 0.986 and 1.012, and the joint row's half passes with about 0.18 at R = 4,400. Under plan 5.4 this is a stop: a code fix or a design change, not R. It needs a decision before the declaration.

**V-cf resolved (addendum, 425cba27 and 8f109395).** The joint stop is finite sample, not a defect. At n = 4,000 the reported SE is 1.031-1.044 of law V's exact efficient-influence-curve SD, never below it. The estimator's SD is 1.032-1.078 of it, with about 8 of 64 node-3 history cells holding fewer than 10 followers. At n = 16,000 the joint coverage is 0.946 and the SE ratios 0.980-1.031. V-cf is declared at n = 16,000, which costs +1.4 CPU-h. Its extended pilot at that n reads SE ratios 0.984-1.001 and joint coverage 0.937 (not confirmed), with plug-in 0.942.
