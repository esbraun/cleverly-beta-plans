# X23 post-run review (commits 73f4d851..8f563f6d)

Scope: merge ff71075e (origin/main f16e5b7d: F4, X18, X20), fix c6dc7a93, publish 8f563f6d.
Branch agent/beta-x23 at 8f563f6d, equal to origin. Tree clean. No edits made.

Verdict: sound. One factual error must be fixed before the PR (F1). Two evidence gaps should be
closed (F2, F3). The rest is minor.

## Findings

### F1 (must fix): the cap count is 48, not 49

`fit-exits.csv`, one row per (scenario, replicate) over the DR-TMLE estimands (tmle_* excluded):

| scenario | tolerance | cap | stall |
| --- | ---: | ---: | ---: |
| binary_observational_mar | 799 | 1 | 0 |
| binary_mar_outcome_and_treatment | 799 | 0 | 1 |
| three_arm_mar_outcome_and_treatment | 745 | 47 | 8 |
| total | 2,343 | **48** | 9 |

2,343 + 48 + 9 = 2,400. The page `observational-missing-data-dr-tmle.md` says "49 reached the cap
and 9 stalled, 47 and 8 of them on the three-arm scenario". The 47/8/9 figures are right, and 49 is
wrong. X23-progress.md and the brief carry the same 49. Fix the page sentence to 48. The sentence
is hand-written and no test reads it. Add a fast assertion that derives the counts from the
committed `fit-exits.csv` (for example, in `test_drtmle_missing_multi_arm_study.py`'s composite
sibling or in the new owner test, F2). Then the number cannot drift again.

### F2 (should fix): no rebuild test for the `composite-high-arm` reading

The sibling finite-sample owners (`strata-boundary-mean`, `band-finite-sample`,
`F4-calibration-draws`) each cite `tests/unit/test_band_shortfall_reading.py`. That test rebuilds
every number of the reading from the committed rows. `composite-high-arm` cites no test, and
`git grep composite-high-arm` finds it only in the roadmap, the page, the ledger and
`red_cells.py`. The roadmap's own paragraph for the RM18 and band owners says a reading is
rebuilt from the committed rows.

Every number in the reading checks out against the artifacts (my recomputation):

| claim | artifact value |
| --- | --- |
| coverage 0.9225 / 0.9237 | summary.csv 0.9225 / 0.92375 |
| 99% lower ends 0.8949 / 0.8963 | performance-tests.csv 0.89492 / 0.89634 |
| paired mean difference 4e-6 | equivalence.csv 4.35e-6 |
| SE-ratio intervals 0.873-1.005 / 0.875-1.005 | 0.87295-1.00509 / 0.87452-1.00491 |
| empirical SD 0.0367 vs mean SE 0.0342 | 0.036654 vs 0.034243 |
| high has smallest composite, 0.070 at W = 0, half the mass | law column 2 (high) = [0.07, 0.0956, 0.342], p_w = [0.5, 0.3, 0.2]; low min 0.0825, mid min 0.09 |
| every other arm and contrast passes | 40/42 truth rows; only the two ey[high] rows fail |

Add `test_the_composite_high_arm_reading` to `test_band_shortfall_reading.py` (or its own file)
that recomputes these values from `tests/canonical/drtmle_composite/*` and the law, and cite it
in the owner row.

### F3 (should add to the reading): two facts that strengthen "finite-sample"

Both are cheap, and each rules out a named alternative cause.

- The variance estimator is right. The efficiency bound of ey[high] at the law is
  sum_w p_w [mu(1-mu)/g_c + (mu - psi)^2]. At n = 2,000 its SD is 0.03437. The mean reported SE is
  0.03424 (package) and 0.03425 (R). The shortfall comes from the empirical spread, 1.066 times
  the bound. It does not come from an under-estimated SE. A shared IC defect would show as a mean
  SE below the bound.
- The capped fits are not the cause. ey[high] coverage by exit, package: tolerance 0.921
  (745 fits), cap 0.957 (47), stall 0.875 (8). R is nearly identical (0.922 / 0.957 / 0.875).
- Optional: the study has 21 independent-ish estimand cells at 99% bounds. One red cell (two
  paired rows of one draw set) is within multiplicity. P(at least one) is about 0.19 under
  independence.

### F4 (minor): owner wording says "one truth row"

The roadmap paragraph says "holds one truth row", but the owner holds two ledger rows (package
and R). The ledger total counts 2. Say "the `ey[high]` truth row of both implementations".
Paragraph order also differs from table order: the prose puts composite-high-arm before
F4-calibration-draws, and the table puts it after. This is cosmetic.

### F5 (minor): F21 sentence can be misread

The F21 details section says "a cross-fitted composite fit with an observational missing outcome
stay[s] refused at every target". The composite applies to `TMLE` too, and cross-fitted `TMLE`
with missing outcomes ships (the F21 grid row lists the stacked means). The code refuses
cross-fitting only under a declared missing treatment (`composite.py:442`) and for `DRTMLE`
`delta=` with `cross_fit=True` at every guard. Name the estimator: "a cross-fitted `DRTMLE` fit
with `delta=`, and any cross-fitted fit with a missing treatment, stay refused at every target".

### F6 (minor): technical-reference index row not updated

`docs/technical-reference/index.md` line 33 (DR-TMLE) still lists only the complete-outcome,
three-arm and randomized missing-outcome studies. Its comparator column still reads "complete
outcomes and the randomized MAR both-correct limit". Add the composite study and the observational
composite comparator scope. No test enforces this, so the suite stays green either way.

## Confirmed correct

- **Merge.** For every file changed on both sides since merge base 68739d13, every line main
  added is present in ff71075e, except three intended drops: X18's `drtmle.py` refusal string
  ("...not written yet; docs/roadmap.md X23 tracks this work."), the two X23 rows in
  `dr-tmle/supported-estimands.md`, and the X23 clause of the DRTMLE refusal row in
  `scope-and-refusals.md`. That row keeps every main-side composition. The `bivariate` clause now
  reads `randomized=True`, which is correct: the composite takes bivariate. No `_x18_*` file is
  tracked. `git grep -w X23` and `#x23-` find nothing outside data files. No "X23 tracks" string
  remains. The F4 and X20 artifacts, the owners and the method-evidence index entries survive.
- **F5 wording.** Matches the code: `COMPOSITE_NESTED_REFUSAL` ("one fold-free treatment
  mechanism ... up to three factors"). `strata=` goes to X8. The C-TMLE missing treatment names
  F5. The verdict page has parts (a) and (b) shipped, linking the composite contract.
- **First-run fix.** c6dc7a93 changes one line: `draw_and_fit` returns `[*REPLICATE_COLUMNS,
  "exit_reason", "rounds"]` instead of `REPLICATE_COLUMNS`. Nothing upstream of the column
  selection changes, so no estimate, seed or draw can move. The driver
  (`tests/canonical/regenerate.py` ~385) calls `extra_artifacts(rows)` and then projects back to
  `REPLICATE_COLUMNS` before writing, summarizing and testing. The failure was at the
  `extra_artifacts` call (~378). That call runs after the `TemporaryDirectory` block has closed,
  and before `summarize`, `independent_performance_tests` and `equivalence`. So the first run
  computed no verdict and left no scratch rows. The second run used `--output` with no `--cache`,
  so it recomputed both phases from scratch. Between 73f4d851 and c6dc7a93 the only
  study-module change is this line. The other evidence edits are main's own studies. Seeds
  20262301/20262302, 800 x n=2,000, `publication_policy: reporting` and `max_outer: 100` are as
  declared at 09bccf11 and 73f4d851. Rerunning is legitimate.
- **Git order.** The policy was declared at 09bccf11 (2026-10-02 21:34). The cells were checked at
  73f4d851. The run commit c6dc7a93 equals its upstream, on a clean tree, run 13:29-14:16 UTC. The
  owner, ledger rows and page text arrive in 8f563f6d, after the run. The study is `reporting`,
  so the red rows are legal. `test_red_cell_ledger` passes.
- **Owner.** It is placed in the red-cell owner table, not the main grid. It is explicitly not
  beta-gating. The closing condition (a re-declared cell with its law or size declared before
  its run, or a small-sample correction with its own registered study) matches the siblings and
  buys no pass after the fact.
- **Exit stats.** Disclosed on the page with the cap policy ("does not raise max_outer after a
  result"), apart from the 49/48 error.
- **Grid, ledger and index.** Validation-grid row 40/42, 21/21 and 39/39 match the artifacts
  (truth 40/42 with only the ey[high] pair failing; paired 21/21; properties 39/39). Worst
  standardized bias 0.0565 and lowest coverage 0.9225 match summary.csv. The red-cells table shows
  total 49 rows over 15 studies. The method-evidence index lists the page. evidence.md and
  inference.md link it.
- **LF, manifest and provenance.** Every artifact's committed blob and working file hash to the
  manifest's sha256. The CSVs contain no CRLF, and `.gitattributes` gives eol=lf. The run.log
  manifest hash equals the committed manifest. All 14 `study_module_sha256` and 4
  `reference_sha256` (Dockerfile, run_study.R, study_harness.R, multi_arm_helpers.R) equal the
  HEAD blobs. No provenance-revisions entry is needed.
- **Tests.** At -n 8, `test_red_cell_ledger`, `test_method_evidence`, `test_study_provenance`,
  `test_documentation_links`, `test_band_shortfall_reading` and `test_simultaneous_cell_design`
  give 4,154 passed and 201 skipped.
