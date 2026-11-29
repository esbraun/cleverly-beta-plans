# X54 progress

One dated entry per step, newest last.

- 2026-11-28: row opened.
- 2026-11-28: stage A (shared study routing and package tests) on cleverly-tmle
  `claude/project-thread-9wjk78` (commit in the report). `tests/studies/few_cluster_floor.py`:
  `control_clauses` / `control_verdict` (per-law clause split, clause 2 and the two-shown-draws
  condition on every law; raises when a row's `passed` contradicts its clauses where clause 1
  gates, checked on both committed summaries), `declared_route(redeclaration=, clause_one_laws=)`,
  `arm_mean_floor` (3.2), `estimand_floor` reading `ARM_MEAN_INTERVAL_FLOORS`, `SUPERSEDED_REDS` /
  `SUPERSEDED_READING` / `STACKED_REDECLARATION` / `REDECLARED` replacing `REDECLARED_REDS` and the
  `X54-stacked-d5-redeclaration` owner. Package tests in `test_cluster_status.py`,
  `test_longitudinal_cluster_status.py`, `test_inference_status_registry.py`. Eight source
  mutations of `few_cluster_floor.py` (anchor cap, no unpowered branch, owners below anchor only,
  redeclaration always on, clause 2 or the shown-draws condition dropped off clause-one laws,
  clause 1 gated everywhere, `estimand_floor` ignoring the map) each failed its test; file
  restored, sha256 checked. Decisions:
  - Plan 4 "a policy-weighted fit keeps 20" cannot be built: a clustered
    `variance="policy_weighted"` fit is refused before any learner (`POLICY_VARIANCE_REFUSALS
    ["cluster"]`), so `_policy_estimates` never serves a clustered fit. The test pins that refusal
    instead.
  - The curve case uses a one-node survival outcome, so the panel is the measured design and
    only `reports_curve` keeps the means at 20 (the test asserts `measured_design` is true).
  - `UNPOWERED_READING` is not in S-a's `READINGS` (which the roadmap's `X54-cluster-floor` row
    must list): it belongs to `X54-estimand-floor`, whose roadmap row comes with S-k's
    declaration. `declared_route` with a non-default `clause_one_laws` would hold such a control
    under `RED_OWNER`; S-a and S-j never pass one.
  - Owner rewrite made now (review 1 m5: before S-j runs). The superseded cell moved to
    `X54-cluster-floor` in `red_cells.py`; the fast tier then needs the roadmap owner table and
    prose (row of `X54-stacked-d5-redeclaration` deleted, `superseded (study defect)` added,
    73 to 74 cells, part (j) row), the generated `red-cells.md`, and three stale mentions in
    `few-cluster-floor-tmle.md` (owner name, `REDECLARED_REDS`). Minimum edits only; prose check
    clean, ledger unchanged. Everything else in plan 7 stays for the docs stage.
  - S-a's post-run test: the stacked route reads `redeclared: few-cluster-floor-stacked` and the
    floor comparison skips a redeclared family (S-j's post-run test owns it); the stacked
    jackknife comparison is unchanged (waits on results).
  - `arm_mean_floor`: F = smallest ladder count at least `contrast_floor` and above the highest
    red count, else 40; raises on an incomplete grid (a missing cell must not read as a pass) or
    a contrast floor above the ladder. Route `lowered: F`, `kept`, `raised: F` against `anchor`.
  - `CLAUSE_TWO_CEILING = Margins().se_ratio_sanity[1]`, tested equal to both registered
    studies' margins.
  Open for the other agent: S-j's `STUDY.slug` must equal `floor.STACKED_REDECLARATION`
  (literal, since that module may not exist yet), and S-k's `RED_OWNER` needs its roadmap owner
  row before `owner_ids()` lists it.
- 2026-11-28: stage B (study modules S-j, S-k, S-k2 and their fast tests) on cleverly-tmle
  `claude/project-thread-9wjk78` (commit in the report). New: `few_cluster_floor_stacked.py`
  (+ `_properties.py`), `few_cluster_arm_means.py` (+ `_properties.py`),
  `few_cluster_arm_means_ltmle.py` (+ `_properties.py`), three design tests
  (`tests/unit/test_few_cluster_floor_stacked_design.py`, `..._arm_means_design.py`,
  `..._arm_means_ltmle_design.py`), registration in `SYNTHETIC_MODULES` / `UNCOMMITTED_MODULES`,
  14 clause-binding rows (every used clause bound). Result-neutral edits: S-a gains
  `point_result` / `checked_reference_df` and forwards overrides through `jackknife_estimate` /
  `candidate_c`; the pilot gains `stacked`, `arm_means`, `arm_means_ltmle` and module hooks
  (`pilot_sizing_table`, `family_of`, `timed_cell`), and its timing table accepts a study with
  no (C) rows. Smokes (not pilots): S-j 3 draws/cell 25 s wall on 3 jobs; S-k 2 draws/cell
  47 s wall (projection at R 4,000: 45 CPU-h, at 6,000: 68, declared 80); S-k2 3 draws/cell
  8 s wall (2.0 / 3.0 CPU-h, declared 10). No pilot and no registered study run. Decisions:
  - Fit names: S-j uses the plan's `stacked_*`; S-k keeps S-a's fit names and puts the
    estimand tag after a `-` in the fit token (`tmle_in_sample_known-ey1__law__jJ__arm`), so
    every shared parser still reads four `__` parts; S-k2 likewise (`ltmle_cross_fitted-always`).
  - S-j: the fixed-bounds arm gates its positive only (its control is reported); it does not
    enter `declared_route`. `fixed_bounds_reading` holds a red below F under `X54-cluster-floor`
    and leaves one at or above F unowned, which `outcome()` turns into plan 5.4 row 2.
  - S-j counterparts: only `stacked_known` maps onto the committed `tmle_crossfit` cells
    (10, 20, 30); every other red at or above 10 reads `support withdrawn`. (C) admissibility
    from max(F, 10) = 10.
  - Sizing: the M5 plug-in rule (4,000 in steps of 400 to 6,000, target 0.95) for all three,
    the rule the committed floor studies use, with the predictive figure reported; plan 5's
    "arm-pooled predictive rule" was not adopted because the floor families' design tests and
    pilot driver are built on M5 and the two agree in direction. For S-k/S-k2 the expected floor
    is not capped at the anchor (40 when no count qualifies); when it is 40 the top count's
    cells are still sized, since they decide 39 against 40. Clause 1 is neutralized (ratio 0,
    SD 0) for arm means on the ATE laws; a weak one there is a predicted `control unpowered by
    law` that moves no floor. Transfer-check contrasts are sized from the shipped contrast floor.
  - S-k gates: arm means on all four laws; the contrast only as the transfer check (estimated
    configurations at `"auto"` on the ATE laws), red below the shipped floor held by
    `X54-estimand-floor`, at or above it unowned (defect suspect). All other contrasts reported.
  - S-k in-sample LTMLE contrast floor: 6 when the hard cell (ey_regimen[never], J10,
    unequal_informative) passes and agrees with S-a's committed primary (914/1000) by
    `agrees_with_committed`; otherwise 15, as plan 5.5 says (15 is more than "not to or below
    10" needs; kept as declared). A summary without the cell reads 15.
  - S-k2 F1 probe (`diag/k2probe/`, 150 draws, J4 and J10): regimen-mean paired ratios 0.64 to
    0.81 (always 0.709 to 0.808, never 0.641 to 0.779, contrast 0.655 to 0.772). Above 0.70,
    so plan 5.3's variant rule triggers, but the longitudinal law has no single "latent
    coefficient on the untreated path" to raise (the latent enters the final outcome for both
    regimens; delta = 0.95 is near its cap), and both means read as much dependence as the
    contrast whose floor (4) S-b certified with the same control. Kept S-b's laws, clause 1
    gated on both. Flagged for review: the pilot reads clause 1's power per cell; if it is
    unpowered the floor rises with it, which is the conservative direction.
  - Bounds witness: S-a property stream, unequal_informative J10, replicate 4650, d5 estimated:
    SE/SD 438 at the exact bounds, 1.80 at `"auto"` (13.4 at (0.01, 0.99)); SD 0.191 read from
    S-a's committed `properties.csv`. Known guard: `"unit"` stream, equal10 J4 replicate 0, where
    `"auto"` is (0.214, 0.786) and the known propensities reach 0.18 / 0.82.
  - Law pin: tolerance-based instead of a hash (numpy distribution streams are not promised
    stable): ATE-law draws equal S-a's frame for frame, and S-a's committed primary replicate 0
    refits to its committed estimates (rel 1e-6) and truths. Arm-mean truths vs a 10^6-row MC of
    the outcome mean: |z| <= 1.7. Per-arm outcome-scale ICC floor 0.30: arm-mean laws 0.54 to
    0.62; ATE-law untreated arms 0.07 and 0.18; the mutation dropping the untreated latent reads
    0.007 and 0.14.
  - No `tests/docs_map.py` edit: study code and `tests/unit` design tests are outside
    `IN_SCOPE`. mypy does not cover `tests/` (`files = ["src/cleverly", "scripts"]`).
  - Not in `registry.py` until the runs: a registered study needs a manifest.
  Open: `X54-estimand-floor` is not yet in `red_cells.owner_ids()` (roadmap row is the other
  agent's); no test asserts it yet. `reds.csv` `diagnosis` column read at registration
  (plan 3.2) is registration-time code, not written. Pilot commands in the report.
- 2026-11-28: implementation review (`impl-review.md`): merge after fixes, 0 blockers, 0 majors.
  Fixes in cleverly-tmle 38db3cf27: m1 stale owner text (`_support_rows.py`, S-a README); m2
  `few_cluster_estimand_plugin` texts name the estimate's own floor; m3 the three new properties
  modules raise `KeyError` on a declared cell missing from the summary, so `arm_mean_floor`
  never sees a silently dropped arm; m4 recorded as plan rev 2.5; n1 S-k2 docstring names the
  0.808 probe cell. Pilots restarted 15:17Z after a container restart lost the first run.
- 2026-11-28: stage B pilot declaration, commit 43bd0051f. The three pilot readings went into
  the declarations, and the pilot tables were committed as in the `few_cluster_floor_tmle/`
  precedent, raw rows and log included. S-k's `pilot-raw-rows.csv.gz` is 80 MB, over GitHub's
  50 MB recommendation (warning only). Design tests now read the committed tables, with no
  pre-pilot branch. Each predicted red is checked against the reading its position gives. The
  sizing code recomputes every committed `pilot-sizing.csv` exactly, after 38db3cf27 too.
  - S-j: R 4,000 (plug-in 0.965, predictive 0.265, expected floor 10).
    - 16 predicted reds, all below 10: 14 finite-sample, 1 availability, 1 control power.
    - No (C) shortfall (discordance 0.7% over 30 cells).
    - 11.0 CPU-h projected, against 25 declared.
  - S-k: R = in-sample 6,000, stacked 5,600, fold-evaluated 6,000, DR-TMLE 4,800,
    in-sample LTMLE 4,400.
    - Expected and predicted floors are 30 in every family.
    - Shortfalls: in-sample (plug-in 0.004) and fold-evaluated (0.857).
    - Primary: ey1 at J39 (pilot coverage 0.915 at J10, 0.925 at J20, 0.9375 at J39), so
      SCENARIO is `arm_means_equal10_arms_j39`.
    - Hard cell: G1 0.80 and G2 1.0 at R 4,400. The pilot cell (0.915 over 400 draws) cannot
      pass G1, so the implied in-sample LTMLE contrast floor is 15. This is moot while
      F_m = 30.
    - 36.8 CPU-h projected, against 80 declared.
  - Why 30 in S-k: every family has arm-mean positives under 0.925 at J20, and every count from
    J30 qualifies.
    - The J20 lows: in-sample known ey1 equal10 0.905; stacked known ey1 equal10 0.9075;
      fold-evaluated known ey0 equal10_arms 0.91; DR-TMLE ey1 equal10 0.9125; LTMLE always
      equal10 0.91.
    - They sit on the same pilot draws, since every fit reads one draw per (law, J, rep). The
      J20 dip is partly one shared sampling event, so the families are not independent there.
    - Below 20, many cells sit at 0.88 to 0.91 (J7 unequal_arms 0.875 to 0.885; stacked J4 d5
      0.82).
  - Why S-k in-sample plug-in is 0.004: transfer-check positives, not arm means. All three
    are G1/G2 on the estimated ATE at `"auto"`, at or above the shipped contrast floor 6:
    - equal10 J7, coverage 0.9025, G1 pass 0.025;
    - unequal_informative J7, standardized bias 0.20, G2 pass 0.34;
    - unequal_informative J8, coverage 0.91, G1 0.51.
    These are the predicted `defect suspect` reds.
  - Why fold-evaluated is 0.857: its transfer-check control at equal10 J9 fails clause 1 (paired
    ratio 0.788, upper end 0.82 against the 0.80 ceiling).
    - If these reds hold in the run, plan 5.4's transfer row returns those `CLUSTER_INTERVAL_FLOORS`
      entries to 10 unless a defect is found.
    - S-a measured these contrasts at the exact bounds, so `"auto"` is the change under test.
    - No gate changed.
  - S-k2: no count qualifies for the expected floor because the top count fails it
    (ey_regimen[never] on unequal40 at J30 reads 0.915), so the expected floor is 40.
    - The top count is sized: R 6,000, plug-in 0.920, short of the target.
    - The predicted floor is 14 from pass probabilities: the reds up to J13 are 9 finite-sample
      positives and 1 control power (clause 1 at unequal40 J4/J5).
    - Primary G1 pass 0.952.
    - 2.8 CPU-h projected, against 10 declared.
  - Validation: ruff clean over the tree.
    - 3 design tests + test_few_cluster_floor_design: 122 passed.
    - Line-endings, runner-parity, harness-failures, provenance and the method-evidence
      differential/declared-rule classes: 2225 passed.

- 2026-11-28, stage B phase 3 (S-k design-review fixes), commit 09abd59f6, pushed.
  | finding | fix |
  | --- | --- |
  | B1 | `transfer_reading`/`transfer_owners` in `few_cluster_arm_means_properties.py`: a transfer red at or above the shipped floor that agrees with its committed cell (`floor.agrees_with_committed`, two-sample 99% interval of the difference holds 0) reads `floor.CHANCE_READING` under X54-estimand-floor; only a disagreeing red is a defect suspect (plan 5.4 return to 10). The 4 pilot defect suspects (in-sample ATE equal10 J7, unequal_informative J7/J8, fold control equal10 J9) all agree with S-a and are relabelled chance. `test_the_transfer_check_owners` covers below/agrees/differs/control/reported/no counterpart, and a mutation forcing disagreement reads every red as a defect suspect. |
  | S1 | `family_sizing` sizes from `min(start, ANCHORS[family])`; all five families at R 6,000, 44.6 CPU-h projected (pilot-sizing.csv, pilot-timing.csv regenerated). Source mutation `sized = start` fails `test_every_family_is_sized_from_the_default_floor`; restored, sha256 checked. |
  | S2 | `PRIMARY_REPLICATES = 3_000`; the declared rule now picks ey1 J20 (arm_means_equal10_arms_j20, N 200; G1 0.987 against 0.568 at J10). |
  | S3 | `REGISTERS_AFTER = "few-cluster-floor-stacked"`; stacked-family counterparts are S-j's cells (`STACKED_COUNTERPARTS`), read at call time; `transfer_counterparts` raises until S-j's properties.csv exists. Test pins the mapping and the error. |
  | N3 | noted in the `PILOT_SHORTFALLS` comment (shared draws across fits). N1, N2 left. |
  - Hard cell now G1 0.920 at R 6,000. All five families stay short of the 0.95 target at the cap (in-sample 0.00014, stacked 0.0083, fold 0.43, DR-TMLE 0.74, LTMLE 0.25); no gate, margin, law or ladder changed.
  - Validation: ruff check/format clean; 3 design tests + test_few_cluster_floor_design + test_study_provenance: 308 passed.

- 2026-11-28, S-k design review 2 fixes, commit fbe60eab3 (pushed). Launchers for S-j, S-k, S-k2 committed earlier as a0e5c0479.
  | finding | fix |
  | --- | --- |
  | B2 | `transfer_reading` holds a red as chance only when it agrees with its committed cell on every condition it fails (`failing_conditions`, `condition_agrees`): coverage for G1 (`agrees_with_committed`), standardized bias for G2 (two-sample 99%, SE sqrt(1/R + 1/R_c)), paired ratio for clause 1, the positive's shown-only SE ratio for clause 2 (SEs off each 99% interval), never for fewer than two shown draws. `Committed` carries the committed bias and SE ratio; `few_cluster_floor.py` untouched. The pilot forecast compares every condition of the role; the four chance reds agree on all (J7 G2 red: bias 0.20 vs committed, inside the half-width), so `PILOT_PREDICTED_REDS` and pilot-sizing.csv are unchanged. `test_each_failing_condition_is_compared` covers G2, G1+G2, clause 2, clause 1, shown, a red with no failing condition, and a mutation comparing coverage/ratio only that holds the G2 and clause-2 reds. |
  | S5 | `primary_owners(performance, arm_floor=F_m)`: a primary red below its estimand's floor (F_m for an arm mean, the shipped contrast floor for the ATE) is held by `X54-estimand-floor` as `below floor (finite-sample)`; at or above it, unowned. `PILOT_PRIMARY_PREDICTIVE` = 0.765 recorded beside the pick; the module docstring declares the reading. `test_a_primary_red_below_the_arm_mean_floor_is_held`, with the contrast-floor mutation. |
  | S4 | left to the coordinator (plan rev 2.6). |
  | N8 | launchers committed (a0e5c0479); S-k and S-k2 README/regenerate now name `X54-estimand-floor`, which is not yet in docs/roadmap.md (the text says registration adds it). |
  | N5, N6, N7 | left: N5 needs S-j's route at read time, N6/N7 are plan or evidence-page text. |
  - Validation: ruff clean over the tree; S-k design test, test_few_cluster_floor_design, test_study_provenance: 28 + 263 passed after one counterpart-attribute fix in the test.

- 2026-11-29, registration of S-j, S-k and S-k2 (thread "Deliver X54 few-cluster parts").
  - Reads: S-j floor 6 (lowered; fixed-bounds arm passes from 6; jackknife admissible from 10;
    12 reds at J4/J5). S-k: 4,836 cells, 191 red, all owned, no defect suspect; arm-mean floors
    in-sample 10 and stacked 10 (kept, no entry), fold-evaluated 8, DR-TMLE 15 (raised by the
    `ey1` equal10_arms J10 control, positive SE-ratio upper end 1.816), in-sample LTMLE 12; six
    transfer reds, all stacked J4/J5 below 6. S-k2 floor 9, 7 reds on unequal40 below 9.
  - Shipped on cleverly-tmle `claude/project-thread-9wjk78`: `CLUSTER_INTERVAL_FLOORS
    ["tmle_stacked"] = 6` with the bound class (`measured_truncation`, `STACKED_MEASURED_G_BOUNDS`,
    soft qualifier `unmeasured_truncation`); `ARM_MEAN_INTERVAL_FLOORS` 8/15/12/9; stacked
    jackknife an option from `STACKED_JACKKNIFE_CLUSTERS = 10`, refused below (`inference_gap`,
    F28) after the fold refusal; the three studies registered, `X54-estimand-floor` owner,
    evidence pages, grid rows, provenance rows, clause bindings on the committed subsets,
    `tmle_stacked_jackknife` sweep kind; roadmap (j)/(k) delivered, remainder of (k) kept as (l).
  - Departures from plan rev 2.6: the plan said the stacked jackknife would "mirror LTMLE"; it
    ships as a count refusal below 10 instead, since no S-j cell measured it below 10. The S-k
    pilot read the stacked contrast floor of 10, so `PILOT_STACKED_FLOOR = 10` pins the pilot
    tests to the floor they ran under. The S-k and S-k2 routes take each cell's failure
    accounting (`lost`); without it the stacked control's clauses and row disagreed.
  - Main merged into the branch (320 commits). One cleverly-tmle PR next, admin merge on green.
