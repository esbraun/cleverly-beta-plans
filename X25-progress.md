# X25 progress

- 2026-10-03: start. Branch agent/beta-x25 == agent/beta-x24 tip fc184413 (floor 10 decision included).
  X24 rules in force: MINIMUM_INTERVAL_CLUSTERS = 10 (4-9 and <4 -> few_cluster_plugin), df t(J-2) for
  10 <= J < 40. LTMLE is not fold-evaluated, so df = J-2 (no J-V term).
- ea4c608b code+tests commit; b8cc5244 merged agent/beta-x24 c0f6aa7f (conflict in LTMLE.fit docstring, took x24 text + X25 sentence).
- Source mutation proofs (script _x25_mutate.py, results _x25_mutations.json, backup _x25_backup2/ +
  _x25_backup2.sha256, src hash-verified intact after): grouping dropped, post-condition+grouping
  dropped (leakage witness), inner groups None (fit_on_rows), row aggregation, mean aggregation,
  size term (-psi) dropped, df J-1, label count for positive mass, one bootstrap kind: all KILLED,
  each by its named test in tests/unit/test_clustered_cross_fitted_ltmle.py.
- Plan deviations: (1) one-cluster id= is refused by the container (DataError "id identifies a
  single cluster; cluster-robust variance is undefined") before any split, so no resolve_n_folds
  warning; test pins that. (2) curve/size witnesses use J=60 unequal40 (sizes 10..70) seed 20261101,
  not Uniform{2..18}; measured cluster/row variance 4.62 on the contrast, pinned > 3.0.
  (3) floor is now 10: the few-cluster check runs at J=9 (status few_cluster_plugin), df 10 at J=12.
  (4) X27 grid row + section added to docs/roadmap.md now (needed by the roadmap-reference test);
  the X25 row/section deletion and cross-reference rewrites stay deferred until X24 lands.
- Study harness written: tests/studies/clustered_crossfit_ltmle.py (+_properties), few_cluster_crossfit_ltmle.py
  (+ few_cluster_crossfit_properties.py), tests/canonical/lmtp_clustered_ltmle/ (run_study.R, regenerate,
  README), tests/canonical/few_cluster_crossfit_ltmle/; registry, descriptions; shared rule
  property_verdicts.few_cluster_reference_verdicts (X24's study now calls it too, refactor only).
  Band label renamed clustered_regimens (ARMS key). Band design (10 fits): p0 0.8590, crit 2.409,
  power 1.0 at R=2,400 -> BAND_REPLICATES 2,400. Coverage power table (CP 99% inside (0.92,0.98)):
  R 2400: .5865/.8925/.9897; 4000: .8548/.9915/.9999; 6000: .9708/.9998/1.0 at cov .935/.94/.945.
- Study A R smoke (3 replicates, primary-only, docker cleverly-lmtp-crossfit:1.5.4): runner ran with id,
  censoring, exact ratios, realized grouped folds; ife SE == cluster-sum SE of lmtp row EIF to 1e-10
  checked inside the runner on every plan fit (no stop). 61 s wall for 3 reps incl. container start.
  Paired point diffs ~1e-4 (pooled vs training-fold fluctuation, as canonical-ltmle-crossfit).
- Study B failure-only probe started (single process, 2,000 draws x 6 cells, the cells' own first
  2,000 streams, no estimates): log _x25_failure_probe.log.
- Docs (step 12, partial): longitudinal-tmle.md new "### Clusters" section (anchor #clusters; step,
  conditions, Remark 3, side effects, fast-evidence table, studies by slug, limits), replay sentence,
  "One design is refused above one fold", msm= paragraph -> X27, refusal row deleted, bootstrap
  licensing row names cluster_cross_fit; cv-tmle.md clusters/outcome-scale rows, refusal row deleted,
  remedy text, X25 sentence -> shipped + link; inference.md status row + clusters paragraph;
  scope-and-refusals.md (row deleted, msm row -> X27, "in-sample" dropped); msm-projections.md X27 x3;
  data-design.md, methods-learners.md, architecture-invariants.md (invariant), references.md (two
  places), method-benchmarking.md lmtp row, evidence.md variant table, natural-extension-verdicts (f)
  shipped; longitudinal-tmle.ipynb Step 6 + trust markdown (docs build does not execute notebooks:
  nb_execution_mode="off"). Prose: 2 new paragraph-length findings fixed by splitting; ledger 0 undecided.
  sphinx -W build succeeded (0 warnings).
- NOT YET (need study runs): study pages, validation-grid rows, technical-reference index counts,
  "the ten registered longitudinal TMLE rows" count + evidence-table links in longitudinal-tmle.md,
  links from the Clusters section to the two pages.
- Study B failure-only probe DONE (1,411 s single process): equal40/J10 3, unequal40/J10 8 failures of
  2,000; J20 and J30 zero for both sizes. Declared rule applied: both J=10 cells DROPPED; grid
  J in {20, 30} x {equal40, unequal40} (4 cells x 3 arms). Recorded in
  few_cluster_crossfit_ltmle.FAILURE_PROBE and pinned in the design test; docs limit row now
  "4 to 19 clusters" (below 10 status; 10-19 t intervals unmeasured cross-fitted; F28 owns).
  ORCHESTRATOR: F28 section text should name the unmeasured cross-fitted 10-19 range (roadmap step).

## Commits (agent/beta-x25, not pushed)
- ea4c608b code + tests + law module + X27 roadmap row/section
- b8cc5244 merge agent/beta-x24 (c0f6aa7f)
- 9ebfadeb declaration commit (both studies, red-cell policies in message; J=10 cells dropped by probe)
- 76cdf531 docs
Checks at 76cdf531: ruff format/check clean (whole tree), mypy clean, 561 related tests pass at -n 2,
sphinx -W build succeeded, prose ledger 0 undecided. Evidence-framework tests: only expected reds
(artifacts/manifest/grid rows of the 4 unrun X24/X25 studies, and upstream X8/F20/X23 pending runs).
Smokes (20 reps, one process, disposable): A properties 16 s, 0 failures; B properties 10 s, 0
failures; B primary regenerate 20 reps wrote 6 artefacts; A primary R smoke 3 reps clean (above).
Risk to note: B iid_t_control at J=20 read SE ratio 0.74-0.79 in the 20-rep smoke (scaled latent is
weaker); its 0.80 ceiling may read red. Reporting policy, F28 owner; nothing changes.

## STATUS: ready for merge/study. Remaining steps, in order
1. When X24 lands (or agent/beta-x24 gains commits): merge it (and origin/main) into agent/beta-x25.
2. Roadmap (deferred): delete X25 grid row (1.6) and the X25 section; X27 keeps priority 1.6;
   rewrite every #x25- link (roadmap F22 paragraph ~line 1406 "X25 holds ...", F22 grid row needs);
   F22 keeps C-TMLE only; F28 section names clustered-cross-fitted-ltmle and
   few-cluster-cross-fitted-ltmle and the unmeasured cross-fitted 10-19 cluster range (J=10 dropped
   by the failure probe) plus 4-9; F28 owner text in the red-cell table only if a red row exists.
3. Push agent/beta-x25 (run guard). With nothing else on the machine, run once, Study A then B:
   `python -m tests.canonical.lmtp_clustered_ltmle.regenerate` (needs docker image
   cleverly-lmtp-crossfit:1.5.4, present), then `python -m tests.canonical.few_cluster_crossfit_ltmle.regenerate`.
   LF artifacts, verify manifest hashes. Budget: A ~20,400 Python property fits + 1,600 primary
   (~0.1-0.15 s each) + R 1,600 x 3 plans; B 16,000 property fits + 1,000 primary.
   Red-cell routes as declared in 9ebfadeb.
4. `python -m tests.studies.evidence.document --slug clustered-cross-fitted-ltmle` and
   `--slug few-cluster-cross-fitted-ltmle`; write the two method-evidence pages
   (clustered-cross-fitted-longitudinal-tmle.md, few-cluster-cross-fitted-longitudinal-tmle.md),
   validation-grid.md rows, technical-reference index.md counts, red-cells.md if needed.
5. longitudinal-tmle.md: link the two pages from the Clusters section and the evidence table
   (add two rows), "the ten registered longitudinal TMLE rows" -> twelve; notebook trust paragraph
   may link the page.
6. python -m tests.prose (+ --update, judge), nox -s docs, full fast suite
   `pytest -q -n auto --dist loadgroup`.
7. PR body: lead with the lifted refusal and the default change (fit(id=) now cross-fits with 10
   folds, warning below 10 clusters), the bootstrap-kind split, mutation proofs (list above), both
   studies + commands, plan deviations (one-cluster DataError from the container; J=60 unequal40
   witness; floor-10 adaptation; J=10 cells dropped; few_cluster_reference rule shared).
- e94ff058 orchestrator decision (floor 20 for cross-fitted clustered LTMLE): constant
  MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS=20, cluster_inference_status(minimum=), reason names F28
  4-19; pins at 19/20 (+ in-sample 19 -> t17), mutation; docs + F28 text; plan section appended.
  Checks: ruff, mypy, 790 related tests (only upstream red-cell/npcausal/F20 failures), sphinx -W 0
  warnings, prose ledger 0 undecided. Remaining steps unchanged (F28 text already done here).
- 24cc6ffd X25 impl review remediation: #1 static pair renamed cluster_robust_static/iid_control_static
  + descriptions; #2 incidence_total cluster identity + mutation; #3 second failure-only probe
  (streams 2,000-3,999 per kept cell, 1,000 primary) 0 failures (_x25_probe_ext.log), run-time failure
  route declared (cell drops to F28, rerun without it); #4 Study B CONTROL_DESIGN (IID 0.59-0.68,
  cluster 0.94-1.03, 300 design-stream draws) pinned with upper-bound check; progress-note "0.74-0.79"
  was 20-rep noise; #5 F28 grid row + scope row name floor 20; #6 replay folds spy; #7 cross-fitted
  zero-mass floor witness + mutation; #8 IID-control probes recorded; #10 df J-1 and label count
  re-run: both KILLED ([...-21], [weighted-40]); #11 reason now states both floors generically;
  #12 X27 basis linked. #9 deferred (roadmap after X24); F22 "below 40" note added to X24-progress.md.
  Checks: ruff, mypy, 260 + 327 + 506 related tests at -n 2, sphinx -W 0 warnings, prose 0 undecided.
- e3248a85 merged agent/beta-x24 8d2650b0 (contains origin/main c60bb575). X24's
  MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS=20 now governs every LTMLE fit; my
  MINIMUM_CROSS_FITTED_LONGITUDINAL_CLUSTERS removed; tests/docs adapted (19/20 pins both paths,
  point-treatment-floor mutation). Roadmap done: X25 row+section deleted, X27 at 1.6, F22 narrowed,
  F28 section/grid/table name cross-fitted 4-19. 666 related tests pass at -n 2, ruff/mypy clean,
  prose 0 undecided.
- BLOCKED: `git push -u origin agent/beta-x25` was denied by the permission classifier
  ("Out-of-Place Publication"); a following sphinx build was also denied. The declared runs need the
  pushed branch (run guard). Remaining: push (user/orchestrator), sphinx -W, Study A then B, pages,
  grid rows, full fast suite, PR body.
- Runs done. Study A first run: all 8 clustered_inference + 5 paired + 10 truth pass; band cell red
  (0.9333, CI 0.919-0.946). Declared route: no defect found (multiplier crit 2.387 vs oracle 2.409;
  max-t q95 2.50; point-treatment clustered band 0.938 at J=200) -> 7cf13c12 reporting + F28, pushed,
  re-run with --skip-reference reproduced it. Study B: 5/5 truth, 8/8 scored cells, 0 failures.
- 84bd92c3 artifacts + pages + grid rows + red-cell ledger + provenance rows; merged origin/main
  12fd6820 (clean); full suite 15,860 passed / 245 skipped; sphinx -W clean; prose 0 undecided;
  pushed 0dcffe6b. PR body at X25-pr-body.md. No PR opened (none exists for the branch).
