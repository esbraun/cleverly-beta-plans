# X15 progress (implementation agent)

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15, branch agent/beta-x15,
stacked on agent/beta-x13 (8ca83951 at start; includes X12 and main d7727727).
Venv: worktree .venv (cleverly.__file__ under the worktree, checked).

## Log

- 2026-10-07 start. Read brief, plan rev 2, review.
- Bit-identity pins before any edit: `_x15_bitid.py` dumps 26 default-path fits (estimated g):
  TMLE in sample / CV pooled / fold / cv_evaluation (ate, att, atc) / three arms / weighted /
  delta / incremental / bootstrap / learned rule; CTMLE; DRTMLE 4 guards x 2 reductions in
  sample, CV, nested, delta randomized, delta with the shipped known array; LTMLE in sample,
  CV, survival. Baseline `_x15_bitid/before.pkl` at 8ca83951; a second run compares 0.0.
- Step 1 (refusal texts): changed/deleted texts and their pins: DRTMLE "treatment_probabilities= is
  currently only used with delta=" (deleted; test_refusals_before_the_nuisance_fit moved-refusal row
  now pins the treatment_delta text), DRTMLE "treatment_probabilities= and n_bootstrap= are not
  combined" (deleted; test_drtmle_missing tests converted to admitted-path tests), composite.py
  "randomized=True and treatment_probabilities= select the Díaz..." (now "randomized=True selects ...";
  a declared mechanism gets KNOWN_TREATMENT_DELTA_REFUSAL from missing_treatment_refusal and
  missing_treatment_design_refusal). No RM37 registry file exists beyond those test tables.
- Step 2 sources: subagent wrote `_x15_sources.md`. Findings that change the plan's locators:
  Moore & vdL Simulation 3/Table IV is Section 7.3 of the PMC manuscript (not 4.2); published Stat Med
  numbering NOT confirmed (Wiley 403). Hahn (1998) full text not accessible (Theorem 1/2 roles only
  secondary via Liu & Qin arXiv 2205.13200). vdL & Gruber (2012) published: Thm 1 (IC), Thm 2 (DR
  "= 0 if Qbar=Qbar0 or g=g0"), Sec 4 p.19 (gn=g0 gives D*(Q*,g0)); the "(g - g0) factor per term"
  wording is our derivation. Petersen et al. (2014) Sec 2.1 p.152 (known g0 model), App B Cor 1
  p.180 (-P0 D*(Q,g0) = Psi(Q) - psi0), Sec 3.7 p.162 (MLE g, conservative SE) -> better C3 source
  than Tsiatis (Tsiatis 2008 doi 10.1002/sim.3113 does NOT support the efficiency claim; drop it).
  Kennedy (2019) arXiv v3 Thm 2 Sec 3.3, Cor 2 mechanism term, remark "If the propensity scores were
  known, the EIF would just be the first weighted average term"; JASA numbering not confirmed.
  Benkeser et al. (2017) Thm 1 Sec 3.2; the g fluctuation is algorithm Step 6, not "equation (9)".
- Step 2 side check: pinned tmle 2.1.1 (container cleverly-tmle-cde:2.1.1, deparse(tmle::tmle)
  lines 47-48, 136-147): gbound default 5/sqrt(n)/log(n), ATT pair c(gbound, 1-gbound). TMLE and
  resolve_g_bounds docstrings corrected. No shipped study pairs ATT against R tmle at auto bounds
  (all R tmle runners pass gbound=c(0.01,0.99); tmle_cde/attributable set evalATT=FALSE): no defect.
- Step 2 drtmle_mar replay: canonical_mar_drtmle / mar_drtmle_properties pass 0.5 at G_BOUNDS
  (0.01, 0.99) or auto at n>=250 (lower <= 0.057); multi-arm MAR law g in [0.2, 0.6] at (0.01, 0.99).
  The bounds rule never binds; the bit-identity run (drtmle_delta_known) is 0.0 after the move.
- Step 3 reader audit: bootstrap (data.subset) carried; refute subset carried; placebo
  with_treatment drops (detail sentence names it); simulated confounding drops per perturbed cell
  (with_treatment keeps the declaration only when the replacement equals the treatment, so the
  strength-0 axis keeps it), SimulatedConfoundingResult.known_mechanism_dropped + population line;
  random_common_cause/measurement error/negative control (with_extra_covariate/with_covariates/
  with_outcome via replace) carried; replay/refit reads the data (bit-for-bit test); retarget,
  truncation curve, MNAR tilt and OVB elements read cached KnownPropensity (truncation curve adds a
  `treatment_mechanism` column only on a known fit); OVB `benchmark` REFUSED on a known mechanism
  (dropping a covariate cannot change a declared mechanism; cf_d would be 0 by construction);
  variable_importance: not carried by design (each candidate is prepared from the frame as its own
  treatment, with no declaration); positivity report: `treatment_mechanism` field, "known" in the
  summary header; nuisance report treatment_role "declared_treatment_law"; learned.py unchanged;
  fit_inner_designs reuses KnownPropensity; DRTMLE evaluation companion: column form repeats the
  columns on the companion, else refused (KNOWN_EVALUATION_REFUSAL).
- Code (uncommitted at this point): data/known_mechanism.py (KnownMechanism, KnownNodeMechanisms,
  parsers, refusal texts), CausalData.known_treatment (+from_frame/from_arrays/with_known_mechanism,
  subset, with_treatment), KnownPropensity + NuisanceEstimates.treatment_mechanism, fit_nuisances
  known branch (incremental -> IPSISet.mechanism_known: no mechanism fluctuation, no (A-g) term),
  TMLE.fit(treatment_probabilities=), preflight refusals + bound rule, TMLEConfig.treatment_mechanism,
  DRTMLE fit override and array parser deleted, missing_data_route reads the data, study API
  (PointTreatment/LongitudinalTreatment column mappings; DRTMLEMethod.treatment_probabilities deleted;
  collaborative_tmle unavailable on a declaring design), LTMLE (LongitudinalData.known_mechanisms,
  from_frame/with_known_mechanisms, fit_mechanism known branch, preflight_known_mechanisms: MTP refusal,
  NaN/zero checks, cumulative bound rule; LONGITUDINAL_KNOWN_MECHANISM omission), tmle(g1W=).
  Bit-identity of all 26 default-path pins: 0.0.
- DEVIATIONS (declared): PointTreatment/LongitudinalTreatment take column mappings only (arrays are
  refused with a remedy: a design names columns; arrays go to TMLE.fit/LTMLE.fit). LongitudinalData has
  one field `known_mechanisms` (KnownNodeMechanisms holds treatment and censoring) instead of two.
  Longitudinal node declarations accept [0, 1] (SMART certainty); an at-risk unit's taken arm at 0 is
  refused, and zeros on followed paths fall to the cumulative bound rule. Discrete point MTP
  (`policies=`) refused with its own text (KNOWN_POLICIES_REFUSAL), LTMLE MTP at a declared node
  refused (KNOWN_NODE_POLICY_REFUSAL); known Stochastic longitudinal policies are admitted (exact test).
  Exact-law module is tests/unit/_known_mechanism_support.py (not tests/studies), so no study manifest
  lists it. CV exactness (E2) uses a test-only ReplicaFolds subclass (each fold a law replica):
  random folds are not exact.
- Candidate follow-ups (not shipped): discrete MTP with known g by the same translation as C6;
  LongitudinalData.from_time_to_event / TimeToEvent with a known baseline mechanism.
- Unit+e2e (-n 4, `_x15_unit2.log`): every failure is pre-existing from the X12/X13 stack (unrun
  policy-point-mtp / longitudinal-mtp / point-treatment-survival* studies in method_evidence,
  red_cell_ledger and study_provenance; shift-policies R hash and undeclared ate_shift rows; rm18
  diagnostic calls `canonical_shift_policies.policies`; interventions.ipynb stamp; TimeToEvent root
  pin), plus one X15 break fixed: test_weight_intake looked for `return cls._build(`, now `cls._build(`
  (LongitudinalData.from_frame builds, then declares). The three X15 studies add no failure until run
  (they have no committed results, so method_evidence does not parametrize them yet).
- Study design test: 14 passed, 1 skipped (targeting witness waits for results). Fixes: the never-run
  treatment learners gained predict_proba; budget runs cap `requested_replicates`.
- ruff format/check clean, mypy clean, prose ledger unchanged (one 7-sentence paragraph split; long
  sentences in the new text split except a quotation, a display equation and code-span artefacts),
  `nox -s docs` succeeded.
- Mutation proofs (`_x15_mutations.json`, sha256 backup in `_x15_backup/`, restores verified, tree clean
  after): M1-M11 all killed; M7b (node read at the observed arm) survives as an equivalent mutation,
  because followers have observed == assigned.
- R smoke, 20 reps each, `--primary-only` (`_x15_smoke/`): tmle g1W and ltmle numeric gform agree with
  cleverly to ~1e-10 on every pair (all equivalent). drtmle gn: 10 of 12 pairs equivalent; guard_g/ey0
  underpowered (calibration excess unresolved at 20 reps) and guard_none/ate inconclusive (one
  replicate's coverage differs; paired estimate difference 1e-10, SE ratio differs by 0.015). Neither is
  a disagreement at 20 reps; read them again in the full run.
- Commits: fdaf42cc code + unit tests; cbb61e6d study declarations; 67cf4dea docs.

## Implementation-review remediation (X15-impl-review.md, 1 H, 5 M, 4 L)

- H1: `_refuse_unidentified_regimens` (sequential.py), called from `preflight_known_mechanisms`,
  refuses before any learner a regimen whose at-risk rows (followed through t-1, at risk at t) need a
  declared zero: the assigned arm at a label/rule node, an arm with q > 0 at a stochastic node, a
  level an MTP sends a unit to, or a zero retention of a unit that took the plan's arm. DataError
  names the regimen, the node and the row count. Tests: SMART certainty ('early' refused, always and
  never fitted), stochastic policy on a declared zero, zero retention on followers. Docs sentence and
  table in "Known node mechanisms". Mutations M12 (check dropped) and M7c (check reads the observed
  arm) killed. M7b (fit_mechanism reads the observed arm) stays equivalent, as the review found.
- M2: `preflight_mechanism_support` skips a declared node; test with one rare level at a declared
  3-level node under n_folds=3; mutation M16 killed.
- M3: simulated confounding carries `flipped_mechanism(g0, s) = (1 - s) g0 + s g0[:, ::-1]` on
  every cell that flips the treatment; field renamed `known_mechanism_carried`; population line
  reworded. Test spies `with_known_mechanism` and pins the four carried matrices, NeverFit treatment
  learner, |displacement| < 0.02 at s = 0.01. Mutations M15 (carry dropped) and M15b (unflipped g0)
  killed. The placebo refuter keeps its drop (docs say why).
- M4: discrete point MTP lifted (known branch evaluates PolicySet at the declaration; only
  `ratio="classifier"` is refused, new KNOWN_POLICY_CLASSIFIER_REFUSAL); categorical LTMLE MTP at a
  declared node lifted (`_mtp_numerators` shared by the fitted and the declared branch;
  KNOWN_NODE_POLICY_REFUSAL deleted; continuous nodes cannot be declared). Tests: E4 point MTP at two
  and three arms, exact-law MTP truth at two and three arms, E4 LTMLE flip MTP on the SMART, held
  3-level MTP E4. Mutations M13 (node numerator uniform) and M14 (targeting ratio at a uniform
  mechanism) killed; M14b (PolicySet.evaluate off the declaration) is equivalent, because targeting
  rebuilds the ratio from the bounded propensity in `PolicySet.design_at`.
- M5: TARGETING_WITNESS_FLOOR and `targeting_displacement` on the DR-TMLE pairing (0.005, `ate` per
  guard, `ate[2.0 vs 0.0]` at three arms) and the LTMLE pairing (0.001, contrast at smart_q_wrong);
  the design test checks all three studies (skips until results exist) and reads the witness on the
  2-replicate smoke. The ltmle runner's intercept-only initial was NaN (a one-row coefficient matrix
  drops its names); fixed with drop = FALSE. Smoke (20 reps): DR-TMLE 0.075 per guard and 0.018 at
  three arms on both sides; LTMLE 0.0029 on both sides; point 0.0767 on both sides.
- M6: rejected candidates recorded in the study docstrings and REFERENCE_METADATA (tmle3 LF_known
  multi-arm -> three-arm drtmle scenario; learned-rule cell -> E7 test; ltmleMSM -> msm E4 case).
  New scenario `three_arm_guard_none` in known-treatment-mechanism-drtmle (drtmle a_0 = 0:2, one Qn
  and gn per level, guard NULL); 20-rep smoke: all five pairs equivalent. Three-arm E4 test added.
- L8: KNOWN_EVALUATION_REFUSAL names the CausalData-companion remedy; zero retention on a unit that
  stayed is a contradiction DataError (mutation M17 killed).
- L9: E4 tests on a held survival design, competing risks, and a from_time_to_event container
  (follow-up (a): `from_time_to_event(treatment_probabilities={level: column})` and
  `TimeToEvent(treatment_probabilities=)`; mutation M18 killed); simulated-confounding field pinned;
  `LongitudinalConfig.known_factors` and a summary line; "attains" reworded to "by the remainder
  algebra above" with the abstract-only caveat.
- L10 timings (20-replicate primary-only smoke, --jobs 2 --reference-jobs 2, X12 study running
  alongside): DR-TMLE 43 s, LTMLE 10 s, point 12 s, Python plus R. The property phases were not
  smoked at size. The plan's budget stays about 14.5 CPU-h with a 24 CPU-h cap. Run the three
  studies only after X12's run finishes, never alongside it.
- Follow-ups: discrete point MTP, categorical LTMLE MTP and TimeToEvent shipped in X15
  (natural-extension part (n) added; "fourteen compositions"). X35 (efficient known-score ATT/ATC)
  added to docs/roadmap.md as post-beta priority 2.2 (X2 renumbered 2.1) with its section after X2.
  Known continuous densities stay refused.
- Mutation table (`_x15_mutations.json`, 22 entries, sha256 backups verified, tree clean after):
  20 killed; M7b and M14b equivalent, as recorded above.
- Bit-identity of the 26 default-path pins after the remediation: 0.0.
- Commits: c88c4b77 code + tests; 25f12b37 studies; 356eff14 docs + X35; 39aec58f MTP truth test
  and single rare level; f42c42d1 data-design.md trial example gets its probability columns (it
  failed test_documentation_runtime).
- Unit+e2e after remediation (-n 4, `_x15_unit3.log`): the only new failures beyond the pre-existing
  X12/X13 set are the three X15 studies' artifact gates (method_evidence, study_provenance,
  canonical_runner_parity: no manifest or results until the registered run) and the data-design
  example, now fixed. ruff, mypy, prose ledger (no new finding) and `nox -s docs` clean.

## Merge of origin/main and roadmap (2026-10-07)

- X13 merged into main (PR #270, 5149315d). `git fetch origin main && git merge origin/main`:
  one conflict, the roadmap table (main added X31 at 1.18 and moved X26 to 1.19, X2 to 2).
  Resolved as X31 1.18, X26 1.19, X2 2.1, X35 2.2. Merge commit d749577c.
- The merge brings X12's growing default `density_bins` (None -> max(20, ceil(2 n^(1/3)))). No
  re-pin: none of the 26 pins fits a continuous density. Targeted tests 191 passed, 3 skipped
  (targeting witness); bit-identity compare against before.pkl: 0.0 on all 26.
- Step 2 done (25dfe2e3): X15 row and section deleted; the only `#x15-` link was the row itself;
  X35 dependency "X15" -> "the shipped known treatment mechanism". Prose: no new finding, ledger
  unchanged after --update. ruff format/check clean, mypy clean (110 files), `nox -s docs` ok,
  62 changed files all i/lf w/lf.
- Step 3 done: pushed agent/beta-x15 at 25dfe2e3 (first push).
- Step 4 gate check (X13 follow-up, `constant_node_plugin`): the follow-up's status fires on any
  LTMLE node regression whose fitted rows hold an all-0 or all-1 target (`constant_nodes`), not
  only survival nodes. The point TMLE and DR-TMLE studies never enter the sequential engine. The
  LTMLE study is an end-of-study SMART (two nodes, binary Y, in sample n_folds=1, n=2,000):
  followers per plan ~417 (always) and ~469 (never); P(no follower with Y=1 or with Y=0) per
  draw is at most 1.1e-29 (always, all ones). Node 1 regresses a quasibinomial prediction in
  (0, 1). So none of the three studies can publish or gate on such a row; they need not wait.
- Red-cell owner `X15-known-mechanism` has no row in the roadmap's Red-cell owners table yet;
  add one only if the run publishes a red cell.

## Study runs (step 4)

- Run 1 `known_mechanism` launched 2026-10-07 22:34, detached, PID 48444, HEAD 25dfe2e3 (= pushed),
  `--jobs 12 --reference-jobs 12` (headroom for other agents' -n 2 probes). Logs
  `_x15_run1.log`, `_x15_run1.log.err`. The orchestrator's machine-load check (docker ps /
  tasklist) was denied by the classifier; per the orchestrator it was skipped, not retried.

- Run 1 exited 22:40. Counts match the declaration: primary 1,000 x 2 scenarios ("2000 samples"),
  12 estimand rows per side; properties accuracy 1,000, bootstrap 500 at n=500, calibration
  2,000 (+ two derived controls), rate 1,000 at each of 500/2,000/8,000, direction 2,000 pairs.
  Gates: equivalence 12/12 equivalent, performance 24/24 pass, properties 23/23 pass (control
  bias 0.0790 discriminated, coverage 0.029); variance_direction SD ratio estimated/known 0.989
  (0.980, 0.998); root-n slopes -0.512 (empirical) and -0.498 (reported); targeting witness
  passes. No red cell, so no owner row.
- Harness defect found by the committed rows (not a study red): the three X15 property modules
  named their (family, cell, estimand, truth) table `declared_cells`, which the shared
  evidence tests read as PropertyCell objects (AttributeError .property/.dgp), and the families
  known_mechanism_accuracy / bootstrap_coverage / variance_direction were unclassified in
  test_no_property_row_publishes_another_row_s_verdict. Fix de9f5626: renamed to
  `declared_truths` (design test binds the committed truths to it, new
  test_each_committed_property_truth_is_the_declared_one); accuracy + bootstrap endpoint-gated
  with per-row checks mirroring _accuracy_verdicts; variance_direction diagnostic. No result
  moves; run 1's manifest hashes the pre-rename properties module (Python hashes are not gated).
  Remaining point-study failures are all step 5 (no evidence page / grid row yet).
- Artifacts bb204234, harness de9f5626, pushed. Run 2 `known_mechanism_drtmle` launched at
  de9f5626 (= pushed, clean), PID 33860, --jobs 12 --reference-jobs 12, logs `_x15_run2.log(.err)`.

- Run 2 failed 23:11 in the R phase: "2917 of 5000 workers returned no result at all ... killed
  rather than erroring"; mclapply: "scheduled cores 1, 2, 3, 4, 5, 9, 11 did not deliver results".
  Diagnosis: whole forked workers died, not fits. With mc.preschedule=TRUE and 5,000 groups on
  12 cores, cores 1-8 own 417 groups and 9-12 own 416; cores {1,2,3,4,5,9,11} own
  5x417 + 2x416 = 2,917, exactly the loss. A fit error would have come back as a study_error
  value (study_fitter), so a kill (kernel OOM) is the consistent cause. study_cores caps only by
  object.size(groups) vs MemTotal and printed no cap; it ignores per-worker COW growth and
  drtmle working memory. VM memory not inspected (load/docker inspection denied earlier).
- Job count cannot move a result: Python draws per replicate from draw_replicate(STUDY, ...)
  stream seeds and fits deterministic GLM nuisances; the R runner uses no RNG (given Qn, gn,
  cvFolds = 1, glm reductions). No new declaration.
- Python phase not reusable: the run used a TemporaryDirectory (no --cache), deleted on exit;
  nothing hand-edited. Re-run 2b launched at de9f5626 (clean, = pushed), PID 35988,
  `--jobs 12 --reference-jobs 6 --cache ../cleverly-beta-plans/_x15_run2b_cache` (fresh empty dir,
  so an R failure no longer loses the Python phase; KEEP the dir until the PR merges, see below). Logs
  `_x15_run2b.log(.err)`.

- Run 2b failed ~00:07 in R: "scheduled core 2 did not deliver a result", 834 of 5000 lost
  (core 2 of 6's prescheduled share). Its progress lines (printed after each fit at index %% 10
  == 0) show core 2 completed index 650 and died before 680, so it fitted groups 2..38 that run
  2's core 2 lost; run 2's core 2 printed nothing (died before index 50), run 2's core 4 reached
  1240. Deaths at varied points, not one group.
- Crash probe (`_x15_probe_one.R`, `_x15_probe_driver.R`, log `_x15_probe.log`): replicates 0-10
  and 125-140 of every scenario (135 groups, covering run 2's core-2 groups 2-50 and run 2b's death
  window 656-680, mapped by interaction(scenario, replicate) with scenario fastest), copied
  byte-for-byte from the cache into `_x15_probe_subset.csv.gz`; each group fitted by the runner's
  own fit_one in its own Rscript, one at a time, in one container (`--memory 2g --cpus 1`).
  Result: 135/135 exit 0, 3 rows each, fit 0.1-7.2 s, peak RSS <= 340 MB per process (mostly the
  subset itself). No group crashes alone, so the cause is memory (forked workers' copy-on-write
  growth over the ~2 GB parent holding samples and its split).
- Run 2c launched from the cache at de9f5626 (clean, = pushed), PID 48588, `--jobs 12
  --reference-jobs 3 --cache _x15_run2b_cache`; "reusing the cached Python phase". Logs
  `_x15_run2c.log(.err)`.

- CACHE RETENTION (orchestrator, RM39 decision on declared-run caches): keep
  `C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x15_run2b_cache` (run 2's Python phase,
  and run 2c's reference results once it succeeds) until the X15 PR merges, for audit; delete it
  only after the merge. Run 3 gets its own cache dir `_x15_run3_cache`, kept on the same terms.

- Run 2c succeeded (R phase 5,000 fits, drtmle 1.1.2 commit 538a3a26). Counts: 1,000 replicates
  per scenario per side (3 rows two-arm, 5 rows three-arm); property accuracy 1,000 per guard.
  Gates: equivalence 17/17 equivalent, 0 dropped; performance 34/34 pass (coverage 0.940-0.965,
  SE ratios 0.972-1.059); properties 4/4 pass; targeting witness and committed truths pass. No
  red, no owner row. Remaining failures are the step-5 evidence-page set, same as run 1.
  Artifacts f3566c9c, pushed.
- Note for step 5 (orchestrator, RM40): DRTMLE's doubly robust interval is established with a
  known mechanism or with both nuisances consistent, not in the one-wrong case with estimated g.
  Phrase the evidence page's DR claim for the known-mechanism case only.
- Run 3 `known_node_mechanisms` launched at f3566c9c (clean, = pushed), PID 29856,
  `--jobs 12 --reference-jobs 3 --cache _x15_run3_cache`. Logs `_x15_run3.log(.err)`.

- Run 3 `known_node_mechanisms` finished 00:57: 1,000 reps x 2 scenarios per side; equivalence
  6/6, performance 12/12, properties 2/2, witness and truths pass. No red. Artifacts 124d8aaa.
- Step 5 (1d3b792d): three pages, one per study (the generator reads one level-one section per
  page, and every current page holds one study): known-treatment-mechanism.md,
  known-mechanism-dr-tmle.md, known-node-mechanisms-ltmle.md; the DR-TMLE and LTMLE StudyRecords'
  `document` moved accordingly (anchors unchanged). Generated tables filled by
  tests.studies.evidence.document (which gained renderers for known_mechanism_accuracy,
  bootstrap_coverage, variance_direction); grid rows, method-evidence index (toctree, counts 63
  studies / 64 pages), technical-reference matrix row, evidence/contract links. DR interval
  scoped to the declared case; point-treatment-tmle.md no longer routes flexible g + wrong Q to
  DRTMLE (RM40, orchestrator). Prose ledger unchanged.
- Step 6: merged origin/main (75ff488a, clean); ruff, mypy, LF (92 files, 86 lf + 6 binary), docs -W
  ok; targeted -n 2: 2,636 passed (X15 units, design, drtmle_missing, ledger, provenance, runner
  parity, doc links/prose, estimator contract, weight intake); test_method_evidence full 3,702
  passed pre-merge and grid/known/longitudinal-mtp subset 801 passed post-merge. Full fast suite
  left to CI (machine on X17). Pushed 75ff488a. PR body: X15-pr-body.md.
- Slip to report: one peek command at ~01:40 included `tasklist ... | head -0` (the denied
  load-check family) by mistake; it printed nothing and was not acted on.

## Post-run review remediation (X15-postrun-review.md, 1 H, 1 M, 6 L, 2 I)

- H1 scoped (point-treatment-tmle.md, data-design.md, inference.md, tmle.py docstring,
  known_mechanism.py docstring); missing outcomes / CDE own row. M1: theorem.md table + conditions
  row, DR page fourth limit (grid row "four declared limits"), drtmle.py randomized docstring;
  n_bootstrap= RESTORED as refusal on guarded DRTMLE + delta= + declared data
  (KNOWN_MISSING_OUTCOME_BOOTSTRAP_REFUSAL), unguarded bootstrap kept; scope-and-refusals row.
  randomized=True + delta= + n_bootstrap= (pre-existing) left for RM40a. L1 renderer per-row SD/SE
  ratio. L2 reworded. L3 ARMS text moved to X15 cell descriptions. L4 Moore & vdL in matrix row.
  L5 calibration pass-probability test (0.936 at R=2,000). L6 superseded by RM39a1 resume key
  (PR body). I1 in PR body. Prose: three paragraph-length findings fixed by splits; ledger
  unchanged. PR body remediation table added.

- Remediation commit 27fe58d2 pushed; targeted -n 2: 6,147 passed (incl. all of
  test_method_evidence), docs -W ok, LF ok; PR body updated with the remediation table. CI 9/9 green
  at 27fe58d2. Main had moved to 6996568a (PR #274, X13 follow-up) after CI; a local trial merge
  was clean, mypy clean, 2,312 targeted tests passed (X15, inference-status registry, event-free
  node, point-survival studies, ledger, doc links); trial aborted. `gh pr view 276` MERGEABLE;
  merged with `gh pr merge 276 --merge --admin`: merge commit 60048e47 (2026-10-08 10:44 UTC).
  Caches _x15_run2b_cache and _x15_run3_cache deleted. X15 DONE.

## Remaining steps (exact)

1. DONE 2026-10-07 (merged origin/main instead). When main gains commits: `git merge origin/main` in this worktree; re-run
   `pytest -q -n 4 tests/unit/test_known_treatment_mechanism.py tests/unit/test_known_node_mechanisms.py
   tests/unit/test_known_mechanism_study_design.py tests/unit/test_drtmle_missing.py` and the
   bit-identity compare (`python ../cleverly-beta-plans/_x15_bitid.py
   ../cleverly-beta-plans/_x15_bitid/before.pkl compare`; re-pin on the new base first if X13 moved a
   default path).
2. DONE (25dfe2e3). After X13 lands, roadmap edits: delete the X15 row and its section, and fix every `#x15-...`
   link. X35 is already added. Add no MTP or TimeToEvent candidate rows: they shipped here.
3. DONE: pushed 25dfe2e3. Push agent/beta-x15 (standing permission) once the stack is current.
4. After X12's study run finishes (never alongside it), run the three studies once, last, at full
   budgets: `python -m tests.canonical.known_mechanism.regenerate`,
   `python -m tests.canonical.known_mechanism_drtmle.regenerate`,
   `python -m tests.canonical.known_node_mechanisms.regenerate` (jobs per the CPU rule). Red cells
   follow the declared reporting policy (owner X15-known-mechanism); never retune margins, floors or
   budgets. The design test's targeting-witness cases then stop skipping.
5. Write docs/technical-reference/method-evidence/known-treatment-mechanism.md with the three study
   anchors, add the validation-grid rows and the evidence links, then `python -m tests.prose --update`.
6. Final: full fast suite (`pytest -q -n auto --dist loadgroup` when the machine is free), ruff, mypy,
   `nox -s docs`. The PR body notes the deviations, including the wrong outcome regression that omits
   W2.
