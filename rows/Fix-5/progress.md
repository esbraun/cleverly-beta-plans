# Fix-5 progress

One dated entry per step, newest last.

- 2026-11-13: implementation of plan section 8 stages 1 to 4 (rev 3.1 + rev 3.2) on branch
  `claude/project-thread-rjlmr8` of cleverly-tmle (fast-forwarded to `1702164` first). Details
  below; final status of each stage in the last bullet.

  Decisions where the plan was silent, or where the code forced a choice:

  - **Rev 3.2 composition.** `PolicyVariance.interval(center, alpha, reference_df)` returns the
    union of the default Wald interval (with the default's t df when it has one) and the normal
    interval at SE_pw on the same scale; `test()` returns the larger p-value (ties, both
    underflowed far from the null, go to the smaller statistic). On today's identity/normal
    default this is the max-variance Wald interval bit for bit. The record keeps both SEs
    (`influence_curve_std_err`, `policy_weighted_std_err` in `to_dict`/`to_frame`). Fix-3's
    range-logit and t logic are not implemented; a unit test covers the composed half-width
    with a t reference (df 5) and a normal one, on an arbitrary inference scale.
  - **Refusals beyond 4.2**, all INFERENCE_GAP with the default as the alternative: `msm=`
    (rev 3.1), `repeats>1`, censoring, observation weights, mixed nodes, held treatment,
    data-tuned caps, learned regimens, separable effects. None is derived or measured.
    Settings refusals raise at `__init__`; design refusals in `fit` after `_refuse_design`,
    before any learner. `repeats` is checked before `n_folds` so it is reachable.
  - **Natural plan diagonal** = influence-curve variance (`np.var(ddof=1)/n`): a plan that moves
    no dose has ratio 1 and the diagonal form reduces to the curve's variance. Witness 6
    therefore checks `Sigma[d,d]` and `Sigma[d,n]`, not the probe's uncentred `vn_emp`.
  - **Disjoint static plans**: when no history reaches a dose both plans draw (e.g. "always" vs
    "never" at node 1), the carried term is zero and no regression is fitted. Found by the
    categorical static test; before the fix the covariance read nan.
  - **Failed diagonal**: `PolicyCovariance.quadratic` returns nan when a diagonal entry it reads
    is not positive, so a negative (failed) variance cannot enter a contrast through a large
    cross term. Needed for witness 4 with a negative constant regression.
  - **Witness 3** (residual at the observed dose, law B) and **witness 5** (200k law-B draw) are
    not written yet: they need fits on law B under the option at 5,000 / 200,000 rows and a Monte
    Carlo spread; open.
  - **Witness 6**: `tests/diagnostics/fix5_heavy_ratios/probe_variance.csv` holds the probe's
    `vd_base+vd_comdiag` and `cr_base+cr_comdiag` for reps 0 to 23 of
    `b1_pricing_exact_d5.parquet` (the exact-ratio d5 probe, which is what the shipped learner
    reproduces; the plan names `b1_diag_learners.py`, whose draws use learned ratios). Fast tier:
    LTMLE rep 0 and SDR rep 0; `run.py --probe` refits all 48. Verified exactly (rel <= 3e-16)
    on three draws during implementation.
  - **Witness 14**: unreachable as written (`repeats>1` needs `n_folds>1`, both refused); the
    median rule refuses the policy rule, tested.
  - **Warning texts (4.4)**: only `_POLICY_IN_USE_NOTE` ships, as a `policy_variance: bool`
    argument. The `"available"` advice is deferred to stage 6. Prepared texts:
    - available: "For a modified treatment policy, variance='policy_weighted' adds a standard
      error that reads the ratio at each row's policy dose and reports the larger of the two.
      It is validated only on the rows the support label names; on those rows it covers
      <reading>, where the BCa interval covers 0.908 to 0.923. See
      result.diagnostics.influence()."
    - in use (shipped): "The estimate is driven by few rows; the interval uses the larger of the
      influence-curve and policy-weighted variances. See result.diagnostics.influence()."
  - **Quadrature breaks**: `law_b_moments` adds breaks at `0.9 u` (p1 support top), `d_p3(0)`
    (p3 support bottom), and the points where a policy dose crosses a ratio jump (`0.5`, `5.5`
    for p4, `u - 2` for p2). Without them the diagonal form missed the moments by 2e-4 (p1, p4)
    and 3e-6 (p2, p3); with them it meets them to 1e-15. The probe `kappa_b_quad.py` lacked the
    p1 and p3 breaks, so its p1 to p3 kappas move slightly (see `quadrature.csv`); p4 is
    unchanged (3260.86, 2764.97).
  - **OracleRatio** went into `tests/studies/mtp_boundaries_common.py` (a study helper, not a
    test or an allow-list). Column order verified with a spy: node 1 `[A1, W1, W2]`, node 2
    `[A2, W1, W2, L2, A1]`.
  - **Thread limit (found in testing).** The HGB variance regressions ran with an unlimited
    OpenMP pool; beside busy processes a 1,000-row law-B fit took 174 s (0.7 s idle) and a
    5,000-row fit 2,339 s. They now run under `cleverly.learners._threads.thread_limit()`, like
    the nuisance fits; the probe draws still reproduce to 1e-10.
  - **Witness 5** shipped: seed-1 200,000-row law-B draw, `n Sigma[p4,p4]` = 3.205 against the
    quadrature 3.1356, MC SE 0.05 declared from seeds 1 to 3 (3.205, 3.237, 3.142); the curve's
    variance on the same draws read 3.60, 3.50, 2.69. About 25 s in the fast tier.
  - **Witness 3 not shipped: as specified it cannot pass.** On a 5,000-row law-B sample (correct
    outcome, exact ratio), both readings of the mutation (node residual against `Q_t` at the
    policy dose; or the final pseudo-outcome replaced by `Q_T` at the policy dose) move
    `n Sigma` by 1.4 to 1.7% for p1 and 2 to 8% for p4, while the across-sample SD over 8 draws
    is 1.5% (p1) and 7% (p4). Needs a plan decision: a paired criterion, a different mutation,
    or dropping the witness.
  - **Guard constants not added.** `BELOW_TAIL_SIZE` / `WALD_GATED_CELLS` /
    `TAIL_SIZE_NOT_COMPUTED` need the law-P tail sizes, and `law_p_moments` (numpy re-fit of the
    LTMLE/SDR own curves on 10^7 rows, 10^8 draws) and the law-B own curves of the primary and
    calibration learners are not written. Law-B EIF tail sizes are pinned in `quadrature.csv`
    (p1 ate 64, p2 255, p3 223, p4 52,158 / ey 44,224, p5 ate 3,120 / ey 2,357; orders 40 and 80
    agree to every digit). `tests/canonical/` untouched.
  - **Diagnostic.** `run.py` writes `reading.csv` (the 2.1 table, rebuilt exactly from the
    committed parquets), `quadrature.csv`, `diagonal.csv`; `--probe` refits the 48 draws.
    Probes 1, 2, 4, 5 and 6 (BCa numbers, learner screen, held-out preview) are not reproduced:
    their scripts live in this private repo and were not ported.
  - **Tests run.** test_policy_variance (72), test_mtp_tail_size, test_heavy_ratio_reading,
    test_mtp_boundaries_design: pass. Targeted existing files (serialization, sparse influence,
    refusal codes/paths/names, support rows/key/label/surfaces, option support, red-cell ledger,
    pricing and boundaries design, longitudinal summary/check summaries, contrasts, band
    defaults, MTP targeting/compositions/reading, ratio trim, fit configuration, SDR e2e and
    construction, Gateaux MTP, mixed node, documentation API, summary contract): no failure in
    the 90% that ran before the 7,000 s cap; mixed node, documentation API and summary contract
    re-run separately and pass; `nox -s docs` (-W) succeeds. The capability-row sweep is too slow here (first 30 cases pass in
    100 s); left to CI. ruff format/check over the tree and mypy clean.
- 2026-11-13: commits 863944e, e461317, 23abfc5, cfe15bd, c4ce9d0 pushed to
  `claude/project-thread-rjlmr8`. Stage 1 done except witness 3; stage 2 done for law B's EIF,
  open for own curves and law P; stage 3 OracleRatio done, guard constants open; stage 4 done
  except the probe re-runs.
- 2026-11-13: rev 3.3 witness 3 written (48f7258, pushed). 3a: exact-law `policy_residual`
  defect (each node's residual against its regression at the policy dose) moves the p4 diagonal
  form by +2.7% (3.1356 -> 3.2207): asserted > 1%. **p1 moves only +0.33% exactly, below the
  plan's 1% floor; not asserted, not adjusted; needs a plan decision** (the 1.5% the plan quotes
  was the sample move, not the exact one). 3b: on the fixed 5,000-row law-B sample (seed 1) the
  same mutation of the shipped code moves p1 +1.4% and p4 +7.9%, natural unchanged: asserted
  > 0.5% with 3a's sign (positive). Sign agrees for both plans.
  Stopped there: the stage 2-4 leftovers (numpy own-curve refits for law P on 10^7 rows and
  10^8 draws, law-B own curves by population normal equations, guard constants, probe 1/2/4/5/6
  reproductions, the 50-draw route pilot) and stage 5 (study module, design test, learner
  screen, pilots, timings, runner brief) were not started in this session.
- 2026-11-13: stage 2 to 4 leftovers, commits 6dc36b7, 74cb2e8, 26f1922, 52cfad8, d1a8ecf,
  effa979, 6a479ad, 817d5d5 (pushed to `claude/project-thread-rjlmr8`).
  - **Witness 3a, p1** asserted at the rev 3.3a floor: +0.327% > 0.1% (p4 +2.71% > 1%).
  - **Own curves in numpy** (`tests/studies/mtp_pricing_own_curve.py`,
    `mtp_boundaries_own_curve.py`), matched to cleverly's influence curves to 1e-8 (measured at most
    7e-10, law P tau5 LTMLE primary; others 1e-11 to 1e-14). Least squares by chunked QR (normal
    equations were too noisy for the spline GLM's stop rule). SDR's psi is mean(phi_1).
  - **Law P** (`law_p_moments.csv`): 10^7-row fits, 10^8 draws in 100 checkpointed chunks, 99%
    chunk-bootstrap band (10,000 resamples), n_kappa at the upper bound. tau5 price_down: kappa 2,045
    to 2,148, n_kappa 34,737 to 36,629 (so `N_P` = 73,600); tau5 price_up ey 1,908 to 1,928, ate 2,434
    to 2,464; tau3 price_down 2,600 to 2,662; tau3 revenue price_up 338; tau2 at most 689. At tau2 the
    quadrature (orders 24, 40, agree to 1e-8) lies inside every MC band.
  - **Law B own curves** (`law_b_own_moments.csv`), population normal equations on the quadrature
    grid, orders 24 and 40 agree to 6e-12. Calibration learners meet the EIF (p4 52,158 / 44,224; p5
    3,120 / 2,357); primary learners sit just below it (p4 ate 47,956 to 48,328).
  - **Guard constants** in the four study modules; `test_mtp_tail_size.py` derives them from the CSVs
    (check 1 plus three mutation controls). Below the rule: boundaries p4 truth rows and cells, **and
    the p5 contrast truth rows (atom_ltmle, atom_sdr) and the p5, p5_sdr calibration cells**
    (n_kappa 3,120 against n 5,000 / 2,000; rev 1 expected p4 only); pricing price_down at tau5 and
    **tau3** (2·n_kappa 5,282 to 5,324 > 5,000); the three tau5 calibration cells (1,928 at n 2,000).
    Gated: tau5 price_up truth rows (ate 2·2,464 = 4,928 ≤ 5,000, narrow), ey[p5] (4,714). Not computed:
    the 7 learned-ratio calibration cells at tau2/3 (revenue and cross-fit included).
    **Needs a plan decision for stage 5:** 6.1 lists no gated twin for the p5 contrast (least gated n
    6,400) or the p5/p5_sdr cells, so check 2 would fail for them; the conditional `price_down_tau3`
    twins are now required (least gated n 5,600); the `price_up_tau5` truth twins are not; the
    `up_*_tau5` calibration twin is 4,000, not the planner 5,600.
  - Decisions where the plan was silent: the property learners' LTMLE own curve (exact ratio) is the
    law-P EIF proxy, and for the revenue cell the revenue fit's; law-B own curves use the exact ratio
    (the limit of the binned oracle); only interval_calibration positives and primary truth rows are
    Wald cells (necessity and DR positives read bias and displacement); keys `scenario/estimand`, one
    key per lmtp/cleverly pair; tail sizes stay in CSVs read by the test, so the study modules gain no
    import; the twins' check 2 is left to the new study. A learned-ratio cell whose EIF lower bound
    already puts it below is classed below.
  - **Probes** (`probes.py`, `run.py --probes ... --checkpoint DIR`, about 6 CPU-h), summaries
    rebuilt and cited numbers pinned by `test_heavy_ratio_probes.py`. Probes 1, 2, 4, 5 (law P), 6
    (law P) and the learner screen reproduce the plan's numbers. Differences: law B probe 5/6 read the
    oracle binned density at the policy dose (the probe read the exact ratio), so third decimals move
    (probe 5 law B correct max SE ratio 1.04 to 1.105, plan 1.04 to 1.10; primary share 0.66 to 0.68,
    plan 0.66 to 0.67; probe 6 p2 max d5 coverage 0.920 to 0.953, plan 0.913 to 0.953). Screen
    q1q_initial_d5 mean 2.355 rounds to 2.35 (plan 2.36). Probe 2's ey row reads 23 of 63 (its draws
    were chosen on the contrast).
  - **50-draw pilot not run**: the twin route is fixed by 4.6 and open question 4 (exact ratio on the
    classifier route, law-B `OracleRatio`, pinned to the closed form at 1e-12); rev 3 dropped the rev 1
    classifier-versus-density tolerance test the pilot would have sized.
  - Verification: ruff format/check over the tree and mypy clean; test_mtp_tail_size + test_mtp_own_curve
    47 passed; test_heavy_ratio_probes 20 passed; test_heavy_ratio_reading, test_mtp_pricing_design,
    test_mtp_boundaries_design, test_study_provenance, test_policy_variance 308 passed;
    `git status -s tests/canonical/` empty.
  - Still open: stage 5 onward.
- 2026-11-13: impl-review remediation (commits e29ddfc, 9f96c6b, 37f8494, 43e8061, 6501768 and
  the refusal-scan allow-list commit, pushed). Majors 1, 2, 4 (restructure) and minors 1 to 5 fixed,
  plus nits 1 and 2 as comments. Major 3: probes 1, 2, 4, 5, 6 and the screen were already pinned;
  the cited linearized BCa span 0.908 to 0.923 is now pinned too. A/B replay: resumable driver
  (scratchpad fix5-remed/ab_driver.sh, one `replay --studies <slug> --replicates 20 --jobs 4
  --write` per study and side, threads 1; base worktree at 1702164, branch worktree at 9f96c6b).
  At handback, 51 of 132 studies have run on both sides and `compare --rtol 0` finds them equal.
  The rest of the run is still going, detached. Finish with assemble.py, then compare A_all B_all.

## 2026-11-13: stage 5 (study declaration), stopped on the coverage-floor control

- Committed `8fcfa99` (cleverly-tmle, pushed): `tests/studies/canonical_mtp_policy_variance.py`,
  the driver. Primary scenarios are the 8 coverage twins at R = 1,600, sized from the three CSVs
  (72,800; 73,600; 5,600 x2; 6,400 x2; 104,400 x2). The tau3 and atom twins carry the option on
  every replicate as reported `<twin>_policy` scenarios from the same fits. The Wald
  coverage-floor control on the twins is the extra artifact `coverage-controls.csv`.
- Choices where the plan is silent: the coverage twins are primary scenarios rather than a
  `tail_coverage` property family, because the primary path already gates bias, the floor and the
  0.1 to 10 SE screen per truth row. The p4 coverage twins are named `p4_{ltmle,sdr}_tail`. The
  screen reads both candidates off one fit per draw by wrapping `estimator._policy_matrix`.
  Check: on one draw of `lawP:price_down:3` and `lawB:p2`, the d3 SE equals a separate d3 fit to
  5 digits, for both estimators.
- Screen launched (2 jobs, `diagnostic` stream). Resumable parts are in
  `scratchpad/fix5-stage5/parts`; the run writes `screen.csv.gz` there. It is not committed or
  read yet.
- **Stopped: the coverage-floor control (SE x 0.70, CP99 upper < 0.90) on the gated option rows
  has no power on conservative rows.** Read from probe5_rows (Jeffreys predictive, P that the
  control fails as required):
  - `pricing_*_tau5` (d5, 500 draws, R 2,600): controlled coverage 0.908 to 0.912, P 0.035 to 0.062;
  - `p4` option calibration (d3, 800 draws, R 2,800): LTMLE 0.997 to 0.999; SDR 0.50 (ate) and
    0.875 (ey);
  - `boundaries_*_p4` (300 draws, R 1,000): 0.41 to 0.79.

  The plan requires at least 0.95 per control, and under `gated` a control that does not fail
  raises. Options for a plan decision:
  - (a) put the coverage-floor control on the Wald rows of the same fits. It tests the same
    instrument (CP floor at that R), and the probes give a controlled coverage of 0.79 to 0.85;
  - (b) scale the factor by the row's SE-ratio point;
  - (c) a smaller factor on option rows.

  Recommended: (a).
- Wald control check reproduces the plan: Jeffreys over the 1,000 committed draws gives 0.954
  to 0.991 at R 2,600 (at most 2,440 covered).

## 2026-11-13 (later): stage 5 resumed under rev 4.1, stopped on the sizing rule

- Commits (cleverly-tmle, pushed):
  - `058c8e2`: properties module, design test, and `tests/canonical/mtp_policy_variance/`;
  - `6d3656d`: screen rows, d5;
  - `7dac79b`: pilot rows.
- **Coverage-floor factor (rev 4.1).** `COVERAGE_FLOOR_FACTOR = 0.55`, computed by the design test
  from probe-5 (Jeffreys at declared R).
  - At 0.55 the minimum power is 0.99998.
  - At 0.60 the minimum is 0.90 (`pricing_ltmle_tau5` ate), so 0.60 fails.
  - The calibration cells are read on the ate only, the one quantity they gate.
- **Screen** (400 draws each, both candidates, 2 jobs, 3,093 s wall): all 16 cells of both
  candidates are in [0.93, 1.25]. d5 max 1.106 (`lawP:price_up:5` SDR ate), d3 max 1.162
  (`lawP:price_down:3`), so the choice is **d5**. `VARIANCE_LEARNER` is unchanged.
- **Choices where the plan is silent:**
  - option calibration is its own family `policy_calibration`, with the clause in place of the
    band;
  - the reporting twin `up_learned_classifier_tau5_twin` is in `reporting_calibration` with no
    controls (it gates nothing);
  - `tail_option` holds the large twins' option on 400 property draws;
  - the sizing rule's predictive model:
    - SE ratio ~ N(pilot, sd_P^2 + sd_R^2), with sd_P the pilot bootstrap SD;
    - Jeffreys on coverage;
    - bias ~ N(b_P, 1/P + 1/R);
    - family-wise is the product over gated positives, and each control must be >= 0.95;
  - the Wald control pools the 1,000 committed draws with the pilot.
- **Smoke** (2 replicates, 2 jobs): the primary phase runs every twin and writes every artifact
  in 36 s (the manifest step needed the pilot CSV, now committed). The property loop runs every
  cell, including the SuperLearner one, in 140 s. Summary roles and counts were read by code.
- **Budget at the planned R**, from pilot seconds (with idle rev-4 times for unpiloted fits): 39.1
  CPU-h, 49 with the margin. The pilots took 18,800 rows, about 5 CPU-h.
- **Stopped: the sizing rule cannot meet 0.95.** Family-wise at planned R is 6e-5; at R = 40,000
  everywhere it is 0.03, so R alone cannot reach it. Per-row readings (pilot, 400 draws):
  - **Calibration twins** (Wald): SE ratio 1.008 to 1.034, P 0.47 to 0.62 at 3,600, 0.74 to 0.87
    at the cap. With pilot values taken as true it is 0.64 (`p5_twin`, 1.034) to 0.97. The twins
    read slightly conservative, and the band's upper end binds.
  - **`pricing_ltmle_tau2` option** (gated): SE ratio 0.929 (ate) and 0.966 (ey), coverage 0.9175,
    so P 0.15 and 0.58. The Wald rows read 0.918 and 0.95; the option barely moves them.
    Possibly a real red-narrow (the committed Wald rows read 0.968 to 0.978).
  - **`pricing_ltmle_tau3_tail` Wald twin**: SE ratio 0.92 and 0.917, coverage 0.91, so P 0.27 and
    0.23 (cap 0.65 and 0.59). A possible red Wald twin in regime. The SDR tau3 twin reads 0.98.
  - **Rows that R can fix** (if the rest were fixed): the primary twins need R 24,800 under the
    predictive rule; `boundaries_sdr_p4` (SE ratio 1.017, P 0.73) hits the cap. The
    coverage-floor control on `pricing_ltmle_tau5_tail` ate reaches 0.856 at 1,600.

  The plan allows doubling a row's pilot. It would need to grow several-fold on many rows, and
  the budget would grow with it. Needs a plan decision on the sizing model (predictive vs
  plug-in), the family-wise scope, pilot sizes, and how to treat the two LTMLE readings.
- Draft runner brief: `rows/Fix-5/runner-brief.md`. Its budget is marked pending.

## 2026-11-13 (evening): rev 5 applied, round 2 run, ready for the declaration commit

- Commits (cleverly-tmle, pushed): `df0e736` round-2 pilot rows (`ROUND_TWO`, `pilot_draws`;
  round 1's 18,800 rows byte-identical); `f599d24` the sizing rule S1 to S4 in
  `mtp_policy_variance_properties.py` (`sizing_table`, `sized_replicates`, `round_two_sets`,
  `at_target_product`, `plugin_product`, `chosen_twin_floor_factor`), the counts, the twins'
  factor 0.65, the primary R 1,800, the rev 5 expected readings in the declaration docstring, and
  the design test (33 passed).
- **Round 2** (diagnostic stream, 2 jobs, 4.2 CPU-h): S3 on round 1 flags exactly the five plan
  sets. Extended readings, all inside their passing regions, no departure confirmed:
  `p4_twin` 0.985 / cov 0.945 (2,000); `p5_twin` 1.002 / 0.947; `p5_sdr_twin` 1.001 / 0.949;
  `pricing_ltmle_tau2` option ate 0.997 / 0.946, ey 1.006 / 0.953; `pricing_ltmle_tau3_tail`
  Wald ate cov 0.944 (ratio 0.997), ey cov 0.940 (0.996) on 3,000.
- **Final counts**: `pricing_*_tau5` 6,000; `pricing_*_tau2` **3,600** (plan 4,000: with the
  2,000-draw tau2 pilot the configuration's largest c falls below `C_FIT`, so c = 1.069 and
  `R_target` = 3,600); `boundaries_*_p4` 3,600; `p4_*` 3,600; `p4_twin` 4,800; `p4_sdr_twin`
  4,800; `p5_twin`, `p5_sdr_twin` 4,000; `up_oracle_tau5_twin` and its reporting sibling 4,000;
  primary 1,800.
- **Products**: at-target (gate) 0.979 at the declared counts, 0.973 at `R_target`; plug-in at
  the pilot points 0.972; predictive 0.133 (descriptions). Weakest control 0.989 (twin floor
  control, `pricing_ltmle_tau5_tail` ate, factor 0.65); 0.70 gives 0.873.
- **Choice where the plan conflicts with itself**: rev 4.1's "largest factor with power" on the
  option rows, recomputed at rev 5's higher counts, picks 0.60 (min power 0.957) instead of 0.55.
  Kept 0.55 per rev 5 ("the option rows keep 0.55") and S4 (a declared factor changes only where it
  lacks power). The design test now chooses the factor at the counts it was fixed at
  (`FLOOR_FACTOR_COUNTS`: tau5 2,600, p4 2,800, boundaries 1,000) and checks 0.55 keeps power at
  the declared counts. Needs a nod before the declaration commit.
- **Smoke** at `f599d24` (clean worktree, 2 jobs, load ~6): primary 31 s, every artifact
  written, then exit 1 on the coverage-floor control audit (expected at 2 replicates); properties
  106 s, 188 rows, 94 cells, cells, roles and counts read by code with no problem.
- **Budget**: 51 CPU-h measured (29.4 from pilot seconds, the rest idle timings), 64 with 25%
  margin; brief updated (`runner-brief.md`), only the declaration commit hash is missing.
- Verification: `ruff format` and `ruff check` over the tree clean; `mypy` clean (233 files);
  `pytest tests/unit/test_mtp_policy_variance_design.py tests/unit/test_mtp_tail_size.py
  tests/unit/test_study_provenance.py` 209 passed; `git status -s tests/canonical/` empty.
- 2026-11-13 (later): coordinator decisions applied. (1) Option-row coverage-floor factor follows
  rev 4.1's rule at the declared counts: **0.60** (lowest probe-5 power 0.957; 0.65 lacks power),
  computed by the design test at `REPLICATES`; `FLOOR_FACTOR_COUNTS` removed. Pilot-based S4
  power of the option floor controls at 0.60 is 0.998 or more. (2) `pricing_*_tau2` R = 3,600 as S1
  computes it, accepted. Commit `38eab09`, pushed; design test 33 passed, ruff and mypy
  clean. Products and the brief are unchanged (the factor gates no positive row and costs no fit).

## 2026-11-13 17:00Z: A/B replay of the default path (parent thread)

Per study, `replay --studies <slug> --replicates 20 --jobs 4`, threads 1; side A worktree at main 1702164,
side B at 9f96c6b (later commits change tests only). `compare A_all B_all --rtol 0`: 131 of 132
studies equal bit for bit, 0 errors. `adaptive-tmle-selective` differs on 40 entries, but it is
nondeterministic on the base: two side-A runs differ on all 40 rows (median |d estimate| 2.0e-5,
max 0.0072; A vs B median 2.9e-5). Not moved by Fix-5; reported to the coordinator as a defect
outside the row (TRACKER rule).

## 2026-11-13 (night): design-review fixes and the declaration commit

- Declaration commit **`a1c62db0`** (cleverly-tmle, pushed; HEAD equals upstream). It applies
  `design-review.md`:
  - S1: `sdr_default_pseudo` R 600 → **1,200**, `trigger_replicates()` (least multiple of 400
    detecting a true Wald coverage of 0.92 with 0.95; 800 gives 0.80), checked in the design test.
  - S2: the docstring's red-cell reading states the guide's finite-sample route, the 3,000-draw
    confirmation for truth twins and what a band twin's upper excursion means (validity kept,
    stated limit "conservative in regime"); a `red_route` summary column reads the first two
    conditions by code for each red calibration twin.
  - S3: `regime_contrast(primary, properties)` (99% Newcombe interval, pinned to Newcombe 1998)
    reads each `pricing_*_tau5_tail` row against the n = 5,000 Wald control. It needs both phases,
    and the harness gives no hook that sees both, so the registration computes and publishes it
    from the committed artifacts (declared). The design test exercises it on the pilot, with a
    mutation control.
  - S4: `q1_coverage` columns (lowest SE quartile, CP99) on option and Wald rows of
    `pricing_*_tau5`, `boundaries_*_p4`, `p4_*`; the gated nominal clause on the four `tau5`
    option rows (CP99 upper >= 0.95, `red: below nominal`, accounting clause
    `coverage reaches nominal`). It holds with about 0.995 at the target at any R, so `R_target`
    is read without it and the at-target product carries it: **0.960** (>= 0.95).
  - N1, N3, N5 in the docstring; N2: the M2 RMS reading and the learned expectation are code-read
    labels, and the "coverage at least the Wald rows'" expectation is dropped. N7: `EXTENDED`
    extends `p4_sdr_twin` and `up_oracle_tau5_twin` to 2,000 draws (0.8 CPU-h): 0.994 / cov 0.947
    and 0.976 / 0.941, so S2 sets `p4_sdr_twin` 4,800 → **4,000** and `up_oracle_tau5_twin` (with
    its reporting sibling) 4,000 → **6,400**.
- Products: at-target 0.960 (0.955 at `R_target`); plug-in 0.974 and predictive 0.285
  (descriptions). Weakest control 0.989. Factors 0.60 (option) and 0.65 (twins) unchanged.
- Smoke at `a1c62db0` (clean worktree, 2 jobs): primary 28 s, both expected gate blocks in order;
  properties 101 s, 188 rows, summary read by code with no problem.
- Budget: 57 CPU-h measured, 72 with margin, about 4.5 h wall at 16 jobs; stop at 9 h wall.
  Brief updated (smoke expectations, hash, queue row 58 with `--jobs 16`, status `queued`).
- Verification: ruff format/check over the tree and mypy clean; design test, tail-size and
  provenance tests 214 passed; `git status -s tests/canonical/` empty.

## 2026-11-14: registration and stage 6

- Eric 00:11Z: retire `X40-sdr-heavy-ratios` (plan Decision). Release freeze lifted 01:01Z.
- The stage-6 helper stopped at a usage limit after merging main with the Fix-3 composition
  (b74a04b6); the thread finished stage 6 itself. Commits 852289f4 (registration: page, grid row,
  screen row neutral, regime-contrast test), 8dd26397 (`wald_policy` licences on G39.*.tau2/tau5,
  G10.continuous, G24.mtp.in_sample; tail notes), 4be3087f (warning advice), 540ab16b (docs,
  roadmap owners closed as standing records), then the hook and provenance declarations.
- Implementation review `impl-review-stage6.md`: APPROVE WITH FIXES (0 must, 7 should, 11 nits),
  all applied except N10 (no screen sentence for `G39.ltmle.tau3_revenue`; its option reads
  experimental with the generic reason, which is correct).
- Plan 7.4 tutorial refit not needed: the notebook prints `support.reason`, which does not
  include limits, and `tests/unit/tutorial_semantics/sequential_pricing.py` pins that reason.
- Design-conflict control for the advice: covered by the percentile-bootstrap control (a setting
  conflict) and by the shared conflict helpers the refusals use.

## 2026-11-14: merged and closed

- cleverly-tmle #645 merged at 709e2207 after CI went green on b4cc2c7c. CI fixes before the merge:
  the 17 clauses of `mtp-policy-variance` were bound in `clause-bindings.csv` (the witness search
  bound all 17), the new `variance` keyword was given its repeat witness (the refusal test), and
  `wald_policy` was added to the checked-kind list. Two mutation anchors from main's stopping-rule
  composition were moved onto the `_half_width_interval` layout. The natural regime's exact
  variance tie was made to accept either label (3.11 rounds it differently).
- Row closed with `close-row --force`: the remaining "still named by" hits are bare-filename
  matches (`plan.md`, `sources.md`, ...) in other rows, not references to this row's files. X6's
  one real reference now points at the archive.
