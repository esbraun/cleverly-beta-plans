# X12 progress (implementation agent)

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12, branch agent/beta-x12,
stacked on agent/beta-f1 (7fcc6c7e at start; clean, no X12 commits).

## Log

- 2026-10-03 start. Read brief, plan rev 2 (section 6 binding), review, F1 progress.
- Baseline fast suite at -n 2 was too slow under X8's load and was stopped; F1's log records the
  pre-existing failures (artifact-dependent tests of the unrun X27 and F1 studies).
- Rename (6.3) applied by `_x12_rename.py` + `_x12_rename2.py` (identifiers only, roadmap.md
  skipped until F1 lands, reviews/ and committed artifacts untouched): shift.py -> policy.py,
  ShiftSet/ShiftSupport/check_shift_support -> PolicySet/PolicySupport/check_policy_support,
  shifts= -> policies= (TMLE, submodel builders, CausalStudy fields, synthetic dataset),
  ey_shift/ate_shift -> ey_policy/ate_policy, shift_means -> policy_means, axis/kind "shift" ->
  "policy", LTMLE _REFUSED["shifts"] -> _REFUSED["policies"] (redirection, 6.9).
- Point side (phase B) implemented: Scale, Piece, Piecewise, Randomizer, ModifiedPolicy,
  RiskRatioTilt (own axis "rr_tilt", ey_rr_tilt/ate_rr_tilt), branch machinery
  (policy_branches), Equation (3) generic + closed forms (Shift byte-identical `_shift_ratio`),
  discrete formula (discrete_assignments, induced_probabilities), PolicySet with component
  expansion + mixing matrix for randomized policies (policy_means mixes means and curves),
  design_at(bounded propensity) for categorical, classifier route (learners/density_ratio.py,
  PolicySet.evaluate_by_classifier, TMLE(ratio=)), R2/R3/R4/R5/R6/R9/R11'/R14 refusals.
  Deviation: R14 also requires the busiest assigned dose to receive more distinct observed
  doses than the policy has pieces (a coarse exact-law grid with a legitimate piecewise map
  otherwise trips the share-only test). R14 applies to declared ModifiedPolicy only.
  Deviation: PolicySupport replaces delta/cap with `policy` (describe_policy text) and
  capped_fraction with moved_fraction.
- Tests: tests/discrete_law_policy_point.py (unit/multiplicative/piecewise/binary/three-level
  grids; exactness condition asserted), tests/unit/test_policy_point_exact.py (T1 every class,
  T1c shipped Shift arithmetic incl. float-edge + zero-density rows, M1/M2/M2-piecewise/M3/M8/
  M12/M13, T4 saturated classifier = density route to 1e-12 + unit-level folds, T5, refusals),
  tests/e2e/test_policy_fit.py. All green.
- Longitudinal (phase C) implemented: LongitudinalData continuous_treatment= (raw dose,
  continuous_nodes field) and discrete vector nodes (treatment=[["A1a","A1b"],...] -> tuple
  levels); R13 refuses a vector with a continuous component (deviation: no joint density;
  the declared-per-component route of 6.1 is not built - needs an owner row). Plan gains
  mtp_nodes/policy_targets/mtp_assignments/mtp_numerators; carry weights reuse F1's per-arm
  machinery (J columns: levels at a categorical node, randomizer branches at a continuous
  one); fit_mechanism fits a per-node density (fit_mask) or classifier and computes
  numerators (discrete formula from the plan's multinomial, or Equation (3)); numerators
  attached after the mechanism (attach_policy_numerators); continuous node's treatment
  factor is 1 so g_bounds bounds the censoring + categorical factors only; RegimenFit.node_ratio
  stored (6.10); R10 refuses labels/rules/known densities at continuous nodes.
- Longitudinal tests: tests/discrete_law_longitudinal_mtp.py (+ survival/competing functional),
  tests/longitudinal_mtp.py, test_influence_gateaux_longitudinal_mtp.py (T2 for every plan x
  {continuous density, continuous classifier, categorical numeric}, vector node, Scale on
  doubling bins), test_longitudinal_mtp_targeting.py (T5b, T6, T15, T16 at 1 and 5 folds,
  M4/M5/M6/M7/M9/M10/M11), test_longitudinal_mtp_compositions.py (T7 survival + competing +
  censoring mutation, T8 weights, T9 clusters, T10 replay, C5 diagnostics, T12 refusals).
  All green. Witness thresholds: plan means differ from natural by >0.01, from statics by
  >0.005 (plan said 0.01; the best quarter-grid Q found gives 0.0053), pairwise >0.002.
- S2 (longitudinal-mtp) harness drafted: tests/studies/longitudinal_mtp_common.py (continuous
  truncated-normal law, quadrature truth checked by doubling the order; categorical law on
  0..5 for lmtp Examples 2.1/2.3; binary law for RiskRatioTilt), canonical_longitudinal_mtp.py
  (4 scenarios: mtp_continuous, mtp_continuous_crossfit, mtp_categorical, rr_tilt; samples
  carry shift__/ratio__ columns = the same ratio array to both sides), lmtp_mtp_adapter.R
  (thin layer over F1's lmtp_policy_adapter.R, neither shared adapter edited),
  longitudinal_mtp_runner.R.  Seeds 20261041 / 2026104101 (to verify unused).
- PAIRING SMOKE (`_x12_s2_pair_smoke.py 2`, 2 replicates n=2000, image
  cleverly-lmtp-crossfit:1.5.4, 1 R core): one-fold max |diff| continuous 1.2e-10,
  categorical 5.8e-10, rr_tilt 9.1e-13 (gate 1e-6); SE diffs <= 2.5e-12; crossfit max |diff|
  5.9e-4 (construction difference, declared reporting).  Timing: Python ~4.7 s/replicate
  (all 4 scenarios), R ~14 s/replicate single core.

## 2026-10-03 status: STOPPED (blocked), commits f8659148 + 22cb0468 on agent/beta-x12 (not pushed)

Blocker: the machine ran out of memory (OpenBLAS allocation failures, MemoryError in pytest).
Cause, in part: my n=100k binning probe (320 bins) reached ~81 GB paged and an S1 n=100k
probe ~21 GB. Both background tasks were stopped with TaskStop (bj49nnb5m, b5cag2g8f); I could
not confirm the python children exited (process inspection/kill was denied by the auto-mode
classifier as interfering with workloads). Check for orphaned python PIDs 31920 and 27384
(started 17:24 / 17:36) before resuming. Further compute was denied; nothing heavy may run
alongside X8 until memory is free. Note: the pooled-hazard design is n*bins*(bins-1)*8 bytes
(1.9 GiB at n=20k, 160 bins); large-n limit probes need n <= 8k or a streamed design.

Done (committed): all code, rename, exact-law/mutation tests (unit/e2e listed above), S1/S2
modules, R runners, regenerate scripts, registry/descriptions entries.
S1 pairing smoke (2 reps): initial estimates match lmtp to 5e-15; targeted rows differ <= 3.4e-4
(point fluctuations differ by construction, read under Margins(), plan 6.8). Python 4.5 s/rep,
R 7 s/rep. Runner adds SL.glm.quadratic (QuadraticOutcome's design) for lmtp.
S1 change: the declared policy is now "halve below 3" (a <= 3 -> (a + 3)/2); "halve above 3" had
a -0.006 effect, and the inverse-dropped control's limit is exactly 0 under the joint
fluctuation with a constant outcome (r_dropped(d(a)) = r_dropped(a)), so separation was ~1 SE.

Remaining, in order:
1. S1: recompute TRUTH and EFFICIENCY_SD for "halve below 3" (contrast_sd), pin them; limits at
   n=8k for density_correct (declared/dropped inverse), both_wrong; write
   tests/unit/test_policy_point_mtp_design.py (bounds recomputed, runner policy vector, seeds,
   declared_cells == PROPERTY_CELLS, limits); S1 property smoke at budget 2 passed code paths.
2. S2: resolve binned-oracle bias of the declared-inverse arm (separation 0.634 at n=100k, 80
   bins; 320 bins is infeasible in memory). Options: compare bins at n<=8k, or move the declared
   inverse cell to a finer-but-cheaper law; then fill CONTROL_LIMITS (both_wrong 4.811,
   inverse_dropped 1.709) in tests/unit/test_longitudinal_mtp_design.py.
3. Triage fast-suite fallout (subset2 log): likely mine: test_assessment_contract thin-ESS,
   test_bounds tighter-bound, test_causal_study no-interference, test_registry x3 and
   test_simulated_confounding_attributable (rr_tilt targets need oracle/alias/manifest/
   surface rows). Pre-existing (unrun X24/X25/X27/F1 studies): canonical-stratified-drtmle,
   clustered-*, red-cell ledger, runner parity. Rename-pending: interventions.ipynb, rm18.
4. ruff + mypy; docs phase F (user guide, longitudinal-tmle, point-treatment-tmle,
   scope-and-refusals, architecture-invariants, references, interventions API/object-index,
   evidence rows), prose ledger, nox -s docs.
5. Deferred per brief: roadmap edits after F1 lands; push; run S1 then S2; then regenerate
   shift-policies, RM18 reading, notebook; method-evidence pages; full fast suite.

## 2026-10-03 resumed (orchestrator: memory fine; items 1, 3, 4; item 2 deferred)

Item 1 (S1) done:
- Declared policy "halve below 3"; truth ate = 0.014862, bound sd 0.236715 (pinned).
- Controls (standardized bias at n=2000 scale): both_wrong 2.959 (8 draws x 8k, MC 0.26);
  inverse_dropped exactly 0 estimate -> 2.808 (structural: r_dropped(d(a)) = r_dropped(a)).
- Positives (40 draws x 8k, density_correct, 160 bins): x1.25 0.076 (MC 0.095), piecewise
  -0.077 (0.077), halve 0.024 (0.075). All < 0.25. Logs: _x12_s1_limits.log, _x12_s1_positives.log.
- tests/unit/test_policy_point_mtp_design.py (11 tests, ~55 s for the budget-2 property run).
- Failure probe (20 draws/fit set) -> _x12_s1_probe.log (FAILURE_PROBE records 0s; confirm).

Item 3 (triage) fixed, all X12's own:
- capped_fraction had been dropped from PolicySupport; assessment read it with getattr default
  0.0, so a capped Shift/Scale silently reported 0% capped. Restored as PolicySet.capped /
  PolicySupport.capped_fraction (None on categorical); assessment skips None. Witness test in
  tests/e2e/test_policy_fit.py.
- rr_tilt: EstimandName alias; oracle branch in tests/discrete_law.py + new
  tests/unit/test_influence_gateaux_rr_tilt.py (with a frozen-g mutation witness); evidence.md
  rows; test_bounds binary-only groups now include mtp; causal-study wording "assigned dose";
  simulated_confounding refuses an rr_tilt fit by a named fit-wide rule (risk_ratio_tilt).
- Not X12's: canonical-stratified-drtmle, clustered-*, red-cell ledger, runner parity (other
  branches' unrun studies); interventions.ipynb + rm18 need the deferred regeneration.

### Item 2 deferred: exact S2 probe plan (run only when the orchestrator frees the machine)
Memory model: the pooled hazard design is about n * (bins/2) * (bins - 1) * 8 bytes per node,
with ~3x peak for copies. 80 bins at n=100k: ~2.5 GB/node, ~8-10 GB peak (ran). 320 bins at
n=100k: ~40 GB/node (observed 81 GB paged) -> never again.
The 0.634 at n=100k is one draw; its noise on the n=2000 scale is ~0.14, so the bias is real.
Plan (single process, OPENBLAS_NUM_THREADS=1):
1. 40 draws at n=8,000 of the declared-inverse arm ("up then history", mechanism_correct) and of
   "up", at DENSITY_BINS=80. Peak ~1.5 GB. ~20 min.
2. Same at DENSITY_BINS=160. ~0.8 GB/node, peak ~3 GB. ~40 min.
3. Rule (declared before any run): take the smallest bin count whose |mean standardized bias|
   + MC SE < 0.25 on every positive mechanism-correct arm. Then re-run the S2 pairing smoke
   (1e-6 gate at one fold), the timing, and the 20-draw failure probe at that bin count, and
   fill CONTROL_LIMITS (both_wrong, inverse_dropped) in test_longitudinal_mtp_design.py from
   8-draw means at n=8k instead of one 100k draw.
4. If 160 bins also fails: keep 160 and move the declared-inverse positive arm to the outcome-
   correct configuration is NOT allowed (it would hide the inverse); instead report the cell as
   reporting-only with an owner row, declared before the run.

## 2026-10-03 end of resumed session: commits 2e1bbf32, 4b8258c0, 4b3c5a77 (not pushed)
- S1 failure probe: 0 failures in every fit set (440 s). S1 registered in the registry and descriptions.
  Its artifact tests fail like every other unrun study until the run.
- S2 bound test now checks the deterministic 400k computation (~2 min in the fast tier).
- Docs: point-treatment-tmle, longitudinal-tmle (new section "Modified treatment policies at a
  node"), scope-and-refusals, estimands user guide, API pages, architecture invariants,
  references (lmtp ipsi entry). Prose ledger: 0 undecided. Sphinx -W build: clean. ruff and mypy: clean.
- Targeted subset (-n 2, 5,803 tests): the only failures are unrun studies (longitudinal-mtp,
  policy-point-mtp and other branches' studies), shift-policies and interventions.ipynb (both
  pending regeneration), and S2 CONTROL_LIMITS (item 2).
Remaining: item 2 (S2 probe plan above, then CONTROL_LIMITS); roadmap edits after F1 lands; push;
run S1, then S2; regenerate shift-policies, the RM18 reading and the notebook; method-evidence pages; full fast suite.

## 2026-10-06: merged F1 (6f5342bf) and origin/main d7727727; item 2 done; ready for impl review
- S2 bins: 80 -> mechanism-only bias 0.54/0.60; 160 -> 0.21/0.24; 320 (mechanism_correct only,
  MECHANISM_ONLY_BINS) -> 0.110/0.127 +- 0.053 (200 draws x 4k). both_correct@80 0.112.
  Logs _x12_s2_bp80.log, _x12_s2_bp160.log, _x12_s2_bp320.log. CONTROL_LIMITS both_wrong 4.899,
  inverse_dropped 2.103. Failure probe (320-bin cells) 0 failures (_x12_s2_probe.log).
- Memory at study time: a mechanism-only fit at n=2000 and 320 bins is ~0.8 GB per node design
  (~2.5 GB peak); cap workers so peak stays under RAM. Three fit sets use it (DR mechanism_correct,
  targeting_necessity, inverse_necessity; 1,000 reps each at n=2000).
- Power cells sized on the exact law (F1 rule): S1 0.942, S2 1.0, pass prob >= 0.99 (3f870627).
- Full suite after merge (-n 4): only unrun-study artifacts (S1, S2), shift-policies/RM18/notebook
  regeneration, the method-evidence grid rows for S1/S2, and the red-cell ledger reading them.
Remaining after impl review: roadmap edits (F1 has landed); push; run S1, then S2; regenerate
shift-policies, RM18 reading, interventions notebook; method-evidence pages + grid rows; full suite.

## 2026-10-06: implementation review remediated (X12-impl-review.md, 15 findings)
Commits 7ff25081, d5166f32, af8aa5e7, c656c3b1, c89e6e4c (on top of 62300372 + origin/main merge).
- F1 Piecewise uncovered doses = identity piece in ratio (as assign); witness + M14 mutation.
- F2 tilts asymmetric: arm law 0.25/3, point 0.25/4, survival plan 0.25, S2 rr_tilt 0.25 x4 copies
  (allocation follows weights); swap mutations M16/T7b fail. S2 pairing smoke at 4 copies:
  rr_tilt 2.0e-11, continuous 1.2e-10, categorical 5.8e-10 (gate 1e-6); crossfit 5.9e-4 (reporting).
- F3 memory cap in code: tests.parallel.memory_capped_workers; S2 320-bin fit sets run in their own
  pool at 3 GiB/worker x 0.75 of free RAM.
- F4 320-bin disclosure in docs + cell descriptions; bin-count/first-order-bias paragraph + table.
- F5 classifier cells now correctly specified (OracleLogOdds on true log ratio).
- F6 R4 now checks declared derivative vs central difference of the map (DataError, like R4's
  inverse check). F7 closed="right" witnesses (point continuous Piecewise + Piece, point
  categorical) + M15 mutation. F8 X31 owner row (renamed from X29, which is reserved); continuous-vector refusal is CapabilityError.
- F9 typed requests refuse RiskRatioTilt at construction. F10 "observed doses" wording.
- F11 roadmap edits done (X12 removed, X19(b) removed, RM18 row ate_policy, mtp-crossfit-construction
  owner, X22 node_ratio note). Relabel assertion + T14: tests/canonical/replay_committed.py.
  T14: every longitudinal study + shift-policies replays within 1.7e-15 of committed rows;
  origin/main vs branch bit-identical (platform ULPs) -> relabel check uses --rtol 1e-12.
- F12 pass probabilities at n=2000 (300 draws): all positive cells mean |bias| <= 0.045 SD, P>0.98.
- F13 Definition-1 simulation cross-checks the S2 quadrature truths. F14 classifier support
  report gives None + "not measured". F15 names/STE fixed.

### Run plan (ready for study runs)
1. Push agent/beta-x12 (run guard).
2. S1: `python -m tests.canonical.policy_point_mtp.regenerate` (default --jobs; 160-bin fits are
   ~0.8 GB each). Python ~4.5 s/rep primary, R ~7 s/rep.
3. S2: `python -m tests.canonical.longitudinal_mtp.regenerate --jobs 16`; the three 320-bin fit sets
   cap themselves by free RAM (3 GiB/worker). Do not run beside another heavy job.
4. Then regenerate shift-policies (`python -m tests.canonical.lmtp_shift.regenerate`), and check:
   `python -m tests.canonical.replay_committed relabel --study shift-policies --ref origin/main
   --rtol 1e-12` (exit 0 required); then the RM18 CD reading
   (tests/diagnostics/rm18_comparator_density/run.py); then re-execute
   docs/examples/interventions.ipynb (verify outputs changed).
5. Method-evidence pages for S1/S2 + validation-grid rows; red-cell ledger; final full suite.

## 2026-10-07 S2 run note
S2 started 00:28 (detached PID 40360 -> 35776). Primary + R done by 01:15. Property phase: light
pools ran with workers until ~04:30; since then one busy process (~1 core, 3.6-5 GB), i.e. the
320-bin fit sets run serially: memory_capped_workers was evaluated at the start of the property
phase, when free RAM was low (Docker/WSL still held the R phase's memory), so the cap was 1.
Estimate: 3,000 heavy fits x ~8 s = ~6.7 h serial, ~2 h done -> ~4.5 h left. A restart would redo
the ~3.3 h light phase (no property cache), so it would not finish sooner: let it finish.
Fix after the run (results-neutral): evaluate the cap just before the heavy pool, not at the
start of the phase.

## 2026-10-07 S2 run 1 result (artifacts saved in _x12_s2_run1_artifacts/, NOT committed)
Primary: 44/44 truth, 22/22 paired pass. Properties: 33/40; red:
- interval_calibration correctly_specified: up (SE 1.073 [1.033,1.119]), msm_mtp (1.063
  [1.022,1.108]), randomized_mtp, categorical_mtp: efficiency legs fail (empirical/bound
  1.04-1.16, reported/bound 1.09-1.17).
- crossfit_overfitting cross_fitted_mtp_ltmle (SE 1.196, CI up 1.218 > 1.2 sanity),
  in_sample_control (SE 0.745, CI up 0.759 > 0.75 ceiling).
- root_n_and_efficiency up__n_500 (control rung; coverage CI low 0.8988 < 0.90).
Diagnosis probes:
- categorical, saturated learners: empirical/bound 1.066 at n=2000 -> 1.024 at n=8000;
  reported 1.119 -> 1.031. Converges: finite-sample (sparse 6-level cells at n=2000).
- continuous 'up' (80 oracle bins): empirical/bound 1.12 and reported/bound 1.25 at n=8000
  (worse than at 2000). NOT finite-sample. Row-wise at n=20000: sd(IC)=0.530 vs sd(EIF)=0.403;
  the binned oracle node ratio has sd 0.67 vs true 0.55 and max |error| 6 to 6.9 in the tail
  bins (quantile edges -> wide tail bins). Cause: binned-density ratio error in the tails
  inflates the influence-curve variance and the estimator's spread. Coverage stays 0.956
  (conservative), bias passes.
Decision needed (not a declared finite-sample route): publish these red under reporting with an
owner row "binned-density tail error" (structural limit of the density route at a fixed bin
count), or change the design (e.g. more bins / equal-width edges) and re-run, which the
declared rule forbids after a verdict. Stopped for the orchestrator.
- S1 regeneration with --cache (for the manifest module list and the constant-spread fix) gave
  primary artifacts that differ from run 1 by ~1e-16: the harness reads its cached CSV without
  float_precision="round_trip". Re-running S1 fresh (no cache) so the committed artifacts are a
  clean run. Harness defect to report: tests/canonical/regenerate.py cache reads lose 1 ULP.

## 2026-10-07 rule change + binned-density fix (user decision)
- Commits: 6e5757e4 (new red-cell rule in method-benchmarking + roadmap), ebe8e62e (default
  density_bins=None -> max(20, ceil(2 n^(1/3))), Scott 1979; witness + fixed-20 mutation),
  1b409b1c (fresh declarations of S1/S2: oracle_bins(n)=ceil(320 (n/2000)^(2/3)), index-only
  oracle design, per-size memory-capped pools; pre-run numbers re-measured), 24d960b7 (S1
  re-registered reporting after its fresh run: halve calibration SE 1.0429, same as at 160 bins,
  no defect -> owner mtp-point-calibration).
- No registered study used the default density_bins (shift-policies, RM18 and both MTP studies
  pass explicit counts), so the default change moves no committed artifact; shift-policies
  regenerates only for the rename (relabel check).
- Superseded S2 repeat (run-1 route) was stopped before completion; nothing from it is used.
- Now: S2 fresh run (PID 30040, 12:22), then the S1 repeat, shift-policies + relabel check, RM18,
  pages, suite, prose, docs.
- S2 fresh run done: 44/44 truth, 22/22 paired, 37/40 properties; reds = categorical calibration
  (finite-sample, efficiency 1.066 -> 1.024 from n 2000 to 8000) and the crossfit tree pair (in-sample
  control SE 0.741, CI to 0.754 vs ceiling 0.75); reporting, owner mtp-longitudinal-limits. Repeat
  byte-identical. S1: 14/14, 7/7, 26/27 (halve calibration SE 1.0429), owner mtp-point-calibration;
  repeat byte-identical. Committed + pushed 7fb6aa17.
- 15:13 shift-policies regeneration launched (PID 29120); then relabel check, RM18, notebook, suite.
- 2026-10-07 evening: shift-policies regenerated (no verdict moved; relabel check passes after
  harness fix: column-scaled rtol, missing text equal, label-seeded bootstrap columns reported);
  RM18 CD rerun (fixed study.policies() slip in run.py): reading unchanged, bound 0.064762;
  notebook --check ok; full suite 16706 passed; ruff/mypy/prose/nox docs ok; pushed 56e57960.
  X12-pr-body.md final.
- 2026-10-07 post-run review: H1 LF re-checkout + 2 provenance rows (2e859d40); (e) inf hole
  (3d01e1e3); (a) memory guard + default-growth tests (53111b51, 4ff25f55); (c) halve excursion
  diagnostic (9444205a); H2 reading corrected (2cb86279); suite 16,720 passed; pushed 9c11bade.
  (b) BLOCKED: a tree-learned dose hazard gives infinite cross-fitted ratios (SE 1e17-1e21,
  NaN at full depth), and the in-sample control SE is 0.0211 with any hazard (zero residuals),
  so learning g cannot make the control discriminate. Probe log: _x12_overfit_probe.log.
- PR #269 merged (30fa501e). Follow-up branch agent/beta-x12-s2 from origin/main.
- S2 pair redesign: screen (tree noise 1/5/10, n 250/500, 1-NN scaled/raw, step 0.75/1, ET50) ->
  extra-trees ensemble (n_estimators=50, leaf 1, no bootstrap) in both arms. Committed probe 400
  draws: control 0.681, gain 0.335 (se 0.024), cross-fit 1.204 (edge of 1.2 band). Declaration
  64076439 pushed. WAITING for orchestrator before the S2 re-run (X13 runs first).
- After the run: remove the S2 runner line-ending row from provenance-revisions.md (manifest is
  re-recorded), update CLAIMS/roadmap/page/reading test, write X12-s2-pr-body.md.
- 2026-10-08 S2 run 3 (PID 37480, HEAD 64076439): 44/44, 22/22, 39/40. Pair passes (control
  0.675, cross-fit 1.166, gain 0.316-0.341). Categorical cell red as in run 2 (byte-identical):
  diagnostic tests/diagnostics/longitudinal_mtp_categorical_efficiency: reported/bound 1.103 ->
  1.023 (in sample), 1.389 -> 1.048 (5 folds), n 2000 -> 8000 => finite-sample, reporting.
  Merged origin/main (red-cells.md regenerated), pushed 05262c9b. X12-s2-pr-body.md written.
- 2026-10-08 PR #275 review items M1-M3, L1 applied (28b609d0): pass-probability note, checks.py/
  checks.jsonl (hazard rerun reproduces), screen.py trimmed, large_n.py/.log committed, node-1
  misspecification + NPMLE, bias 0.89 SD. CI 9/9 green. Merged: 934fe866.
