# X25 post-run review (commits 24cc6ffd..0dcffe6b)

Scope: e3248a85 (merge X24 floor 20), 7cf13c12 (route to reporting), 84bd92c3 (publish both
studies, pages, grid, ledger, provenance rows), 0dcffe6b (merge origin/main 12fd6820).
No edits or commits made. pytest NOT run: ~20 busy python workers (another heavy run) were on
the machine. Numeric claims were rebuilt with plain pandas from committed rows instead.

## Verdict

Sound run and sound diagnosis. One real gap (roadmap owner row), one owner recommendation,
three low-severity items. Nothing requires a regeneration.

## 1. Git order: OK

- Route declared before any run in 9ebfadeb (2026-10-03 10:54): "With none found, the record
  switches to `reporting` with owner F28 before one re-run."
- First run log `_x25_studyA.log` ends 22:36:00 with the gated RuntimeError (band 0.9333).
- 7cf13c12 (22:37:43) flips `publication_policy` to `reporting`, adds the F28 claim, and records
  the diagnosis. It changes no margin, budget, law, latent, size or learner (diff checked).
- Re-run `_x25_studyA2.log` finished 22:44:38; both manifests record `cleverly_commit`
  7cf13c12, which `origin/agent/beta-x25` contains. Study B ran after (22:47:55).
- `cleverly_worktree_clean: false` in both manifests is structural: these regenerators are not
  the declared run form, so `regenerate.main` writes artifacts into the study directory before
  the manifest reads `git status` (45 other manifests show the same). Not a defect; note that
  X8 moved its clustered studies to the declared run form and X25 did not.

## 2. Band diagnosis: numbers verified

From `tests/canonical/lmtp_clustered_ltmle/property-replicates.csv.gz` (round_trip):
2,400 rows; package coverage 0.93333; mean critical 2.38677; oracle coverage at 2.409 is
0.93917; 95% quantile of max-t 2.5006; `covered == (estimate <= std_error)` holds on every row.
`BAND_DESIGN = (0.8590, 2.409)` was pinned pre-run in `test_clustered_crossfit_ltmle_design.py`.
Pointwise SE ratios 0.976 to 0.997 come from the primary summary (1,600 fits) and match.
Not on the page: R `lmtp` shows the same pointwise shortfall on the same draws (SE ratio 0.978
to 1.000, coverage 0.939 to 0.946). That is the strongest evidence for "finite-sample, no
defect", and the page should quote it.
Pre-run power was low: `COVERAGE_POWER[2400]` gives pass probability 0.59 at true coverage
0.935. The red was foreseeable; the route was declared for exactly this.
The 200-cluster point-treatment comparison (`clustered__simultaneous_band` 0.9379, CI 0.924
to 0.950) is GREEN in default-simultaneous-bands. "The same finite-sample shortfall" overstates
it; say "also covers below 0.95 at 200 clusters and passes".

## 3. Owner: recommend `band-finite-sample`, not F28 (MEDIUM)

The reading is exactly the `band-finite-sample` reading ("finite-sample, pointwise shortfall
inherited"). I applied the assertions of `test_band_shortfall_reading.py::READINGS` to these rows:
oracle 0.9392 < 0.95, and oracle - package = 0.0058 < 0.95 - oracle = 0.0108. Both pass.
- F28 covers 4 to 39 clusters, unequal sizes, and fold-evaluated few-per-fold limits. At 100
  clusters every cluster-robust pointwise pair passes (SE ratio 0.991 to 0.998). The shortfall
  is the band's, and it is shared with R. F28's closure groups have no natural home for it.
- `band-finite-sample` already has the closure rule that fits ("a re-declared cell ... or a
  small-sample interval correction with its own registered study"). It is also a standing
  record that does not gate beta. That matches the reporting outcome.
- Changing the owner after the run buys no pass, because the verdict, margin and budget stay
  fixed. It deviates from the declared route text, so record the deviation in the study
  docstring (declared F28; moved to band-finite-sample after the diagnosis matched that
  owner's reading).
Changes for the move: `red_cells.py` CLAIMS (move the key); `READINGS["clustered_regimens"] =
("lmtp_clustered_ltmle", lambda: BAND_DESIGN[1], 2.409, 2.387, 0.9333, 0.9392)`, which needs
`_x`-style plumbing because the label suffix is `__simultaneous_band`; the roadmap
band-finite-sample row; the study page; the grid row ("red under `band-finite-sample`");
`longitudinal-tmle.md` (line ~450, "F28 owns that cell"); the red-cells.md generated tables
(regenerate); the PR body; the 7cf13c12 docstring note.
If you keep F28, item 4 is mandatory, and the reading still needs a rebuild test. Every other
band and calibration reading has one (test_band_shortfall_reading.py); this one is quoted
only in prose.

## 4. Roadmap F28 owner row omits the new cell (HIGH if F28 is kept)

`docs/roadmap.md:265` (red-cell owner table, `F28` row) lists only the clustered-unequal-cvtmle
pair and the clustered-few-cluster-tmle cells, with a closure for each group. It does not name
`clustered-cross-fitted-ltmle` `simultaneous_coverage/clustered_regimens__simultaneous_band`,
and it gives no closure condition for it. The prose at line 239 ("the clustered cells of the
unequal-size and few-cluster studies") omits it too. The F28 section (1464+) has no band request
row. red-cells.md now counts 10 F28 cells, and the roadmap describes 9. No fast test catches
this. X25-progress step 2 said "F28 owner text in the red-cell table only if a red row exists".
A red row now exists, and the text was never added.

## 5. Provenance rows: factually right, route is a stretch (LOW)

All five judgements check out. `clustered_crossfit_ltmle.py:48` imports only `IFE_SHA256`,
`IFE_VERSION` from `canonical_clustered_tmle.py`, which imports `tests.conftest` (OracleTreatment)
and `point_study_helpers`. Neither module has import-time side effects (top-level
assignments only). `clustered_crossfit_ltmle_properties.py` reads `REGIMENS`, `REFERENCE` and
`G_BOUNDS` from the survival crossfit module. `G_BOUNDS` comes from the recorded
`canonical_ltmle_crossfit`, so the row's "REGIMENS and REFERENCE" is a slight undercount.
`canonical_ltmle_survival` is reached only for `dynamic_survival_truth`/`horizon_initials`, which
the pair does not call. None of the five sources changed since 7cf13c12.
Caveat: the ledger section exists for gaps "a result-neutral refactor opened". These gaps were
module-list omissions at run time, and X8's two rows set the precedent. Each row says "Remove the
row when you regenerate". Nothing will close them, because `StudyRecord.modules` of both studies
still omits the five modules, so the next regeneration repeats the gap. Recommend adding
`tests/conftest.py`, `tests/studies/point_study_helpers.py` (both studies) and
`tests/studies/canonical_ltmle_survival.py` (Study A) to `modules=`. That edit is
result-neutral, and module hashes are not gated. Better still: import the IFE constants from a
lighter module. The X8 rows also say "The module list omitted it"; the X25 rows do not.

## 6. Re-run disclosure (LOW)

Per X25-progress, the re-run used `--skip-reference`. It reused the R `lmtp` rows that the
failed first run had written, uncommitted, into the study directory, and it refit only the
Python and property phases. The docstring ("the declared run is repeated once with nothing else
changed"), the page, the commit and the PR body ("The re-run ... reproduced the first run") do
not say this. The property cell, the only red, has no R input, so the verdict is unaffected.
State the flag in the docstring and PR body, and give the re-run command.

## 7. Other checks: OK

- LF: every new text artifact is i/lf w/lf; .csv.gz are -text. All 12 artifact sha256 match;
  every recorded module/reference hash matches the working tree.
- X27: grid row at 1.6 and section are byte-identical to 24cc6ffd; no `#x25-` links remain
  in docs/src/tests.
- F22: grid row and section now name only C-TMLE as held, and link longitudinal clusters. OK.
- Floor unification: only `MINIMUM_LONGITUDINAL_INTERVAL_CLUSTERS = 20` remains;
  `MINIMUM_CROSS_FITTED_*` is gone; cross-fitted path passes it (estimator.py:2144).
- F28 section text (floor 20, cross-fitted 4 to 19, J=10 dropped by failure probe) is
  consistent with the study modules.
- PR #265: OPEN, MERGEABLE, head 0dcffe6b, origin/main 12fd6820 is an ancestor. lint,
  typecheck, docs, package and minimal-install passed. tests 3.11/3.12/3.13 were IN_PROGRESS at
  review time (mergeStateStatus BLOCKED pending them).
- Linux float pins: the X25 unit-test diff vs main has no float.hex or exact literal pins.
  Approx checks compare computed against computed (rel 1e-10/1e-12), or literals at loose
  tolerance (BAND_DESIGN abs 2e-3, COVERAGE_POWER abs 1e-4). Low risk; confirm when CI tests
  finish.
