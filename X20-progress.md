# X20 progress log

- [x] Step 0: merged origin/main (fast-forward to 6a55f038, RM37).
- [x] Code: delta.Transform/wald_statistic; influence transform field, WaldTest, wald_test, bootstrap_column/bootstrap_line, BootstrapSummary.inferential; results ratio fix (R1), transform=, ratio_contrast, linear_functional, attach_bootstrap moved; multiplier transform band; exports.
- [x] TMLEResult.contrast(transform=), ratio (registered-name rule incl. ey[label] and ey1/ey0); CausalResult.ratio.
- [x] LongitudinalResult contrast(transform=), ratio (survival view, OR), rmst, rmtl; SURVIVAL_VIEW_COMPETING_REFUSAL constant; bootstrap field + summary.
- [x] LTMLE n_bootstrap/bootstrap_resampling; LongitudinalData.subset (+_ROW_FIELDS/_SHARED_FIELDS); run_bootstrap TypeError removed, Resamplable protocol; replay strips bootstrap; methods.py routes; study narrows.
- [x] tests: test_contrast_conveniences.py (78), test_ltmle_bootstrap.py (18), survival_grid_law.py; refusal/causal_study/e2e updates.
- [x] Commit db625b2d.
Deviations so far:
  * contrast(scale="ratio") vs registered rr agree to 1e-12 (not bit-identical: different FP order); transform=log vs scale="ratio" IS bit-identical.
  * LTMLE replicate refits with the fit's own random_state for the outer split (parity with point TMLE _bootstrap_point_estimates), not a per-replicate seed; run_bootstrap passes only the data.
  * Added refusal: ratio() on an MSM fit (coefficients are not regimen means).
  * "rmst on a competing fit missing a cause" refusal unreachable (fits report every declared cause); not added.
  * New refusal tests live in the part modules, not test_refusals.py.
- [x] Part (e) committed 56c5072c (logistic_plugin; R witness = calc_varIC in pinned image on one fit's inputs, tests/canonical/ctmle_logistic_plugin; estimate-pairing infeasible: qualifying rows were intercept-only).
- [x] Study modules delegated to a subagent (in progress).
- [x] Docs: roadmap X20 removed; longitudinal-tmle (functionals + bootstrap contract + compositions + refusal row); inference.md; user guides; scope-and-refusals; collaborative-tmle; selector evidence page variance row; references; evidence.md section.
  Deviation: references.md:449 row is the CV-TMLE (Zheng) bootstrap row, not LTMLE; left unchanged; bootstrap pointer added in the longitudinal section instead.
  Deviation: ctmle_discrete.R locator verified 181-196 (plan said 183-196).
- [x] Study subagent was blocked by the auto-mode classifier; it wrote nothing. I implemented the study myself.
  * Deviation: four-node law parameters changed (treatment persistence, hazards 0.04-0.26, light censoring) because the [0.2,0.8] law left ~5 always-followers at node 4 at n=2000 (subagent finding). Exact tests unaffected.
  * Design: every cell in interval_calibration (labels as arm prefixes), shrunken controls derived at generation time; cells share fits in 8 groups; primary scenario = end-of-study rr/or (framework needs one); learners: CellMeans (end/point), MarkovCellMeans (grid; correctly specified, columns each conditional reads).
  * Smoke 20 reps/group, one core under RM36 load: 81,584 core-s (~1.4 h on 16 cores). Committed in design test. Bootstrap failure share max 0.2% (survival).
  * Registry entry, validation-grid row, index grid counts and generated tables deferred to the run (they require artifacts).
- [x] Checks: ruff check/format clean; mypy clean; prose ledger clean (one finding fixed); sphinx -W build succeeded; fast suite 13690 passed/171 skipped, 6 failures fixed in e14ea7f6 (targeted reruns green).
- [ ] PENDING study run (RM36 not merged as of origin/main 6a55f038). Steps:
  1. git fetch && git merge origin/main (resolve registry/grid/evidence/descriptions/roadmap/red-cell owners); rerun fast suite.
  2. Register STUDY in tests/studies/evidence/registry.py registered() (append).
  3. python -m tests.canonical.full_refit_bootstrap.regenerate --jobs 16 (one parallel layer; ~1.4 h); verify LF + manifest hashes.
  4. python -m tests.studies.evidence.document; add validation-grid row; update index counts (forty -> forty-one grid rows).
  5. Apply red-cell rules 2-5 (flip LONGITUDINAL_BOOTSTRAP_INFERENTIAL / owner rows) if any cell red.
  6. Rerun fast suite, prose --update, sphinx -W.
- [x] Implementation review (X20-impl-review.md) remediated: commits 67cbc2e2, 2b6a7578.
  * F1 blocker: all property cells R=4000, B=200; calibration_pass_probability committed (>=0.976 at true SE ratio 0.98; 0.38 at R=1000). Revised budget 163,350 core-s (~2.8 h on 16 cores), scaled from the B=400 smoke. A 300-replicate boot_survival smoke at B=200 (4 workers, under RM36 load) ran 21.7 s/replicate, so the survival block may cost up to ~85k core-s instead of 35k; plan for 2.8-3.7 h wall.
  * boot_survival smoke: 0 main-fit errors in 300; failed bootstrap share 0.34% (< 1% cap); coverage 0.93/0.94/0.93; bootstrap SE vs empirical SD 0.994/0.990/0.984.
  * F2: LICENSED_BOOTSTRAP_DESIGNS (empty) + bootstrap_design_kind; rule 3 per kind. F3: derived bootstrap through ratio/rmst/rmtl/contrast; study reads shipped .bootstrap. F4/F12 wording. F5 witness rerun byte-identical. F6 POINT_BOOTSTRAP_INFERENTIAL. F7-F11 tests/tolerances/seed 20261013/messages. Nits done.
  * Checks: ruff, mypy, prose ledger clean, sphinx -W succeeded, 13 affected modules 2479 passed (-n 4). Full fast suite not rerun (RM36 running).
- [ ] Study run still waits for RM36 merge (steps above unchanged; at run time add the green kinds to LICENSED_BOOTSTRAP_DESIGNS).
- [x] Merged origin/main (RM36, f98e934e) in d1400712; no default-band shape added by X20 (derived estimates are never banded by a fit). Fast suite on the merge: 13966 passed.
- [x] Registered (b25fa617); full run with --jobs 16 (~5 h); artifacts LF. Evidence commit 032481b8.
  Verdicts: 20/23 property cells; all ratio, RMST, control, in-sample/survival/point bootstrap cells green; red: boot_{ey,ate}_crossfit (over-cover, SE ratio 1.23/1.27), boot_ate_clustered (0.924). Primary rr/or pass.
  Rule 3: LICENSED_BOOTSTRAP_DESIGNS = {end_of_study/in_sample, survival/in_sample}; owner X20-bootstrap for the three red cells. Rule 4: point stays True.
- [x] Fast suite after evidence: 14021 passed, 195 skipped. Prose ledger clean. ruff/mypy clean. nox -s docs: see below.
- [x] nox -s docs succeeded. X20 complete; not pushed.
