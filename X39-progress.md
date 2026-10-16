# X39 progress (implementation, plan rev 4.1)

Branch `claude/project-thread-qy2g99` of cleverly-tmle. Scratch: `_x39/impl/`.

## Done

| step | commit | what |
| --- | --- | --- |
| 1 | `e5074978` | `tests/discrete_law_longitudinal_horizon.py` (oracle, gamma_C, null-outcome law), `tests/longitudinal_horizon_plans.py`, `tests/studies/long_horizon_common.py` (learners, mechanisms, fit helpers, plug-in), `tests/unit/test_long_horizon_exact.py` (support sizes, truths law-free, complex-step EIF at K=3 m=3, plan tables agree, sampler vs masses, bridge witness, saturated LTMLE/SDR = g-formula and EIF at K=3,4,5 x m=2,3) |
| 4a0 | `37803822` | `StudyRecord.scenario_n`, `n_of`, `sizes`; schema row check, manifest, run key, declaration hash (empty map keeps old hash), claims bound, `--reuse-subject`/`--skip-reference`; `tests/unit/test_scenario_sizes.py` |

## Deviations from the plan

- 4a0: `--n` other than the declared n runs every scenario at the override (smoke runs); the
  declaration hash drops an empty `scenario_n`, so every existing resume key is unchanged.

## Open items

(see below, updated as steps land)

## Step 2 and 4a (session 2)

| step | commit | what |
| --- | --- | --- |
| 2 | `841e78d6` | `tests/studies/long_horizon_mutations.py` (patch context managers + readings), `tests/unit/test_long_horizon_mutations.py` (a-n), `test_long_horizon_refusals.py`, `test_long_horizon_learners.py` |
| 4a | `2e96af61` | `tests/studies/long_horizon_primary.py`, `canonical_long_horizon_{ltmle,categorical_ltmle,sdr}.py`, `tests/canonical/long_horizon_*/{regenerate.py,run_study.R}`, `tests/unit/test_long_horizon_studies.py` |

Step-2 deviations:
- (a) fast tier on L_R only, all six (K, m); every (plan, node) meets 5x all three floors with a rung
  (D1 default; D2/D3 picks in `RUNGS`). D3 at node 1 (low/never) reads |eps_1| 1.0e-2 to 1.25e-2,
  move 2.4e-3 to 3.0e-3, so no pair falls back to 1/10 on L_R. Fallback laws: design driver, not unit test.
- (h) M7 row mutations are invisible under the known mechanism (DR: estimate exact whatever the
  regression); asserted under the constant mechanism (K5 m3): at-risk rows on `respond`, no rule
  check on `low` (all nodes >= 1.4e-2) and `respond` (records -9.2e-3, 2.0e-3, -8.9e-4, 2.7e-3, 1.2e-2; 1/10 where < 5e-3).
- (i) per-node pseudo-outcome readings (new; plan "not yet computed"): smallest |shift| 6.66e-5
  (K4 m3 mix t3), 1.54e-4 (K5 m3 mix t4), 2.35e-4 (K3 m3 respond t1); asserted at 1/10 there.
- (k) pooled mutations at K5 m3 on a 1,500-row draw: M1, M1b (loss), M1b (obs weights), M2 (in-sample
  mechanism in place of out-of-fold). M3 (fold-targeted carry) NOT ported (needs a K-node longhand
  stitched recursion) -> open item.
- (l) leakage at K = 5 NOT ported -> open item.
- (m) SDR partial weights: K-node longhand on the exact frame in pattern P_odd (known-mech weights
  are DR-invisible); engine = longhand to 1e-10, node-1 weights move > 1e-4. M7a/M7b at K = 5 NOT
  ported (two-node tests stay) -> open item.
- (n) P_odd/P_even exact <= 2.2e-16; node3 +0.0339, odd nodes +0.2203, LTMLE P_odd +0.0616 (= plan).
- censoring (c), lagged (e), policy input (g), third arm (f), pseudo every-node (i), paired (j)
  reproduce the plan's numbers to the printed digits.

Step-4a deviations:
- stub `run_study.R` holds a `published_row()` with the 14 REPLICATE_COLUMNS before its `stop()`, so
  `TestTheSharedPublishedContract` (glob `*/run_*.R`) passes.
- `regenerate.py` imports `long_horizon_*_properties`, which step 4b writes; not runnable before 4b.
- studies not added to `registered()` (artefacts and pages do not exist yet).
- `PRIMARY_N = record.n = min(scenario n)`; `scenario_n` names every scenario. Seeds 20263901/11/21.
- paired contrasts (`mix vs mixlast`, `coin vs coinlast`, `taper vs mix`) via `result.contrast`.
- `C.fit` omits `reference=` when `msm=` is passed (LTMLE refuses both).

## Step 3, code (session 3)

| step | commit | what |
| --- | --- | --- |
| 3 | `42e01f1e` | `tests/long_horizon_sampling_sd.py` (stacked-equation IF; LTMLE/plugin/SDR; learners glm, wblind, lblind, int, offset; per-node mechanism), `tests/long_horizon_design.py` (declarations + rules + sizing + cost model + streams), `tests/long_horizon_pilots.py` (part-indexed driver), unit tests `test_long_horizon_{sampling_sd,design,pilots}.py`; `sdr_policy_k5` n 48,000 -> 44,000 |

Design numbers that differ from the plan:
- `sdr_policy_k5`: gating row `taper_vs_low` n_kappa 42,420 -> 44,000 by the 5.4 rule (plan table says 48,000).
- power/type-I cell (S1 `coin_vs_coinlast` K5): D* gives 48,000 (power 0.904) but D_inf (sigma 1.191) gives power
  0.899 at 48,000 -> the 5.3 rule raises to 52,000 (`D.POWER_N`).
- S2 C5 both-wrong sigma_c per unit 6.599 (plan gives only d 3.09; consistent).
- S3 pattern positives' n 56,000 comes from kappa of the *sampling IF* (P_even 53,762), not the reported curve
  (curve kappa gives 6,072/10,075); every other positive n' = max(kappa_D*, kappa_curve) reproduces the plan.
- bias ladder: pass prob at 0.15 SD and R = 2,000 reads 0.971 (plan 0.96); largest-bias column reproduces.
- every control b_c, sigma_c, d, every n_kappa of the 5.1 tables, every calibration cell n and every other scenario n
  reproduce the plan; MC-table readings (C1, untargeted coin, W-blind respond) reproduce.
- estimated pilot budget by the 5.6 cost formula: 170.5 CPU-h (f2 107.7, truth 20.8, bias 19.2, scans 13.1, mc 5.2,
  overfit 4.4).

Pilot driver: `PYTHONPATH=. python -m tests.long_horizon_pilots {list,split,run,check,merge,scans,key}`; root
`~/.cache/cleverly/x39-pilots/<key>` (env `X39_PILOT_SCRATCH` overrides the scratch); key at 42e01f1e:
`c66e0eb60813e687347c`. 3,288 parts; split at 0.2 share = index 1589.

Open items (step 3): root-n control-rung pass probability from the oracle-curve simulation not ported;
support-loss reporting predictions (oracle-curve SE ratio/coverage) not ported; noise-control sigma ratio check
not ported; M3 / leakage / M7a-b at K = 5 still open from step 2.

Exact parts run at key c66e0eb60813e687347c (indices 0-22, 527-530, 675; log `_x39/impl/exact_parts.log`):
all 9 fallback-law scans, 12 targeting, 2 both-wrong, 4 policy scans and the S3 pattern scan (stage D,
(O3, M1), 56,000 / 72,000) pick exactly the declared controls and laws. Not run: censoring, third-arm (incl.
Q14 full scan), rule law scans (~13 CPU-h) and every sample pilot.
Fast suite: PID 5788, log `_x39/impl/fast.log` (started after commit 42e01f1e).

## Open items closed (session 4)

Commits on `claude/project-thread-qy2g99`: merge of origin/main `4fda6cab` (310 X39 unit tests pass); items (a)-(d) in one
commit (test_long_horizon_mutations.py, test_long_horizon_design.py, long_horizon_design.py); second merge of origin/main
(RM42a) with the study `comparison` declarations and refusal-message assertions.

- (a) M3 at K=5, m=3 on the 1,500-row draw (linear learners, 3 folds, `low` and `respond`): the K-node longhand
  stitch equals the engine to 1e-12 at every node (reuses the two-node module's longhand, which is K-general);
  M3 moves node-1 initial by 8.4e-2 (low) and 1.4e-1 (respond). `high` is not used: 29 followers at node 5 make
  lstsq and sklearn disagree on the rank-deficient fit (not an engine fault).
- (b) Leakage at K=5: 1-NN learners; engine initial equals the longhand under one assignment for all nodes with exact
  array equality (0.0) at all five nodes; per-node folds (assignment shifted by node) differ at nodes 1-4 (max 1.0),
  not at node 5. Needs the full 1,500-row draw (600 rows leaves `respond` node 1 unchanged).
- (c) SDR at K=5, m=3, censoring (`low`, `respond`): K-node longhand equals the engine (estimate, curve) to 1e-12.
  M7a stitched: -3.4e-2 / -4.3e-2; M7b out-of-fold mechanism at training rows: -5.6e-4 / +2.5e-3; both above 1e-4.
- (d) Oracle curve (new `oracle_reading`, `control_rung_pass`, `noise_control_ratio`, `calibration_sigmas`):
  support loss `high` K5 L_R, 2,000 draws: SE ratio 0.434/0.569/0.792 (plan 0.428/0.585/0.764), coverage
  0.946/0.943/0.932 (plan 0.947/0.937/0.930): within 3 MC SD. Root-n rule quoted from `property_verdicts.py` small branch;
  n_kappa 5,320 and 5,183 reproduce; rung at 4,000 oracle coverage 0.952 and 0.947, pass probability 1.0;
  READING: at R=1,000 the 99% Clopper-Pearson interval (width <= 0.042) is narrower than the 0.90-0.95 gap, so the
  control rung cannot fail at any true coverage 0.85-0.99 (pass > 0.999); the plan's pass-probability requirement is met
  trivially. It can fail at R=100 (asserted). Positive rung 12,000: SE ratio 0.98/1.00, coverage above 0.9394.
  Noise control over all 65 gated cells: ratio 0.709-0.719, sigma_inf/sigma_eff 1.005-1.033 (limit 2.15).
  Not run: the 1,000-replicate sample pilot of the rung (analytic binomial used instead).
- Deviation: items a-c committed together with d (one commit), not per item.
- RM42a: S1 and S3 `comparison="matching implementation"`; S2 same with override `categorical_k5_crossfit:*` =
  "different estimator" (plan X59: no pooled update in lmtp). `test_scenario_sizes.py` SINGLE sets comparison None;
  two refusal tests compare `.message()`.
- Checks: ruff format and check clean; mypy shows no new errors in the touched lines (129 existing errors in other
  files); 414 X39/sizes/provenance tests pass; test_refusal_codes passes.

## Step 4b: property modules (session 5)

Commits on `claude/project-thread-qy2g99` (pushed): merge of origin/main (RM39b2) `759af52e`; `52e4292d` (test_scenario_sizes
SINGLE keeps its own failure bound); `908112e7` shared `tests/studies/long_horizon_properties.py` + part driver
`tests/long_horizon_property_parts.py` + `common.fit(simultaneous=)`; `df519ef5` S1, `944ec010` S2, `89e6bc6e` S3 property
modules with records (failure_bound {impl, ref: 0.01}, provenance modules); `ef4d7a52` differential registration + 72
clause-bindings rows + 3 `fixed at size` reasons (root-n coverage resolves, R=1,000).

- Fit sets / parts (BLOCK=100) / est. CPU-h: S1 47 / 1,550 / 27.8; S2 51 / 1,670 / 150.8; S3 60 / 2,450 / 145.5.
- Provisional R (named constants): calibration 6,000; bias 2,000; root-n 1,000; testing 2,000 (S1); band 2,000 (S1, S2);
  overfit 2,000 (S2, S3); reporting 2,000.
- Split / resume: `PYTHONPATH=. python -m tests.long_horizon_property_parts split --study S2 --share 0.2` prints I;
  4-core: `run --study S2 --to I --jobs 4`; 16-core: `run --study S2 --from I --jobs 16`; `status` counts finished parts;
  then `merge --study S2 --source <other scratch>` (refused unless `_key.json` is identical: same head, declaration,
  package versions) and the regenerate run, which reads the checkpoints. A killed run resumes per replicate.
- Smoke (1 replicate, first fit set of each family, n=2,000): S1, S2, S3 exit 0.
- Checks: 320 X39 unit tests; 522 drivers/provenance/harness-failures/refusal-codes/scenario-sizes; 4,440
  test_method_evidence; 270 property-differential cases (`-k long_horizon`); ruff format/check clean; mypy clean
  (configured files) and no errors in the new modules.
- Deviations from the plan: necessity families use a row-grouped bias rule (`bias_rule`), not the shared displacement
  rule (positive and control are separate streams at different n; no displacement threshold declared); the band covers all
  reported estimands (means + contrasts); support-loss arms use the KnownHorizonMechanism learner route (default bounds on
  probability columns are refused); per-node binding share not in the property rows; S3 "untargeted beside transform"
  reporting pair not implemented (not concrete in the plan); type I/power at POWER_N 52,000; noise controls read the
  SE-ratio-below-band rule (efficiency_bounds None); the driver cannot run properties alone, so parts prefill checkpoints.

## Review remediation (session 6, plan rev 4.2)

Review: `X39-impl-review.md` (0 blocker, 3 major, 6 minor, 3 nit) at cleverly-tmle `ef4d7a52`. Merge of
`origin/main` `1dd77126` (X41: `SequentialGComputation`, `SequentialIPW`, roadmap F35 and X71) first: no
conflicts, 338 X39 unit tests pass. Three commits on `claude/project-thread-qy2g99`:

- `eaff6f49` red-cell table in the six study docstrings, SDR cross-fit label, root-n reason text
- `f6d1e27e` gated rows and cells, post-run gate, F2 coverage, band rule, binding share, shared declarations
- `1aa9c4a5` equivalence check, multi-root merge, the rev 4.2 pilot parts, truth reading on gated rows

| finding | commit | test (all in `tests/unit/`) |
| --- | --- | --- |
| **M1** (a) `check --rtol`, equivalence record | `1aa9c4a5` | `test_long_horizon_pilots.py`: `test_check_rtol_passes_ulp_noise_and_fails_a_change_of_1e_6`, `test_check_rtol_reads_integers_text_and_zero_exactly`, `test_check_rtol_compares_a_json_part_value_by_value`, `test_check_writes_an_equivalence_record` |
| **M1** (b) one part per configuration kind | `1aa9c4a5` | `test_every_kind_has_a_part_and_the_picker_takes_the_cheapest`, `test_the_kinds_command_prints_the_indices` |
| **M1** (c) `merge --accept-key`, second root | `1aa9c4a5` | `test_merge_refuses_a_foreign_root_without_an_accepted_key_or_records`, `test_merge_accepts_a_foreign_root_whose_records_cover_every_kind`, `test_merge_reads_a_part_from_the_current_key_target_before_a_source`, `test_merge_refuses_a_record_for_a_part_that_changed_since`, `test_merge_reports_a_stopped_reading` |
| **M2** (a) `GATED_ROWS`, `GATED_CELLS` | `f6d1e27e` | `test_long_horizon_design.py`: `test_the_gated_rows_are_the_rows_in_their_gating_scenario_only`, `test_the_gated_cells_are_every_positive_and_control_with_a_verdict` (cross-checks the property fit sets) |
| **M2** (b) `read_truth` on gated rows | `1aa9c4a5` | `test_long_horizon_pilots.py`: `test_the_truth_reading_uses_only_the_gated_rows` |
| **M2** (c) post-run test | `f6d1e27e` | `test_long_horizon_design.py`: `test_no_gated_truth_row_or_property_cell_is_red_on_the_committed_summaries` (per study; skips with the missing file names until the summaries are committed), `test_red_gated_names_a_red_truth_row_a_red_cell_and_an_absent_one` |
| **M2** (d) red-cell table | `eaff6f49` | the table is in the six module docstrings; no test reads prose |
| **M3** band pilot, two-sided rule, stop | `f6d1e27e`, `1aa9c4a5` | `test_long_horizon_pilots.py`: `test_the_band_pilot_is_the_property_phases_fit`, `test_the_band_reading_sizes_r_under_the_two_sided_rule_and_stops_without_a_rung`, `test_the_band_pass_probability_is_the_two_sided_rule` |
| minor 1 root-n reason and rung pilots | `eaff6f49`, `1aa9c4a5` | `test_the_rung_reading_names_the_control_rung_and_the_slope_rows`, `test_the_slope_pass_probability_fails_a_flat_ladder`; the reason is checked by the differential (270 cases pass) |
| minor 2 F2 measured coverage | `f6d1e27e`, `1aa9c4a5` | `test_long_horizon_design.py`: `test_f2_uses_each_arms_measured_coverage`; `test_long_horizon_pilots.py`: `test_the_f2_reading_prints_each_arms_coverage_and_its_error` |
| minor 4 SDR cross-fit label | `eaff6f49` | `test_long_horizon_studies.py`: `test_the_cross_fitted_scenario_compares_a_different_estimator` |
| minor 5 binding share | `f6d1e27e` | `test_long_horizon_properties.py`: `test_the_support_loss_and_learned_rows_record_the_binding_share_per_node`, `test_a_gated_row_records_no_binding_share`, `test_the_summary_publishes_the_mean_share_of_each_cell` |
| minor 6 per-node witness on the fallback laws | `1aa9c4a5` | `test_a_per_node_witness_part_reports_the_floors_and_the_fallback`, `test_the_witness_part_of_a_fallback_law_is_valid_at_every_node` |
| part list stability | `1aa9c4a5` | `test_the_rev_41_parts_keep_their_idents_order_and_seeds` (sha256 of the first 3,288 idents and file names, and of the seeds of the first and last replicate of each sample part), `test_the_new_families_are_the_declared_pilots` |
| plan nits 1, 2; band and rung wording | plans repo | this commit |

Decisions made in implementation (all within the brief):
- Kinds: `ltmle`, `sdr`, `ltmle_fivefold`, `sdr_fivefold`, `trees`, `msm`, `plugin`, `complement`, `exact_scan`
  (scan, patterns, witness), `law_scan`, and `band` (an eleventh kind, so a band part is not credited to an LTMLE record).
- `check` compares integer and boolean columns exactly (a seed one off is 2e-10 of a 32-bit seed and must not pass as
  noise); `atol=0`, so a stored zero admits no noise. A record is void if the stored part's sha256 changed.
- Rung pilots cover all three rungs (4,000, 12,000, 48,000), because the slope rows fit all three. 9 streams of 1,000.
- Band ladder (declared here): 2,000, 3,000, 4,000, 6,000, 8,000, 12,000, 16,000, target pass probability 0.99.
- `merge` exits with status 1 after printing when any reading prints `-> stop`.
- Slope rows' pass probability: 200 resampled ladders, each through the shipped `rate` with 2,000 bootstrap draws.

Checks at `1aa9c4a5`: ruff format and check on the tree clean; `mypy` (configured) clean; 448 passed and 3 skipped in
`tests/unit/test_long_horizon_*.py`, `test_scenario_sizes.py`, `test_study_provenance.py` (the 3 skips are the post-run
gate, per study, until the summaries are committed); property differential `-k long_horizon` 270 passed;
`test_method_evidence.py -k "long_horizon or binding or reason or differential"` 5 passed. The full fast suite was not run.

Pilot list at `1aa9c4a5`: 3,449 parts, 185.6 CPU-h (rev 4.1: 3,288, 170.5). New: band 64 parts 13.7 CPU-h, rung 90 parts
1.3, witness 7 parts 0.05 (measured 31 to 38 s each at K = 5, 5 s at K = 4). Key at that head: `5e36a688467681c81277`.
Exact witness parts run in a scratch directory: all 7 laws valid at every node; 3 laws (0.25, 0, 3.5), (0.5, 0.05, 3.5),
(0.5, 0.1, 3.5) have one node at one tenth of the record.

Commands for the local share and the cloud root (plain `PYTHONPATH=. OMP_NUM_THREADS=1 .venv/bin/python`):
- New families, any machine: `-m tests.long_horizon_pilots run --from 3288 --to 3449 --jobs 4` (band first: `--family band`;
  parts 3288 to 3351 band, 3352 to 3441 rung, 3442 to 3448 witness).
- Equivalence of the cloud root (stamped `c66e0eb60813e687347c`) at this head: `-m tests.long_horizon_pilots kinds --from 0
  --to 1589 --root <cloud root>` prints one index per kind; then `-m tests.long_horizon_pilots check <those indices> --root
  <cloud root> --jobs 2`. Each check recomputes the part and writes `<cloud root>/equivalence/`. Do the same for the local
  share's root with its own stamped key.
- Merge: `-m tests.long_horizon_pilots merge --root <new root at this head> --source <cloud root> --source <share root>
  --accept-key c66e0eb60813e687347c --accept-key <share key>`.

## Rev 4.3: S7 study modules and S8 pilot streams (2026-10-16)

Branch `claude/project-thread-qy2g99` of cleverly-tmle, merged with `origin/main` `63bfc40b` (X45,
version 0.1.4); the one conflict, `src/cleverly/longitudinal/estimator.py`, kept both sides (the
sparse-influence warning block and main's `_finish`).

- Study code: `long_horizon_primary.py` fits single-fold scenarios at B = 399 and writes `__bca`
  rows; `long_horizon_design.py` gates 176 rows (Wald 72, BCa 104), moves 43 calibration cells to
  `round_n(2 n_kappa)`, adds the factor-2 fallback scan and the resample cost model;
  `long_horizon_properties.py` gates the sup-t band and reports `k5__ic_band`.
- Pilots: 1,536 parts appended (4,985 in all), 665.4 CPU-h cloud: `truth_boot` 170.6, `band_boot`
  361.2, `f2_c1` 133.6. The first 3,449 idents and seeds are pinned (digests in the unit test).
- Support rows: 17 prepared in `tests/studies/long_horizon_support.py` (not registered).
- Plan rev 4.3 in `X39-plan.md`; rev 4.2 kept at `_x39/X39-plan-rev4.2.md`.
- Open: MSM rows ungated (n = 48,000); `__bca` suffix and `sparse_warning` outside the shared
  schema; resample rates from one draw per scenario.

## Rev 4.4: bootstrap scope, B = 199, S1 band and MSM n (2026-10-16)

Branch `claude/project-thread-qy2g99` of cleverly-tmle, commits `1d73e5c6`, `e8583b92`, `a83b143a`.
Owner decisions: "validate the bootstrap where the wald fails and use b=199." (04:28Z) and
"ship it as experimental and then wait for the study for a transition." (04:31Z).

- B_GATE = 199 in truth rows, primary phase, pilots, cost model, docstrings and claims.
- `interval_of`: a row gates Wald where n >= 2 n_kappa, otherwise BCa (single fold only). Gated rows
  114 (Wald 74 with the 2 MSM coefficients, BCa 40), against 176. All 23 bootstrapped scenarios keep
  at least one BCa-gated row (test `test_bca_gates_exactly_where_the_wald_row_does_not`).
- Band: S1 gates the Rademacher band (`Arm.read == "band"`, no bootstrap, no `ic_band` cell). S2 gates
  the sup-t band at B = 199 (`read == "boot_band"`) and reports `k5__ic_band`. `BOOT_BAND_STUDIES =
  ("S2",)`; `band_boot` has 32 parts.
- MSM: `binary_k5_msm` n = 96,000. Seeds are independent of n, so no primary seed moves. The pinned
  `truth` stream keeps 48,000 (`LEGACY_TRUTH_N`); the appended `truth_msm` family reads 96,000. `read_truth`
  skips streams not at the scenario's declared n.
- Schema: not allowed. `validate_replicates` requires the exact `REPLICATE_COLUMNS` tuple, so
  `sparse_warning` and `n_failed` stay in the pilot rows and in-memory rows. Reported, not changed.
- Support: the 17 prepared rows stay in `tests/studies/long_horizon_support.py`; none enters
  `_support_rows.py` (ship experimental, follow-up PR after the studies). S1 K = 5 licenses `band`, S2
  K = 5 licenses `bootstrap_band`; the post-run gates skip while the studies are unregistered.
- Pilot list: 4,957 parts, 550.7 CPU-h (rev 4.3: 4,985, 851.0). New families: truth_boot 92 parts 92.3,
  band_boot 32 parts 138.7, f2_c1 1,376 parts 133.6, truth_msm 4 parts 0.5, lawscan 4 parts 0.1.
- Budget at primary R = 1,200: about 1,396 CPU-h (rev 4.3: about 2,204 recomputed). Primary R = 3,000: 1,841.
- Plan rev 4.4 in `X39-plan.md`; rev 4.3 kept at `_x39/X39-plan-rev4.3.md`.
