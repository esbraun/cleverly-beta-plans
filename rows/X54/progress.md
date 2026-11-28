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
