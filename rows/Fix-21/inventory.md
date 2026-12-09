# Fix-21 rerun inventory

2026-12-07. Read-only inventory of cleverly-tmle at 8d08724e (branch `claude/project-thread-u176r5`, main 7fec4e78 is
its parent). Nothing was run except cheap law draws and `learner_assessment_families.counts_of`.

## 0. Findings that change the plan

1. **Every registered study that fits either engine moves.** The rule (a row with T > tau, or a censoring at exactly
   tau, in some draw) holds in every draw of every study below, not only "some". Measured on 20 draws at the declared
   n of each law (`scratchpad/inventory/share.py`): the share of rows with T > tau is 0.24 to 0.31 for the base law
   family (tau = 2.32 / 3.24 / 1.86 / 2.69 / 3.75 / 3.25), 0.50 for early-interval `weibull_admin` (tau = 0.77), and
   the minimum over draws is never below 0.20. Time is continuous, so no survival-law draw has T == tau. The
   longitudinal law has no row past tau but 0.39 to 0.42 of the units are censored at exactly tau = 30 (END = 30, last
   target 30), so item 2 moves it in every draw. **No study is "unmoved", and no draw is unaffected, so a targeted
   rerun (testing-strategy "Targeted reruns") has nothing to reuse: every study reruns whole.**
2. **Part A's power design fails by more than the plan says.** The switch knots are C's medians (event 1.005, censoring
   1.156, `_survival_calibration_laws.py:328-336`), but each law's cut (the engine's tau) is its own t80:
   NPH 1.193, NPHc 0.989, CW 1.218, CWc 1.008. NPH keeps only [1.005, 1.193] of its post-switch segment; **CW keeps
   [1.156, 1.218]; NPHc and CWc have their knot after the cut (1.005 > 0.989; 1.156 > 1.008), so the window fit sees a
   correctly specified model and the power is the size.** D4 (NPHc) and D6 (CWc) cannot pass a power gate under the
   window fit at any switch size; their knots must move inside [0, t80] of the c law. This agrees with the committed
   search, where NPHc already needed 1.6 (lambda 4.1 at 0.9). The plan names NPH, NPHc, CW, CWc for the size search; add
   "move the knot" for all four, not only CW.
3. **continuous-survival-concrete P1a is not moved by the engine.** `concrete_initial_form`
   (`continuous_survival_concrete.py:338-372`) fits the study's own `ConcreteCoxHazard` on every row and is compared
   with R's g-computation; it never calls the engine. So the gated parity verdict (max difference 8.3e-6 against 1e-5,
   `verdicts.csv`) is unmoved. What moves: the P3 gated row `p3_cleverly_bias_within_margin` (0.089 against 0.2), the
   reported P1b agreement (the engine's plug-in, now window-fitted, against concrete's all-row plug-in), `paired.csv`
   and the P2 rows. The R side (concrete) needs no rerun.
4. **Two bootstrap studies are 1,060 of about 1,580 CPU-hours.** `continuous-survival-bootstrap` (580) and
   `-cross-fitted` (480) refit 501 times per replicate. They are the only items that cannot go to a cloud runner in
   under 24 hours and have no shard flag. The row thread should decide whether they ship "pre-fix, labelled" (plan 9.1)
   while everything else reruns.
5. **Longitudinal "exposed rows".** `continuous-time-longitudinal` routes five bias rows (rule cause 1 at days 10/20/30,
   `mechanism_correct` never cause 1 day 30 and the always-minus-never difference) as exposed
   (`regenerate.py` docstring, `study.EXPOSED_ROWS`). The censoring coefficient is the thing the fix moves (0.36 to
   0.52-0.60 on X131's frame), so these rows are the ones most likely to change; a changed set is a finding, not a
   defect of the rerun. The declared route covers only a red on the bias clause.
6. **Fast suite stays green on stale artifacts.** See section 3.

## 1. Per-study inventory

CPU-hours are cloud-core hours from the study's own budget text (module/regenerate docstrings, pilot-diagnosis). The
`run.log` wall times are mostly merge runs (5.7 s Part A, 20 s families, 67 s longitudinal), so they are not compute.
Every declared run needs a clean pushed tree, every BLAS variable at 1, and `--output` outside the repo.
Generic command (G): `export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1; python -m tests.canonical.<dir>.regenerate --output <empty scratch> --jobs $(nproc --all)`.
Manifests marked "composite" (`targeted_underflow_rerun`) carry an earlier baseline plus replaced keys; a full rerun
writes a plain manifest and retires that chain (check `tests/canonical/underflow-rerun-plan.json` consumers).

### continuous_survival (X91 G) - moves
- Modules: `tests/studies/continuous_survival.py`, `_law.py`, `_properties.py`. Law: constant hazards, censoring
  exponential 0.15 (`continuous_survival_law.py:52,153`), no administrative end; TIMES (0.46, 1.12, 2.32) (`:58`), tau =
  2.32, no restricted horizon. 0.24-0.28 of rows past tau per draw (T == tau: none). Also the dependent-censoring and
  positivity laws (`:153` with `dependent_censoring`; reported cells).
- Cells: primary `both_cf_1k` 7,600; robustness 3 x 4,800; calibration 3 x 3,200 (all n = 1,000); reported `both_fs_1k`
  1,000, `both_fs_4k` 400, `both_cf_4k` 400, `positivity_4k` 400.
- Design artifacts: none read hazards past tau. Truths are quadrature of the known hazards; TIMES are event-time
  quartiles of the law (not an engine fit). Pilot `continuous_survival_pilot.csv.gz` (engine fits, sized the counts):
  stale, not re-derived. Controls: `hazard_wrong` `CoxHazard("treatment")` and `censoring_wrong` act inside [0, tau];
  no cell has its alternative after tau. The wrong-hazard controls (bias 0.87 SD in the pilot) and the
  dependent-censoring cell lose the censoring events after tau (about 25% of rows); re-read their power.
- Cost: about 65 CPU-h by per-fit seconds (7,600 x 5.8 s, 24,000 property fits, 4k fits at 60-120 s), 94 job-hours at
  the recorded laptop run (`run.log`: 56,294 s, `--jobs 6`). Unsharded, so one machine: about 22 h on 4 cloud cores
  (over the "shard if more than 24 h" edge); local is the likely placement. No R.
- Regenerate: G with `continuous_survival`. Composite manifest (2 replaced keys).

### continuous_survival_bootstrap (B1 in-sample) - moves
- Law is the base law (`continuous_survival_bootstrap.py:67-68`); n = 1,000, tau = 2.32. Percentile bootstrap refits
  through `_initial` (plan section 6), each resample keeps the rows past tau.
- 3,200 replicates x 501 fits at 1.30 s (`regenerate.py:66`): about 580 CPU-h, local. Recorded laptop run: 384,382 s at
  `--jobs 16` (exit code 1, a red primary row). Pilot `continuous_survival_bootstrap_pilot.csv.gz`, `pilot-diagnosis.md`.
- Design artifacts: none outside the engine. Reads (`calibration.csv`, `paired-wald.csv`, `early-time.csv`) all move.
- Regenerate: G with `continuous_survival_bootstrap`, local; no shard flag. Composite (33 replaced keys).

### continuous_survival_bootstrap_cross_fitted (B2) - moves
- Same law and n. 1,000 replicates x 501 fits at 3.46 s (`regenerate.py:29`): about 480 CPU-h, local (recorded
  219,236 s at 16 jobs). `reporting` policy, no gate.
- Regenerate: G with `continuous_survival_bootstrap_cross_fitted`. Composite (19 replaced keys).

### continuous_survival_causes (L1, L3) - moves
- `continuous_survival_causes_law.py:95` censoring exponential 0.15, no end; one-cause TIMES (0.58, 1.48, 3.24)
  (`:202`), three-cause (0.37, 0.90, 1.86) (`:203`). Past tau: 0.28-0.31 (L1), 0.24-0.26 (L3).
- Cells: l1/l3 primary 7,200 each; calibration 3,200 per law; double robustness 1,600 per cell (9 cells).
- Design artifacts: Law.event_time_quartiles (law only). Pilot csv stale.
- Cost: 28.3 CPU-h (42 with margin, `regenerate.py:67`); 7-11 h on 4 cores; cloud, unsharded.
- Regenerate: G with `continuous_survival_causes`. Plain manifest.

### continuous_survival_concrete (comparator phase) - moves (Python rows), see section 0 item 3
- Base law, n = 1,000, 500 draws x 3 cells (`continuous_survival_concrete.py:120-121`), tau = 2.32.
- Cleverly-side seconds from `replicates.parquet`: 4.2 CPU-h. R side: 31 CPU-h (concrete, Docker, local only), which
  needs no rerun because its inputs (the draws) do not move; `run_phase` resumes only from its own scratch
  (`r-checkpoints`), so the brief must carry the committed R rows or rerun R.
- Design artifacts: the study's own mirror and tolerance (`INITIAL_TOLERANCE` 1e-5) read all rows, not the engine:
  unmoved. The reported P1b "own form against concrete" reads the engine: moves.
- Regenerate: `python -m tests.canonical.continuous_survival_concrete.run_phase --output SCRATCH --jobs J [--r-cores N] --publish`.
  Not a `regenerate.py`; Docker; never in CI. Plain manifest.

### continuous_survival_early_interval (A2) - moves
- Laws (`continuous_survival_early_interval_law.py`): `rare_cause1` TIMES (0.70, 1.77, 3.75), `mid_rare_cause1` (0.63,
  1.57, 3.25), `weibull_admin` (0.12, 0.36, 0.77) with uniform administrative censoring on (0.4, 2.5) (`:56,108`), base,
  `heavier_weights`. Past tau: 0.26-0.27 everywhere except W2 at 0.50.
- W2 flag: 82% of its administrative censorings lie after tau = 0.77 and leave the fit, so the cell's staggered-entry
  stress is now exercised only on [0.4, 0.77]. It is a coverage cell, not a power cell; the claim it carries should be
  re-read ("administrative censoring touches the upper quartile only" now holds more literally).
- Cells: five at about 6,000 replicates (n = 500, 1,000, 4,000), 359,952 rows. Pilot `..._pilot.parquet` stale.
- Ship rule: `ship-rule.csv`, `share-floor.csv`, `variant-readings.csv` choose the shipped interval; they are recomputed
  from the rerun and could flip.
- Cost: about 110 cloud CPU-h (`regenerate.py:8`), four shards of under 24 h.
- Regenerate: `--shard i/4 --output D_i`, then `--merge D1 D2 D3 D4 --output OUT` (`primary_shards.py`). Plain manifest
  with `shards`.

### continuous_survival_functionals - moves
- Base law, `restricted_horizons=(2.32,)` = TAU = last target (`continuous_survival_functionals.py:142`,
  `_law.py:33`), so tau = 2.32. 14,800 primary + 3 x 3,200 calibration + 1,000 necessity fits (n = 1,000).
- Design artifacts: RMST/RMTL truths are closed form to TAU. Necessity reading (1,000 risk-only fits) reads the plug-in
  bias and may change; it carries no verdict. Pilot csv stale.
- Cost: about 34 CPU-h, 52 with margin (`regenerate.py:44`): about 13 h on 4 cores, unsharded cloud.
- Regenerate: G with `continuous_survival_functionals`. Composite (1 replaced key).

### continuous_survival_variance (V1-V7) - moves
- Laws `continuous_survival_variance_law.py` (base, `rare_cause2` TIMES (0.52, 1.29, 2.69), `heavy_weights`,
  `quadratic`); censoring exponential 0.15, no end; past tau 0.26-0.27. Cells v1..v4, v7 at 6,000 (v3 at n = 500).
- Ship rule: `ship-rule.csv`, `candidate-readings.csv`, `floors.csv` decided `variance="switched"`; recomputed from the
  rerun and could flip.
- Cost: about 40 CPU-h, 60 with margin (`regenerate.py:65-72`); slowest cell V2 10.4 CPU-h. Unsharded cloud, one job
  per cell.
- Regenerate: G with `continuous_survival_variance`. Composite (1 replaced key).

### continuous_time_longitudinal (E2) - moves (item 2 only)
- Law CT and CT-day: END = 30.0 (`continuous_time_longitudinal_law.py:91`), TIMES (10, 20, 30) (`:93`); every unit
  followed to day 30 ends with a row at exactly 30 and event 0 (`sample_ct` `:295`, `sample_day` `:344`): measured
  0.385-0.416 of units in every draw. No row past tau.
- Cells: `day_cf` and `cont_cf` 3,200 each, `mechanism_correct` 2,400, `outcome_correct`, `both_wrong` 800, and the X70
  `ltmle_daily` pairing (400, discrete LTMLE, unmoved but runs inside `day_cf`'s replicates).
- Design artifacts: truths, capped truths, feasibility and `PANEL_RISKS` are Monte Carlo of the law (no engine).
  `continuous_time_longitudinal_pilot.csv.gz` holds engine fits: 400-1,200 draws per cell and the `plugin_limit` fit
  (one fit at n = 200,000, `pilot.py:96`). The plug-in is a g-formula of cause and visit hazards, which the cut leaves
  at tau, so `plugin_limit` should barely move; the primary pilot rows do. Pilot cost at the recorded seconds: about
  20 CPU-h (not rerun by the precedent of `family_regen/record.json`, which states the pilot record is not
  re-derived). The exposed-row set and the 0.95 remainder family pass were derived from that pilot.
- Cost: 159.5 CPU-h (`pilot-diagnosis.md`: `day_cf` 19.1, `cont_cf` 127.2, others 13.1); three shards of 53.2 CPU-h,
  13.3 h each on 4 cores.
- Regenerate: `--shard i/3 --output D_i`, then `--merge D1 D2 D3`. Plain manifest with `shards`.

### refuter_calibration_continuous_survival (X101) - moves
- Base law (size cells), power law with raised beta (`POWER_BETA`, `POWER_CAUSE2_ARM`), targets the quartiles
  (tau = 2.32), refutation refits through `_initial`. n = 1,000.
- Cells: size 8 x 600 trials, power 12 x 50, two reporting cells x 100; 41 fits per trial.
- Design: power alternatives are the four risk differences at 1.12 and 2.32, both inside tau, sized from the exact law
  (stale-row share, halved/doubled SE exact), so no power cell has its alternative after tau. The pilot (200 trials, family
  pass 0.92 at 600) is engine-fitted and stale; `DECLARATION_PENDING` is empty.
- Cost: about 26 CPU-h (34 with margin; `README.md:93`), 8.5 h on 4 cores. Unsharded cloud.
- Regenerate: G with `refuter_calibration_continuous_survival`. Composite (1 replaced key).

### survival_calibration_continuous (X131 Part A) - moves, needs a design change first
- Weibull laws; the engine's tau is each law's t80 (`survival_calibration_continuous.py:153,443`), so 20% of rows are
  past tau by construction. The oracle cells O1-O3 (true curves, 9,000 draws, minutes) also move, through
  `pit_reading(last=...)` (`:593-616`).
- Design artifacts computed outside the engine: `survival_calibration_continuous_switch.json` and the module
  `survival_calibration_continuous_switch.py:107-135` (limit Cox fits on all follow-up, `grid` cut at `cut` only for the
  curves); `survival_calibration_continuous_p0.json` (fit part: 2,000 fits, 1.5-1.7 CPU-h, engine; oracle part: no
  engine, unmoved); `..._wald_diagnosis.json` (oracle draws, unmoved). The design test
  (`test_survival_calibration_continuous_design.py:232-260`) reads the switch json and recomputes with the module's own
  all-follow-up limit fits, so **it stays green on the stale design**.
- Power alternatives (section 0 item 2): D1 NPH partly after tau; D3 CW almost entirely after tau (knot 1.156, cut 1.218);
  D4 NPHc and D6 CWc entirely after tau (knots 1.005 and 1.156, cuts 0.989 and 1.008). D2/D5 (INT) are readings.
- The declaration says every key but D4's 36 must reproduce the void run's per-fit record (`regenerate.py:73-80`);
  that check cannot hold after Fix-21 and must go with the redesign.
- Cost: about 15 CPU-h declared (15,500 property fits at 1.9-4.4 s + 1,000 primary) plus P0 fits (about 1.7) plus the
  switch search (under 1): about 18. Two shards.
- Regenerate: `--shard i/2`, `--merge` (`sharded_run.py`). Plain manifest with `shards`.

### learner_assessment_families (X130/X132) - moves only on law CS
- Which cells fit an engine: only law CS, i.e. `P-ok-CS`, `P-gdrop-CS`, `P-gSL-CS`, `oracle-CS`
  (`_learner_assessment_families_laws.py:510-523`, `cs_law.TIMES`, tau = 2.32, base law at n = 1,000, no end). Law S
  (mediation) and law L1 (point) fit no continuous-time engine. `P-se-CS-i/ii/iii` are screen-only (SCREEN_RECORD
  chosen = None).
- CS property cells: `families_direct` (3 pipelines x 1,000 draws, estimates read), `families_history`
  (200 keys each: family, history, slope, K3, K4, `calslope[propensity]`, `error[propensity]`), `families_ladder`
  (P-ok-CS 200 keys x subsample refits: downward, scaled, upward), `families_drift` (P-ok-CS 50 keys x 80 refits),
  `families_oracle` (oracle-CS 1,000). The propensity reads are engine-independent but ride the same fits.
- Design artifacts: `screen/` (SCREEN_RECORD ratios 1.04, 10.9, 5.8, engine) and `pilot/` (stop rules, caps, switches)
  are engine-fitted and stale; `family_regen/record.json` already sets the precedent "pilot record not re-derived".
- Cost: CS keys only, 36.3 CPU-h at declared seconds, **about 14 at the pilot's measured seconds** (ladder 6.2, drift
  4.4, direct 2.0, oracle 0.5, history 0.4). A targeted rerun by pipeline is consistent with the manifest's existing
  `targeted_family_regeneration` mode, but it must replace all CS keys and recompute every gate (G-rules, K-controls,
  slope rules), which also read CS rows.
- Regenerate: `python -m tests.canonical.learner_assessment_families.regenerate --shard i/k --output D_i`, then merge
  (flags `--shard`, `--scale`, `--screen`, `--pilot`); a CS-only key filter does not exist today (X132's slope
  regeneration ran L1 only) and would have to be written under the targeted-rerun conditions.

### Checked and unmoved
- `learner_assessment_longitudinal`, `learner_assessment_point`, `learner_assessment_dose`, `learner_assessment_reassignment`:
  no import of `cleverly.survival`, `ContinuousSurvivalTMLE` or `ContinuousLongitudinalTMLE` (their `hazard_learner` is
  the discrete dose-response learner). Unmoved.
- `point_survival*` (its `continuous_t4` is an exponential event time on a discrete grid), `survival_ctmle`,
  `survival_dr_tmle`, `hazard_*`, `refuter_calibration_point|longitudinal|band`, the discrete LTMLE studies: discrete engines.
- No registered study calls `simulated_confounding` on a continuous-time fit, and none calls `censored_pit` /
  `pit_reading` except Part A (and `survival_calibration_continuous_switch.py`, `_wald_diagnosis.py`, which read
  curves directly). Item 4 of the plan therefore moves no registered study.
- Exploratory, not registered: `continuous_survival_bootstrap_screen|ties`, `*_underflow_replay|rerun`,
  `continuous_survival_jump_bound_replay`, `continuous_longitudinal_underflow_replay`.

### Not on main
- **X131 Part B `survival-calibration-local`**: not in the tree (no module, no `tests/canonical` directory; confirmed on
  `main`). Its declared run is on pin 4e179ed7 (cleverly-tmle `claude/x131b-declared`, two cloud runners, about 39
  CPU-h: 16,000 fits at 6 s, 9,500 oracle draws, 500 `L1` fits at n = 8,000, 1,000 primary). It reads Part A's laws and
  the PIT of the engine's out-of-fold curves at t80, so on its pin it is pre-fix and moves; I did not read its module.
  Plan accordingly: Part B registers on the fixed code or carries the "rerun pending" label like Part A.
- X131 Part C `longitudinal-calibration` (branch `claude/x131c`, drafted, continuous-longitudinal engine) is unregistered;
  it should be built on this branch.

## 2. Totals

Registered studies on main that move: about 1,580 CPU-h (continuous_survival 90, bootstrap 580, bootstrap_cross_fitted
480, causes 28, concrete 4, early_interval 110, functionals 34, variance 40, longitudinal 160, refuter 26, Part A 18,
families CS 14). Without the two bootstrap studies: about 520. Part B adds about 39.

## 3. Do the fast tests catch a stale artifact?

No. `testing-strategy.md:15-16`: the fast tier recomputes every published verdict from committed artifacts and does not
refit them. `manifest.json`'s `study_module_sha256` gates no hash (`method-benchmarking.md:634`), and no test compares the
manifest's `cleverly_commit` with the engine source. `test_*_design.py` read the committed pilot and switch artifacts and
recompute sizing from them (`test_continuous_survival*_design.py`, `test_continuous_longitudinal_design.py`,
`test_survival_calibration_continuous_design.py`, `test_learner_assessment_families_design.py`); the registry tests
(`test_refuter_calibration_continuous_survival_registry.py`, `test_survival_calibration_continuous_registry.py`,
`test_continuous_survival_concrete.py`) replay verdicts from the artifacts. A handful run one small engine fit
(early-interval design `:397`, functionals design `:105`, refuter design `:284` and registry `:243`, Part A registry
`:257`) but I found no pinned engine number in them; run them after the code change to confirm. Consequence: after the
code PR, everything stays green on pre-fix evidence, so plan 9.1's "rerun pending" labels are the only guard.

## 4. Table

| study | moves? | design artifacts to recompute | approx CPU-hours | regeneration command | notes |
| --- | --- | --- | --- | --- | --- |
| continuous_survival | moves (25% past tau 2.32, every draw) | none; pilot csv stale (not re-derived) | 65 (94 recorded laptop job-hours) | G, `continuous_survival` | unsharded, about 22 h on 4 cores, local likely; composite manifest; reported 4k cells included |
| continuous_survival_bootstrap | moves (same law, tau 2.32) | none; pilot stale | 580 | G, `continuous_survival_bootstrap` | local only, no shard flag; 501 fits per replicate; last run exit 1 |
| continuous_survival_bootstrap_cross_fitted | moves | none | 480 | G, `continuous_survival_bootstrap_cross_fitted` | local only; reporting policy |
| continuous_survival_causes | moves (tau 3.24 / 1.86) | none; pilot stale | 28 (42 with margin) | G, `continuous_survival_causes` | cloud, unsharded |
| continuous_survival_concrete | moves (cleverly rows); P1a gate unmoved, P3 gate and P1b move | none; study mirror reads all rows by design | 4 (R side 31, not rerun) | `python -m tests.canonical.continuous_survival_concrete.run_phase --output S --publish` | Docker, local; R rows must be carried or rerun |
| continuous_survival_early_interval | moves (tau 3.75/3.25/2.32/0.77) | ship-rule, share-floor, variant readings recomputed; pilot stale | 110 | `--shard i/4`, then `--merge D1..D4` | W2: 82% of administrative censoring now past tau |
| continuous_survival_functionals | moves (restricted horizon 2.32 = last target) | necessity reading moves; pilot stale | 34 (52 with margin) | G, `continuous_survival_functionals` | cloud, unsharded |
| continuous_survival_variance | moves | ship rule `switched` and floors recomputed; pilot stale | 40 (60 with margin) | G, `continuous_survival_variance` | cloud, one job per cell |
| continuous_time_longitudinal | moves (item 2: 39-42% of units censored at exactly 30) | pilot csv (400-1,200 draws/cell, plugin_limit fit n = 200,000) stale; exposed-row set may change | 160 | `--shard i/3`, then `--merge D1..D3` | X70 LTMLE pairing rides along unmoved; exposed bias rows most likely to change |
| refuter_calibration_continuous_survival | moves | pilot (200 trials) stale; power alternatives inside tau, exact-law sized | 26 | G, `refuter_calibration_continuous_survival` | cloud, unsharded; reporting policy |
| survival_calibration_continuous (Part A) | moves; needs a design change first | switch json (`switch.py:107-135`), P0 fit part; knots after the cut for NPHc, CWc, nearly for CW, partly NPH | 18 | `--shard i/2`, then `--merge` | D1/D3/D4/D6 lose power; oracle cells O1-O3 move via `pit_reading(last)`; drop the void-run reproduction check |
| learner_assessment_families | moves for law CS only (P-ok/gdrop/gSL-CS, oracle-CS) | screen/ and pilot/ CS parts stale | 14 measured (36 declared) | `regenerate --shard i/k`, then merge; no CS-only filter exists | laws S and L1 unmoved; keep the targeted-regeneration precedent |
| learner_assessment_longitudinal / point / dose / reassignment | unmoved: no continuous engine | none | 0 | none | grep: no `cleverly.survival` import |
| survival_calibration_local (Part B) | not on main; pin 4e179ed7 is pre-fix | its own P0 json | 39 | its brief, `--shard i/2` | rerun or label after Fix-21 |

Total: about 1,580 CPU-h on main (about 520 without the two bootstrap studies); about 1,620 with Part B.
