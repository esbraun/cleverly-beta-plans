# X40 progress: studies S1 and S2

## Step J scaffold (2026-10-15)

Worktree `/home/claude/x40-studies`, branch `x40-studies-local` (base 77e0e6d), not pushed.

| commit | content |
| --- | --- |
| 610fa347 | `tests/studies/mtp_study_tools.py`: the arm-pooled rule, the screens, the necessity power, `run_in_parts` |
| 1e83b5e3 | S1 `mtp-boundaries`: laws B and B', plans p1 to p5, 4 primary scenarios, 7 calibration arms, 4 necessity pairs, pilots, R runner (lmtp pending), design test (37 pass) |
| fea9f05e | WIP of S2, saved by the coordinator across a container restart |
| 1b0cecfe | S2 completed: `mtp-pricing` (law P, lmtp pending) and `mtp-tuning` (law Q, no comparator, `truth_varies_by_replicate`) |
| d13e8e75 | `tests/unit/test_mtp_pricing_design.py` (22 pass), including the review m3 derivative check |

### Smoke, one warm process, n = 2,000

| phase | seconds per fit | CPU-h at R = 6,400 |
| --- | --- | ---: |
| S1 primary (4 scenarios) | 3.4 | 0.9 |
| S1 calibration (7 arms) | 0.77 to 0.86 | 10.1 |
| S1 necessity pairs | 0.9 to 1.6 | 1.5 |
| S1 pilots | | 4.8 |
| **S1 Python total** | peak 0.57 GiB | **17.4** |
| S2 law P primary (6 scenarios) | 0.71 | 0.2 |
| S2 law P oracle / density / classifier at tau 2, 3, 5 | 0.06-0.16 / 4.3-20.2 / 0.55-2.78 | |
| S2 law P cross-fitted LTMLE, SDR at tau 3 | 6.2, 11.8 | |
| S2 law P calibration (12 arms) | 58.9 per replicate | 104.7 |
| S2 law P screen, pilots, pairs | | 42.8 |
| **S2 pricing Python total** | peak 0.72 GiB | **147.6** |
| **S2 tuning Python total** (6 arms, 11.1 s per replicate) | peak 0.27 GiB | **26.0** |

The plan estimated 429 CPU-h for S2. The smoke gives 174.

### Deviations from the plan, for review

- S2 is two records: `mtp-pricing` (law P) and `mtp-tuning` (law Q). A record that reads a
  per-replicate truth cannot declare a pending comparator. The 18-arm pooled rule spans both
  (`mtp_pricing_properties.pooled_replicates`).
- Publication policy is `reporting` for all three, with the red-cell reading declared in each
  module docstring as the merge gate (the vector-mtp pattern), not `gated`.
- Labels: calibration labels cannot hold `__`, so `p4__sdr` is `p4_sdr`. The S2 plans are
  `natural_prices`, `price_up`, `price_down` and `tuned_cap`, because regimen descriptions are
  keyed across studies.
- `reporting/default_density__tau2` is a diagnostic entry point (`default_density` pilot), not a
  registered family.
- Law P's oracle is the exact ratio on the classifier route (`OracleRatio`). The library has no
  oracle-ratio input.
- Noise-control scales are pinned sizing values from the smoke (no closed-form bound on law P
  or law Q).
- The law Q classifier cell declares `boosted(2)` provisionally. Its pilot is its screen.

### Findings from one smoke draw (each needs its pilot)

- The 320-bin `SplineHazard` reports twice the oracle SE (0.030 against 0.0155 at tau 2,
  0.078 against 0.035 at tau 5). The default 26 bins report 0.019. The density cells may go
  to `reporting` under the screen rule. A hazard position relative to the declared support
  could fix it.
- The S1 jacobian control moved little (-0.0062 against -0.0069), and the S1 unit-ratio
  control reported SE 0.0006. The necessity pilot decides both.
- The `classifier_split` control barely moved with the quadratic logistic (0.0048 against
  -0.0011). The rule's depth-4 alternative is declared.

### Library changes needed

None.

### Pilot commands (`--jobs` is the worker count; every pilot saves in parts and resumes)

```text
PYTHONPATH=src:. python -m tests.studies.mtp_boundaries_properties calibration --parts P/s1 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_boundaries_properties necessity --parts P/s1 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties screen --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties calibration --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties classifier_split --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_pricing_properties default_density --parts P/s2 --jobs J
PYTHONPATH=src:. python -m tests.studies.mtp_tuning_properties calibration --parts P/s2q --jobs J
```

Run the S2 screen before the S2 calibration pilot. Then record the winners in
`SCREENED_CLASSIFIER`. Feed the 12 law P and 6 law Q SE ratios to `pooled_replicates`.

### Known failing tests (expected until step K)

- The artefact-reading tests of `test_method_evidence` for the three new slugs, the grid row
  test, and `test_study_provenance` manifest tests: no artefacts, page or grid row exist yet.
- The runner-manifest parity rows for `mtp_boundaries_runner.R` and `mtp_pricing_runner.R`.
- Present at base: `test_harness_failures[lmtp_vector_adapter.R]` and the vector-mtp manifest
  and provenance-revision tests.

## Design review dispositions (2026-10-15, `X40-design-review.md`)

Worktree `/home/claude/x40-studies`, branch `x40-studies-local`. Probe logs are in
`/tmp/claude-0/x40-study/` (`b1_jac.log`, `b1_pairs_alt.log`, `batch2.log`, `m1_density.log`,
`m3_pairs.log`).

| id | disposition | evidence |
| --- | --- | --- |
| B1 | fixed. p3 is `u - D(u - a)`, `D` a log-cosh warp of the gap to the top (`WARP = 0.6`, centre 1.6, width 0.8), strictly increasing on the line; inverse slope 0.63 to 2.5 over the assigned mass (1% to 99%). A first redesign, `u - sqrt(u (u - a))`, had an influence function with kurtosis 5,138 (top 10 of 200,000 draws held 32% of the variance), so it was dropped. The warp's bound is 0.503, max |IC| 4.7, kurtosis 15. The map alone does not make the control fail: under `WrongOutcome` (error U-shaped in the dose) the control read 0.07 own SD. The Jacobian pair reads `DoseBlindOutcome` (no `A2`, no `A2^2`): control 1.69 own SD, displacement 0.71 positive SD (MC SE 0.07), positive -0.01 (100 paired draws, `b1_final.log`). New contrast -0.025184762881319434 | `NECESSITY_OUTCOME`, pinned truth and bound |
| B2 | fixed. `NOISE_SD` per arm from each arm's own spread; `arm_summary` and the tuning pilot report `noise_sd = NOISE_FACTOR * SD * sqrt(n)`, `NOISE_FACTOR = 1` (expected control ratio 0.707). Values provisional until the pilot | `test_each_noise_control_reads_its_own_arm` |
| M1 | fixed study-side, **no library change**. `SplineHazard` reads the bin midpoint relative to the row's own support and fixes the hazard to 0 below `l_t` and 1 at the bin reaching `u_t`. Probe: zero mass below the support; SE 1.21x and 1.30x the oracle's on two draws (was about 2x). Optional library change, not made: truncate and renormalize a learned density to the declared `Support` in `src/cleverly/learners/density.py` (`fit_conditional_density` / `ConditionalDensity.density_at`), with a fast-tier witness | `test_the_declared_density_reads_the_declared_support` |
| M2 | fixed. `pair_reading` standardizes each arm by its own SD; `PAIR_PILOT_DRAWS = 100` (S1), 200 (S2 pairs) | `mtp_study_tools.pair_reading` |
| M3 | no redesign. 100 paired draws: branch control -0.69 own SD (positive -0.02), atom control 0.48 own SD (positive 0.11), power at R = 1,000: 1.00 and 1.00 (0.94 at one MC SE below the atom reading); equivalence power 0.97 for the atom positive | `m3_pairs.log` |
| M4 | fixed. `SPLIT_CLASSIFIER = "boosted_depth4"` passed by argument; the declared exit (unregistered below power 0.90) stands | `pair_fits(..., classifier_name)` |
| M5 | fixed. `pair_pilot` covers `dr_tau3`, `wrong_tau3`, `wrong_tau5` with both arms | CLI `pairs` |
| M6 | fixed. `kernel_biases` by quadrature at n = 2,000. Dose quantile at Silverman: `f1` 1.86%, `f2` 1.79% (> 1%), so the rule declares `undersmoothed` (max 0.48%). Regression at Silverman: max 0.085%, `silverman` | `BANDWIDTH`, `test_the_kernel_bias_rule_picks_the_declared_bandwidth` |
| M7 | fixed. `GATING_CELLS` per module (reviewer's list; S1 also `GATING_TRUTH`), `tools.gating_findings` applies the three-condition reading to committed tables | `test_the_gating_cells_are_published_and_hold_no_inadmissible_red` (both files) |
| M8 | fixed. `QuadraticLogistic` standardizes its design and records `n_iter_` | `test_the_declared_quadratic_logistic_converges` |
| m1 | fixed. Both R runners wrap `fit_plan` in `study_stage` | runners |
| m2 | fixed. One `S2_REPLICATES`; `POOLED_LABELS` excludes `REPORTING_LABELS`; `pooled_replicates` takes a dict | `test_both_s2_records_read_one_r` |
| m3 | fixed (text). Calibration cells are stated as calibration under a correct outcome | `mtp_pricing_properties` docstring |
| m4 | fixed. Renamed `declared_hazard_default_bins_tau2__declared`, diagnostic stream | |
| m5 | fixed. `chunk_lines = 256000L` | runners |
| m6 | fixed. A `reporting` arm leaves the pool and runs at `PILOT_DRAWS` | `CALIBRATION_REPLICATES` |
| m7 | deferred to the pilot: `calibration_pilot` reports `control_se_ratio` for both fold-average arms; no cheap design test exists without fold-average fits | |
| m8 | open: re-run the design tests after the merge with remediation | |
| n1 | noted in the `ratio_necessity` docstring: no coverage reading of the unit-ratio control | |
| n2 | no change (the reviewer's answer: independent streams, budgeted) | |

Commits (grouped by file, since several findings share a file): `caf78eb7` (m1, m5),
`9ea850f6` (B1), `6ebd67d8` (M2, M3, M7, n1, S1), `f09621bc` (M1, M8), `5c199100` (B2, M4-M7,
m2-m4, m6, S2). The S1 and S2 design tests pass (69, 2026-10-15). The provenance manifest
tests still fail as expected (no manifests before step K). M1 needs no library change.
Next: the pilots, cheap pairs first (`necessity`, `pairs`, `classifier_split`), then the S2
screen and the calibration pilots.

## Pending sync: RM39b2 (#304, main 37873ba5), noted 2026-10-15 10:03

After X31 relays its re-sync commit: adapt the S1/S2 property modules to replication.fit_properties, PROPERTY_RULES, PROPERTY_WITNESS, failure_bound on each StudyRecord, and rows in tests/canonical/clause-bindings.csv (CI job property-differential). Check that pilot readings are unchanged by the port before reusing them.

## S1 SDR re-pilot with the [0, 1] projection (2026-10-15)

Worktree head 584465a9 (`UnitRangePseudo` at the SDR first node). 3,000 draws per arm on the
`diagnostic` stream, n = 2,000. JSON: `reviews/x40/pilots/s1-calibration-sdr-clipped-pilot.json`.

| arm | SE ratio | coverage | standardized bias | in the rule-3 band (±0.046)? |
| --- | --- | --- | --- | --- |
| `p4_sdr` | 0.919 (unclipped 0.573) | 0.925 | 0.010 | no |
| `p5_sdr` | 0.999 | 0.949 | 0.022 | yes |

The projection removes most of the excess variance, but `p4_sdr` stays outside the band. The
diagnosis (E4) reads the rest as the same finite-sample remainder: the clipped fit reads 0.978 at
n = 8,000. Under plan rule 2, `p4` (LTMLE, 0.942) and `p4_sdr` move to n = 4,000 and are
re-piloted on fresh seeds (worktree f6823881, `--n 4000`). If either stays outside the band it is
declared `reporting` with an owner before the run.

## RM39b2 port (2026-10-15)

cleverly-tmle `claude/project-thread-r322db` at c3c37a07 (pushed) carries the S1/S2 study scaffold
and its port to the RM39b2 contract:

- Each of `mtp_{boundaries,pricing,tuning}_properties` runs its study loop through one
  `fit_properties` call (`draw=` split, `checkpoint=tools.property_checkpoint(parts)`), and declares
  `FAILURE_BOUND = 0.01`, `PROPERTY_WITNESS = SAMPLE_WITNESS` and `PROPERTY_RULES`.
- Necessity verdicts read `Necessity` objects. The boundaries and pricing records add `"lmtp": 0.01`
  to `failure_bound`.
- The three modules are in `SYNTHETIC_MODULES`. `clause-bindings.csv` has 35 new rows, and every
  used clause is bound. When committed rows exist, the subjects move from module paths to slugs.
- The X40 standard-error controls get their own clause names (`_se_control_clause`).
- Each record's `modules` names every module the study imports.
- Pilots are unchanged: they keep `run_in_parts`, their keys and seeds. Old and new study rows are
  equal at `check_exact=True` on 2 replicates of sampled cells in each module.
- Tests: property loops and failures 395 passed. The design, parity and provenance files fail only
  on the missing manifests (3 runner parity, 4 provenance); the first study run removes those.

## Main gained X16 (#308), 2026-10-15 13:57

A trial merge of origin/main into c3c37a07 conflicts in three files:
`docs/technical-reference/natural-extension-verdicts.md`, `src/cleverly/longitudinal/sequential.py`
and `tests/studies/evidence/descriptions.py`. X40 builds on X31, and X31 merges main before its PR.
So X40 takes main through X31's next sync, which keeps one resolution of those files. If X31 has not
synced by the time the X40 Python studies finish, X40 merges main itself before its PR opens.
The studies run on c3c37a07; the merge must be result-neutral for them, or they re-run.

## S1 declaration (2026-10-15, cleverly-tmle ea94ee79)

n = 4,000 re-pilot, 3,000 fresh draws per arm (`reviews/x40/pilots/s1-calibration-n4000-pilot.json`):

| arm | SE ratio | coverage | standardized bias | in the screen (±0.046)? |
| --- | --- | --- | --- | --- |
| `p4` (LTMLE) | 0.971 | 0.939 | -0.001 | yes |
| `p4_sdr` (projected learner) | 0.926 | 0.935 | 0.033 | no |

Declared under sizing rule 2, before any study run:

- `p4` and `p4_sdr` run at n = 4,000. The other five calibration positives stay at n = 2,000.
- `p4_sdr` is `reporting` and runs at 3,000 replications. Its owner is a caveat on the SDR page
  (`longitudinal-tmle.md`), written at step K. The caveat states 0.573 unprojected and 0.919 projected
  at n = 2,000, and 0.926 projected at n = 4,000. It also states the n = 8,000 probe readings,
  0.888 unprojected and 0.978 projected on 202 draws.
- The pooled rule over the six gating arms (1.0182, 0.9797, 0.9938, 0.9707, 0.9957, 0.9988) gives
  mean 0.9928, tau 0.0196, R = 26,400, per-cell 0.991 and family-wise 0.950. The rule found no
  suspect arm.
- `GATING_CELLS` drops the three `p4_sdr` cells, so 6 x 3 + 4 x 2 = 26 cells gate.
- A design test witnesses the projection: on `p4_sdr` pilot draw 0 the two SDR fits differ by more
  than 0.01. A second design test reads R off the published ratios.
- Budget is about 62 CPU-h of Python (calibration 58.7, necessity 1.5, primary 0.9). The run uses
  the cloud (TRACKER queue row 36).

The p4_sdr finding is not hidden. The projected learner narrows the gap but does not close it at
n = 4,000. A follow-up can study SDR intervals under heavy cumulative ratios (max ratio median 66),
for example with a cross-fitted first node.

## S2 learner screen (2026-10-15, cleverly-tmle 7d16a4da)

2,000 draws per candidate and `tau` on the `diagnostic` stream (`reviews/x40/pilots/s2-screen-pilot.json`;
parts on plans branch `x40-s2-parts`, `_x40/s2-screen-parts.zip`). Band (0.95, 1.05).

| tau | quadratic logistic | boosted depth 2 | 320-bin density | winner |
| --- | --- | --- | --- | --- |
| 2 | 0.971 | 0.929 | 1.052 | quadratic logistic |
| 3 | 0.997 | 0.960 | 1.105 | quadratic logistic (smaller |bias|/SD) |
| 5 | 0.968 | 0.933 | 1.079 | quadratic logistic |

The density is outside the band at every `tau`, on the conservative side (coverage 0.96 to 0.965).
So `up_learned_density_tau{2,3,5}` are declared `reporting` before the run. They run at 2,000
replications, and they leave the pooled rule and the gate. The owner is the learned-density sentence
in `longitudinal-tmle.md`. The remaining S2 pilots (about 20 CPU-h) go to the local queue as row 37,
because S1 holds the four cloud cores until it ends.
S1 now runs from a worktree pinned at ea94ee79 at its next relaunch, so commits on r322db cannot
change its run key.

## S2 pilots (local queue row 37 at 7d16a4da, 2026-10-15 19:36 to 20:35)

Parts on plans branch `x40-s2-parts` @ 26b8832 (`_x40/s2-pilot-parts.zip`, run log `_x40/s2-pilot-run.log`).
Both calibration steps wrote `calibration-pilot.json` into the same directory, so the tuning step
overwrote the pricing summary. All parts were intact. The cloud re-read the pricing summary from
the parts at 7d16a4da, with no new fits (`reviews/x40/pilots/s2-pricing-calibration-pilot.json`).
Tuning: `reviews/x40/pilots/s2-tuning-calibration-pilot.json`.

| arm | SE ratio | coverage | standardized bias |
| --- | --- | --- | --- |
| `up_oracle_tau2` / `tau3` / `tau5` | 1.014 / 1.007 / 0.976 | 0.945 / 0.953 / 0.939 | 0.000 / -0.021 / 0.006 |
| `up_learned_classifier_tau2` / `tau3` / `tau5` | 0.971 / 0.997 / 0.968 | 0.944 / 0.947 / 0.940 | -0.025 / 0.027 / 0.009 |
| `revenue_learned_classifier_tau3` | 0.992 | 0.952 | -0.003 |
| `crossfit_ltmle_learned_classifier_tau3` | 0.984 | 0.951 | -0.008 |
| `crossfit_sdr_learned_classifier_tau3` | 1.003 | 0.945 | 0.033 |
| `population_dose_quantile_tau2` | 1.000 | 0.952 | -0.043 |
| `population_quantile_regression_tau2` | 1.004 | 0.943 | -0.017 |
| `population_dose_quantile_crossfit_tau2` | 0.998 | 0.944 | -0.020 |
| `population_dose_quantile_crossfit_classifier_tau2` | 0.999 | 0.945 | -0.064 |
| `fold_average_dose_quantile_tau2` | 0.997 | 0.953 | -0.010 |
| `fold_average_quantile_regression_tau2` | 0.991 | 0.945 | 0.029 |
| `up_learned_density_tau{2,3,5}` (reporting) | 1.052 / 1.105 / 1.079 | 0.961 / 0.964 / 0.965 | not pooled |

The pooled rule over the 15 gating arms (screen band ±0.054, all inside) gives mean 0.9934,
tau 0.0108, R = 7,200, per-cell 0.997, family-wise 0.956. No arm is suspect.

Pairs (200 paired draws; `reviews/x40/pilots/s2-pairs-pilot.json`):

| pair | control bias (own SD) | positive bias | displacement | necessity power | equivalence power |
| --- | --- | --- | --- | --- | --- |
| `dr_tau3` | 8.20 | -0.079 | 4.79 | 1.00 | 0.998 |
| `wrong_tau3` (ratio necessity) | 7.83 | -0.030 | 4.20 | 1.00 | 1.000 |
| `wrong_tau5` (ratio necessity) | 11.54 | **0.208** | 4.33 | 1.00 | **0.108** |

`classifier_split` (400 draws, `boosted_depth4`): control bias -0.217, positive -0.118, displacement
0.127, necessity power 0.0002. Below power 0.90, so under the declared exit the pair is not
registered. The method-evidence limitations cell says that the effect of a cross-fold leak is
shown in the fast tier only.

`wrong_tau5`: the positive (quadratic-logistic ratio, wrong outcome GLM, tau = 5) has bias 0.21
of its own SD (MC SE 0.07), so its equivalence power is 0.11. Under plan rule 5 the pair is
redesigned before declaration. Diagnosis is running (`x40-tau5/probe.py`, 400 fresh draws,
oracle against both classifiers under the wrong outcome).

`wrong_tau5` diagnosis (cloud, fresh streams, the declared wrong outcome GLM):

| draws | n | positive bias (own SD) | oracle-ratio bias | SE ratio | coverage |
| --- | --- | --- | --- | --- | --- |
| 400 | 2,000 | 0.027 (MC SE 0.050) | 0.004 | 0.974 | 0.940 |
| 1,000 | 2,000 | 0.085 (MC SE 0.032) | 0.060 | 0.973 | 0.939 |
| 800 | 4,000 | 0.032 | not run | not run | not run |

The oracle ratio carries most of the bias at n = 2,000, so the bias is finite-sample, not a
classifier defect. Pooled with the pilot it is 0.086 (upper 0.136), equivalence power 0.85,
below rule 5. At n = 4,000 the positive reads 0.032 and the control 15.3 own SDs. Under sizing
rule 2 the pair moves to n = 4,000.

## S2 declaration (cleverly-tmle 88b1bc1e, 2026-10-15)

| item | declared |
| --- | --- |
| calibration | 15 gating arms at R = 7,200 (pricing 9, tuning 6); 3 learned-density arms `reporting` at the pilot draws |
| pairs | `dr_tau3`, `wrong_tau3` at n = 2,000; `wrong_tau5` at n = 4,000; 1,000 replicates each |
| `classifier_split` | not registered (declared exit, power 0.0002); its pilot stays in `SPLIT_PILOT_SET` |
| noise SD | both modules read `noise_sd` from the pilots |

Gating cells: 9 x 3 + 2 + 4. The design tests recompute R from the pilots.

## Main gained X31 (#335), merged into X40 at c94ca140 (2026-10-15 21:40)

Conflicts in `sequential.py` (both node-regression field sets kept, `carry_plan` threaded through
`untargeted_recursion`) and the runner-parity list. 301 X40 unit tests and 467 sequential tests
pass. The only failures are the manifest checks of the three unrun X40 studies.

S1 runs at ea94ee79. The merge is result-neutral for S1: two replicates of every S1 fit set (30
rows) and three primary replicates match bitwise at ea94ee79 and c94ca140. No R file that the
X40 runners source changed. No provenance revision is needed. `c27dc310` adds the
`mtp_tuning` regenerate driver (Python only, no comparator).
