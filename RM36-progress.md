# RM36 implementation progress

Worktree `C:/Users/erics/Documents/Projects/cleverly-tmle-beta-rm36`, branch `agent/beta-rm36`.

## Log
- 2026-10-02: started. origin/main at 8ec68865.
- Surveyed every registered study's default band shape (three Explore agents); probe
  `%TEMP%/rm36_probe_shapes.py` timed every subject fit with the band forced on.
- Amendment A1-A5 appended to RM36-plan.md (new unpaired study `default-simultaneous-bands`,
  DR-TMLE/clustered/regimes moved into it, no RM38). A6 appended (strata law change).
- Merged origin/main (RM37, 6a55f038) into the branch (fast-forward, before any commit).
- Seeds: default bands 20263601/20263602, strata 20263611/20263612 (20261001-4 are taken).
- tmle3 `fit$summary` fails on a stratified spec with two base params at ed72f8a
  (names/initial_psi matrices -> 12-column table, 10 names). Runner computes the same summary
  from `fit$estimates` (cov(IC), sqrt(diag/n), qnorm(0.975)). Alignment check passes.
- Strata law: Q coefficients A 0.7->1.0 and V 0.6->0.9 (ATE gap, control displacement);
  necessity family restricted to the outer strata (middle stratum displacement 0.22 SD max).

- Replay witness (F3): first 5 replications of every existing property cell of multi-arm,
  LTMLE, survival, competing (ordinary + cross-fitted) and arm-indexed: max abs diff 0.0.
  Smoke primaries: LTMLE/survival python rows differ from committed by up to 5e-16 (about 2 ULP; numpy 2.4.6->2.5.3, scipy 1.18.0->1.18.1, sklearn 1.9.0->1.9.1).
- Design test: every control has power >= 0.99 (longitudinal_msm R 4000, pre-declaration).
- Red-cell policy declared in commit 8b07ba81 (plan section 5; no budget/margin/law moves).
- Declaration commit 8b07ba81. Full-run pipeline %TEMP%/rm36_run_all.ps1 started 12:02; it
  waits before each study until no foreign python/R process runs (X20 was testing).

## Checklist (plan section 4 plus amendment; B4, D6, D7, E1-E3, F, G done)
- [x] Amendment written into RM36-plan.md
- [x] B1 shared harness (simultaneous.py, simultaneous_coverage_verdicts moved)
- [ ] B2 recompute test (existing generic test covers it; add explicit one)
- [x] B3 helper unit test (tests/unit/test_simultaneous_cells.py)
- [ ] B4 provenance rows
- [x] C1 multi-arm dedicated batch + declared_cells
- [x] C2 LTMLE piggyback
- [x] C3 survival A + B
- [x] C4 competing A + B, joint_cells keyword
- [x] C5-C7 moved to new study (A3)
- [x] C8 band_cells text
- [x] D1 law, D2 runner + record + registry, D3 R runner, D4 properties, D5 descriptions
- [ ] D6 exact-law witness
- [ ] D7 refusal pinning
- [x] AM default_bands study modules + keywords on 27 source fit functions
- [ ] E1 design test, E2, E3, E4
- [ ] F1 smoke (strata done), F2, F3 replay
- [ ] G declaration commit
- [ ] H full run
- [ ] I artifacts
- [ ] J docs
- [ ] K roadmap
- [ ] L checks

## Full-run results
- 12:13 multi_arm_tmle3: exit 0. arms band 0.9446, control 0.8150. Only properties.csv,
  property-replicates.csv.gz, manifest.json moved.
- 12:28 tmle3_stratified: REFUSED (gated). Red: primary truth ey[1][V=2] for BOTH cleverly and
  tmle3 (coverage 0.917, CI lower 0.892 < 0.90; unbiased, SE ratio 0.985; paired equivalent);
  property v2_ey1__correctly_specified (0.9208, CI 0.9056-0.9344); strata band 0.9046
  (0.8881-0.9194); crossfit_strata band 0.9192 (0.9038-0.9329). Everything else green.
  Section 5 diagnosis (scratch copies %TEMP%/rm36-refused/tmle3_stratified): oracle band at the
  design critical value (2.846 / 2.778) covers 0.9121 / 0.9258 on the same rows, so both bands
  under-cover; the package critical value averages 2.816 / 2.750 (fixed-seed multiplier draws,
  R5). The family's pointwise calibration sits at the lower edge (v2_ey1 0.921, several at
  0.938-0.939), driven by ey[1][V=2] ~ 0.94 in the smallest stratum (n_s ~ 400). Reading:
  finite-sample shortfall, no defect (tmle3 identical). Route: keep the default; commit
  reporting policy, re-run once with same seeds, publish red with an owner.
  Study dir reverted (artifacts removed).
- Pipeline killed while waiting (docs edits had dirtied the tree); docs moved to
  %TEMP%/rm36-docs-wip; multi-arm artifacts reverted (first-run copies in %TEMP%/rm36-firstrun).
  NOTE: cleverly_worktree_clean is false in every regenerated manifest regardless, because the
  driver writes the artifacts into the repo before the manifest. Not fixable by me.
- 4a3781df: strata study -> reporting (route committed before the re-run).
- 13:09 strata re-run: all six artifacts hash-identical to the refused run (scratch copies);
  committed a5e16028.
- 13:18 multi-arm re-run committed c283b55d (property artifacts identical to the first run).
- 13:48 default_bands crashed (pre-verdict): multi-arm DR-TMLE source fit raises when its
  propensity bound activates (source-study audit). Fixed with require_unbounded=False (a0a69a5c).
- 13:52 ltmle committed 7e559f97: regimens band 0.9450, control 0.8125. Primary rows moved by
  <=1 ULP (replicates/summary/performance/equivalence rewritten).
- 13:58 survival REFUSED: all_reported band 0.9214 (0.9140-0.9283), curve_always band 0.9355
  passes. Oracle band (c*=2.622) 0.9241; pointwise static_t2 0.934 -> finite-sample; route
  reporting (a0a69a5c), owner X14. Re-run 15:44 committed cd6652b3, hash-identical.
- 14:35 competing committed 3a25ecee: all_reported 0.9467, curve_always 0.9492; primary untouched.
- 16:24 default_bands OOM (shift_grid 320-bin density, ~1.9 GB per fit x 16 workers). Re-run
  with --jobs 8 (result-neutral; per-replication seeds).
- 17:42 default_bands committed 8e6d3ebd (reporting). 22/25 bands pass, 25/25 controls pass,
  primary 7/7. Red: categorical_ltmle 0.9250 (oracle 0.9267 at c*=2.689), categorical_ltmle_crossfit
  0.9317 (oracle 0.9325), cde_z0 0.9171 (oracle 0.9200 at 2.331); source pointwise calibration near
  the lower edge -> finite-sample; owner `default-band-shortfall` (new Red-cell owners row).
- Owners: X14 (survival all_reported), strata-boundary-mean (5 strata rows), default-band-shortfall.
- Docs restored from WIP, generator run, grid rows added/updated, red-cell ledger regenerated,
  prose ledger clean.
- Fast suite: 13789 passed, 1 failed (strata runner row shape) -> runner reshaped (efdd54b2),
  strata re-run byte-identical except manifest (e03513dd). Evidence/ledger/provenance/runner
  suites 2505 passed. ruff, mypy clean; prose no unjudged; nox -s docs succeeded.
- Docs commit 4acc8579. DONE (not pushed).
- Review remediation (RM36-impl-review.md): survival all_reported moved to `band-finite-sample`
  (renamed from default-band-shortfall; X14 owner row removed); owner acceptance rewritten as
  reading + closure; owners-intro sentence (standing readings, do not gate beta);
  tests/unit/test_band_shortfall_reading.py rebuilds every quoted diagnostic number; "not the main
  cause" with package-vs-oracle gaps; inference.md correlation claim dropped; strata law sentence
  fixed; DR-TMLE bound hit count 1/2400 (replicate 1862) recorded; README --jobs 8.
  Correction: primary moves are <= 5e-16 (about 2 ULP), not 1 ULP; cleverly_worktree_clean false
  is the driver's write-before-status order (declared_run.py would record true but needs a push).
