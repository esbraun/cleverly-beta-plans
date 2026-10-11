# F4 progress (implementation agent)

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f4, branch agent/beta-f4, base 6a55f038.
Phase: pre-merge (RM36, X20, X18 not merged). Deferred: merge origin/main, roadmap edits, full study run, final full suite.

## Log
- [ ] Baseline: test_drtmle_missing.py on unmodified tree
- [ ] K=2 float.hex pin literals captured (pre-edit)
- [ ] Local-only == replay vs drtmle_mar artifact
- [x] Baseline (6a55f038, unmodified): tests/unit/test_drtmle_missing.py 50 passed.
- [x] K=2 pin literals (pre-edit; script plans/_f4_pin.py), replicates 0,1 of mar-drtmle; all == artifact (round_trip):
  - r0 ey0 psi 0x1.88ecb051dbd27p-2 se 0x1.8b54c269b0d42p-6; ey1 psi 0x1.367af956d4375p-1 se 0x1.5c36bc5bf2ef8p-6; ate psi 0x1.c81284b799386p-3 se 0x1.07e4b60970f56p-5
  - r1 ey0 psi 0x1.8c1ebd1b6edf5p-2 se 0x1.9c5d663f4036dp-6; ey1 psi 0x1.292fbdf055c89p-1 se 0x1.70e97909d3830p-6; ate psi 0x1.8c817d8a7963ap-3 se 0x1.167d4ccec0768p-5
  - fit time ~2.0 s per replicate at n=2000.
- [x] Code (commit a90c4e9c): drtmle.py refusal deleted, _known_treatment_probabilities (n,K)/K-mapping/(n,) refusal before stack; reduced.py + targeting.py guards deleted; targeting armwise treatment helper (_solve_missing_treatment_mechanism / _missing_treatment_score), covariate K branch, off-simplex comment; influence.py K branch; docstrings.
- [x] Post-edit local replay: mar-drtmle replicates 0 and 1 == artifact (estimate, std_error), exact.
- [x] Tests: tests/discrete_law_mar_multi.py; tests/unit/test_drtmle_missing_multi_arm.py (W1-W12, 71 tests, ~29 s serial); K=2 literal+structural pin in test_drtmle_missing.py; refusals parametrized over K; refusals-before-fit rows; capability kinds drtmle+missing and drtmle+missing+multi_arm (M0-M10: no membership change, table confirmed).
- Plan deviations (recorded):
  - W5/W5b/W7 run on a LIVE finite-sample fit, not the exact frame. On the exact frame, every W-measurable covariate solves the treatment (resp. observation, outcome) equation when that nuisance is the oracle, so mutations there are blind by construction.
  - W5b (response swap): the closing re-evaluation uses the unmutated armwise score, so the identity holds; the mutation shows as unsolved D*_A rows (correction_failures) on >= 2 arms. Test asserts that.
  - W6 (sign): a sign flip of the solver covariate is result-neutral at K>=3 (one tilt solves the same equation with -h); the identity check sees it only through the stored residual, so the sign that matters is the curve's. W6 negates arm code 0's D_A in the reported curve; the correction check cannot see it (solved mean 0), the W9 independent reference does (gap > 1e-2 on that arm, < 1e-5 on others).
  - W9 runs on a random n=600 sample (seed 11) of the exact law, not the exact frame (exact frame zeroes the tilts). Observation drift for W9 is midpoint (PI+WRONG_PI)/2: at WRONG_PI and n=400-600 one arm's alternation does not settle in either implementation. Measured gap 3e-9 psi, 2.3e-6 curve; pinned 1e-7 / 1e-5.
  - Covariance rule is the sample covariance (ddof=1): cov = centred'centred/(n(n-1)).
  - Inference status pinned in the new module (TestW10 ... status), not in test_inference_status_registry.py, which tests the status table, not fits.
  - Exact-law fits use max_outer=40 (fast tier); loop runs to the cap as in the binary path.
- [x] Docs edited (uncommitted at time of writing): supported-estimands (delta= row + shape table), theorem.md (route table, "More than two arms" contract section, scope sentence), dr-tmle/index.md row, scope-and-refusals (deleted the "more than two arms" refusal row, added supported row, fixed paragraph), evidence.md (K-arm instrument table; study named without link until the page exists), references.md (Díaz locators + drtmle composite construction R/fluctuate.R:98, R/estimate.R:1117-1126; verified against plans/_x18_*.R: the composite is `A == a & DeltaA == 1 & DeltaY == 1`). prose: 0 undecided.
- [x] Study harness written: tests/studies/canonical_multi_arm_mar_drtmle.py (record; NOT yet in registry.py), tests/studies/multi_arm_mar_drtmle_properties.py (all families except simultaneous_coverage, which waits on RM36's tests/studies/evidence/simultaneous.py), tests/canonical/drtmle_mar_multi_arm/{run_study.R, regenerate.py (declared-run form), README.md, __init__.py}, descriptions.py entries (implementations, scenario, randomized_sharp_null / randomized_alternative cells, both_wrong ARM_CELLS override). Cell names use the arm-label prefix convention: l3_ate_low__both_correct, etc.
- [x] Smoke (primary, R included): `--replicates 8 --skip-properties --allow-failures --jobs 1 --reference-jobs 1` to C:/Users/erics/f4-scratch/smoke1 — R drtmle 1.1.2 runs at three arms with DeltaY (no fallback needed); paired differences ~1e-4; 1m52 wall incl. docker.
- [x] Cost (single thread): n=500 1.8 s, n=2000 2.2 s (2.5-2.9 s under drift), n=8000 3.5 s per fit. Budget estimate ~9.5 CPU-h for the property study + primary (plan: ~16).
- [!] Both-wrong control power: with L3 wrong_tables (mu -> 1-mu, WRONG_PI_THREE), the near-exact large-sample limit (rounded L3 realization, N=100k) gives bias ate_low +0.0026, ate_mid -0.0049. At n=2000, R=800 the 99% half-width is ~0.0032 and the standardized-bias margin is ~0.009, so the both-wrong control cannot discriminate with these tables. Correction-necessity smoke: closed score ~1e-13, initial 0.016-0.040 (control well powered).
- [x] Both-wrong design decision (pre-declaration, no verdict seen): all drift cells use the coarsened tables mu=0.5, pi=0.6 (binary mar-drtmle precedent), not L3 wrong_tables. Rounded-L3 limits at N=100k: both-wrong +0.0166 (ate_low), -0.0260 (ate_mid); outcome-only +0.00000/-0.00002; observation-only +0.00000/-0.00001; L3 wrong_tables both-wrong only +0.0026/-0.0049 (control could not discriminate). Floors declared at half: l3_ate_low 0.008, l3_ate_mid 0.013.
- [x] docs commit 09ef2878 (sphinx -W build succeeded locally; prose 0 undecided).

## Remaining steps (ready for merge/study)

1. After RM36, X20 and X18 merge: `git fetch && git merge origin/main` in the worktree; re-check `cleverly.__file__`. Expect conflicts in `src/cleverly/estimators/drtmle.py` (`_check_drtmle` block: X18 rewrites texts; keep X18's observational message, keep the deleted n_arms refusal deleted), `docs/technical-reference/scope-and-refusals.md` (X18 relabels the row this branch deletes: delete it), `dr-tmle/supported-estimands.md`, and the `docs/references.md` drtmle entry. Re-run tests/unit/test_drtmle_missing.py, test_drtmle_missing_multi_arm.py, test_refusals_before_the_nuisance_fit.py (the observational K=3 row pins X18's message text).
2. Re-verify post-merge: `rr`/`or` in MEAN_GROUP_ESTIMANDS; W10 band test reads log-scale rr/or after X20's delta.py; `grep -rn "#f4-" tests docs src`.
3. RM36 band cells: add `simultaneous_coverage` family (`arms__simultaneous_band`, `arms__pointwise_joint_control`) to `tests/studies/multi_arm_mar_drtmle_properties.py` using RM36's `tests/studies/evidence/simultaneous.py` (`joint_coverage_rows`, `declared_cells()`), on the calibration fits (switch those fits to `request=REQUEST, simultaneous=True`; calibration rows unchanged). Add the cells to STUDY.property_cells and the module list (`tests/studies/evidence/simultaneous.py`); commit RM36's design numbers (p0 = 0.822 from `laws.pointwise_joint_coverage(LAW)`, oracle band critical value, control power) in RM36's design test. Descriptions for the two cells. This is part of the declaration and must land before the run.
4. Register the study: add `CANONICAL_MULTI_ARM_MAR_DRTMLE` to `tests/studies/evidence/registry.py`; run `tests/unit/test_study_provenance.py` (module list completeness) and add a provenance row only if needed.
5. Registration commit: restore the R runner from plans/_f4_run_study.R (sha256 89c81c4fec0fce92c0c54b3575d75fe455c394cc370d489b39bf78bf9fa05c74; LF) to tests/canonical/drtmle_mar_multi_arm/run_study.R, plus the registry entry and band cells (study modules, regenerate.py, README, descriptions were committed in afb18154). NOTE: `tests/unit/test_canonical_runner_parity.py::test_every_file_a_runner_sources_is_hashed_by_its_own_manifest[drtmle_mar_multi_arm]` fails until the manifest exists; that is expected between the declaration commit and the artifact commit. Push the branch (declared run requires HEAD == upstream).
6. Declared full run, nothing else on the machine, every thread variable = 1: `python -m tests.canonical.drtmle_mar_multi_arm.regenerate --output <scratch outside repo> --jobs 16` (about 10 CPU-h, ~40-60 min wall at 16 cores; R comparator via docker image cleverly-drtmle-reference:538a3a2). Artifacts copied in as LF.
7. Apply the red-cell policy (record docstring / plan 3.5) to any red cell before the merge; report red cells to the orchestrator.
8. Write `docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md` (generated blocks from the artifacts; boundary paragraph with the page-25 locator; the sentence that this study alone measures the K-arm band; Limits; Reproduction), add it to `method-evidence/index.md` toctree, add the `validation-grid.md` row, and link it from `evidence.md` (the table row currently names `multi-arm-mar-drtmle` without a link). Update `technical-reference/index.md` if it lists DR-TMLE scope.
9. `natural-extension-verdicts.md` (X18 page): set part (d)'s owning-row column to shipped.
10. Roadmap (on the merged version): delete the F4 main-grid row and the `### F4` section; X23 dependency -> "none; reuse the shipped multi-arm missing path and the F4 study helpers"; fix links and `#f4-` anchors.
11. Checks: `ruff format .`, `ruff check .`, mypy; `pytest -q -n auto --dist loadgroup` (full fast suite); `python -m tests.prose` + `--update`; `nox -s docs`; local-only K=2 replay (`python plans/_f4_pin.py` with PYTHONPATH=<worktree>: every artifact_*_eq must be True).

## Commits on agent/beta-f4 (not pushed)
- a90c4e9c Add multi-arm missing-outcome DR-TMLE (code + tests)
- 09ef2878 Document multi-arm missing-outcome DR-TMLE (docs)
- afb18154 Declare the multi-arm missing-outcome DR-TMLE study (record, properties, regenerate.py, README, descriptions; R runner held in plans/_f4_run_study.R)
- Property pipeline smoke (3 reps per cell, requested=3): summary publishes exactly the declared 20 cells; no verdict read.
- [x] test_method_evidence (-n 3): 2141 passed, 171 skipped in 1079.02s (0:17:59); test_study_provenance + test_multi_arm_studies: 57 passed.

## Implementation review remediation (F4-impl-review.md)
- [x] F3 W6 docstring corrected; F4 binding-bound K=3 witness (g_bounds=(0.30,0.99)) + "curve ignores g_bounds" mutation (caught at binding bound, invisible at non-binding: both pinned); F5 @ARMS on 4 more refusal tests (+missing-treatment control); F10 simplex=False for the K>=3 state in _missing_outcome_state only (shared _propensity_from untouched; complete-data paths call it). Commit 6c49f0b4. 204 passed (-n 4); sweep -k drtmle 44 passed; K=2 replay still == artifact.
- [x] F7 binding gate per contrast + n=2000 measurement (+0.0193/-0.0212, review probe) recorded in properties module; floors kept. F9 evidence.md "cannot see" adds the estimated-mechanism route. F11 rewrap. Commit b11f3a15. prose 0 undecided; sphinx -W ok.
- [ ] F8 (waits on RM36 PR #257): band cells on RM36 helper + switch calibration fits to simultaneous=True; RM36 design numbers; registry entry; simultaneous.py in module list; R runner in tree; ONE declaration commit before any run; then test_study_provenance (and runner parity red until manifest). Also fix two over-claims at that commit: evidence.md row "simultaneous band" (true once cells land) and the record docstring "Declared before any verdict".
- [ ] F9 page part: the new method-evidence page's Limits gets one line: study fits use known probabilities; randomized=True with estimated categorical g is unit-tested only (W9, W11, study-route test).
- [ ] F11: theorem.md "evidence" row links the study page once it exists; re-check scope-and-refusals rows after X18.

## F8 done (after RM36 merge)
- [x] Merged origin/main (RM36, f98e934e) as fe8fd1b1: clean, no conflicts.
- [x] Declaration commit 68739d13: band cells arms__simultaneous_band / arms__pointwise_joint_control (joint_coverage_rows on the calibration fits, now simultaneous=True with all 9 names); design numbers p0 0.8223, c 2.508, power 1.0 @ 2400 as an EXACT cell in test_simultaneous_cell_design.py (from laws.influence_covariance(L3)); registry entry; simultaneous.py in module list (provenance resolver: nothing unlisted); R runner in tree (sha256 89c81c4f...).
- Tests: provenance + band design + band cells + runner parity, -n 4: 273 passed, 2 failed (both read the missing manifest; expected until the run).

## Remaining steps (updated)
1. Merge X20 and X18 when they land (expect conflicts in `_check_drtmle`, scope-and-refusals, supported-estimands, references drtmle entry). Re-check rr/or group, the K=3 observational refusal text pin, W10 log-scale band after X20, `#f4-` anchors.
2. Push the branch (declared run needs HEAD == upstream and a clean tree).
3. Declared full run, machine otherwise idle, thread vars = 1: `python -m tests.canonical.drtmle_mar_multi_arm.regenerate --output <scratch outside repo> --jobs 16` (~10 CPU-h + R). Apply the red-cell policy.
4. Method-evidence page (Limits incl. the known-probability-only line, F9), index toctree, validation-grid row, evidence.md link, theorem.md evidence-row link (F11); natural-extension-verdicts part (d) -> shipped.
5. Roadmap: delete F4 row and section; X23 dependency; anchors.
6. Full fast suite, prose --update, nox -s docs, local K=2 replay.
- [x] Sibling check (F20 review): declared_cells() added; pre-run test tests/unit/test_drtmle_missing_multi_arm_study.py (published == declared pairs, roles, truths to 1e-12; registered cells covered; no law/seed reuse) — 3 passed (-n 2, ~27 s). The study's own K=3 band is measured by its arms__ cells; it is not one of RM36's SHAPES and need not be (default_bands docstring updated). Now that declared_cells exists, test_method_evidence's truth-binding test also reads this study (red until artifacts, like the other manifest checks).

## After X20/X18 merge
- [x] 4c6ac359 merge origin/main 76684485: conflicts resolved (drtmle.py two-arm refusal stays deleted, X18 observational text kept; refusals row keeps K=3 observational pin; X18 "not written yet" rows for >=3 arms dropped in scope-and-refusals and supported-estimands; references both paragraphs kept). 338 passed (-n 4).
- [x] 5a2e400e roadmap: F4 row 1.1 + section deleted, X23 dependency fixed; verdict page part (d) shipped -> theorem.md#more-than-two-arms. No #f4- anchors remain. prose 0 undecided.
- [ ] BLOCKED: declared run refuses unless HEAD == pushed upstream (tests/diagnostics/rm18_shared.refusals, rule R6); branch upstream is origin/main and pushing is not authorized. Needs: `git push -u origin agent/beta-f4` (then upstream = origin/agent/beta-f4), then `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python -m tests.canonical.drtmle_mar_multi_arm.regenerate --output <scratch> --jobs 16`.
- [ ] After the run: red-cell policy; method-evidence page + toctree + grid row + evidence.md/theorem.md links + Limits line (F9); full fast suite -n auto; nox -s docs; K=2 replay.

## Declared run and close-out (after branch push)
- [x] Declared run (HEAD == origin/agent/beta-f4 5a2e400e, clean tree, 16 jobs, thread vars 1). Accuracy 18/18; paired 9/9 equivalent; properties 20/22.
- [x] Red: interval_calibration/ate__correctly_specified (SE-ratio low 0.9294 < 0.93) and simultaneous_coverage/arms__simultaneous_band (joint low 0.9196 < 0.92), same 2,400 fits. Diagnosed, no defect: draw-set SD/SE 1.037 vs 0.997 (n_2000) and 0.989 (both_correct); simultaneous toggle changes nothing; band c 2.500 vs oracle 2.508; oracle coverage 0.9342 vs package 0.9337. Owner F4-calibration-draws (roadmap + red_cells.py), reading test in test_band_shortfall_reading.py. Nothing re-declared.
- [x] 8b859995: artifacts, page, toctree, grid row, evidence/theorem/index links, ledger. Full fast suite -n auto: 14265 passed, 198 skipped. ruff/mypy clean. prose 0 undecided. nox -s docs OK. K=2 replay == artifact (6/6). Pushed to origin/agent/beta-f4.
