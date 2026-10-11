# F20 post-run review (commits after 4bdc0bb1)

Scope: e67d6527 (merge of agent/beta-x23 at 8f563f6d), ade3136a (roadmap + ratio test),
1bf8be62 (study publish + page/grid/red-cell row), 3d40d123 (format). Branch tip 3d40d123 =
origin/agent/beta-f20. Worktree clean. Reviewed read-only; one probe script
`_f20_postrun_probe.py` in this directory.

## Verdict

The study run and its artifacts are correct and match the declaration. The roadmap edits are
accurate. Four items need a fix before the PR: two stale counts, an untested publication hook,
and a stale base (X23 moved after the merge).

## Findings

| # | sev | finding | fix |
| --- | --- | --- | --- |
| 1 | Medium | **Stale base.** F20 merged agent/beta-x23 at 8f563f6d. X23 has since pushed 9f94ec28 (post-run review) and d964ce76 ("Compare the missing-outcome route pins at a relative 1e-12"). F20 HEAD therefore still carries `tests/unit/test_composite_missing_data.py:1201-1202` `float(...).hex() == psi` exact pins, which is the Linux-CI trap of the brief: F20's CI fails there until it takes d964ce76. `git merge-tree` HEAD vs d964ce76 and vs origin/main: both clean, no conflict. | `git merge origin/agent/beta-x23` (d964ce76) before opening the PR, or after #261 merges, `git merge origin/main`. |
| 2 | Medium | **Counts on `docs/technical-reference/method-evidence/index.md` are stale on both branches.** Lines 13 and 16 say "forty-four validation studies" and "forty-five study pages". Actual grid rows / toctree study pages: main 44/45 (correct), X23 (8f563f6d and d964ce76) 45/46, F20 HEAD 46/47. No test pins the words, so neither branch conflicts textually; the counts are silently wrong. | Merge-order resolution: whichever PR lands first sets its own number (X23 alone: forty-five / forty-six). The second sets the combined number: **forty-six validation studies, forty-seven study pages**. If X23 fixes its words first, the F20 merge conflicts on lines 13/16; resolve to forty-six/forty-seven. If X23 does not fix them, F20 must still change them (otherwise main stays wrong with no conflict). Flag the X23 half to PR #261 as well. |
| 3 | Medium | **The new scale-probe hook has no test.** `tests/studies/canonical_mar_attributable.py` `scientific_failures` (a gated publication refusal over both R paths) is called by no unit test: `grep canonical_mar_attributable tests/unit` hits only the design tests, none reads `scale-probe.csv` or calls the hook. The red-cell row added in 1bf8be62 says "`scale-probe.csv`. The test requires every row to pass", which is false for this study. Siblings have it: `tests/unit/test_mar_natural_course_method_study.py:155-175` (passing/failing/short/wrong-scenario/missing-verdict witnesses) and `:293-312` (committed rows all pass). A mutation that checks only one path, or drops the coverage check, survives. The committed artifact itself is fine (1600 rows = 800 x {natural_course, reference_arm}, all `passed=True`, `rebuild_difference` <= 4.4e-16 vs tolerance 1e-12). | Add a small test module mirroring the natural-course one: hook witnesses including a one-path-missing frame (the per-path replicate check) and the committed `scale-probe.csv` all-pass check. No study regeneration (tests only). |
| 4 | Low | `red-cells.md` line 22: "Four study modules also define a `scientific_failures` hook." There are now five (`canonical_drtmle`, `canonical_multi_arm_drtmle`, `canonical_mar_natural_course`, `canonical_mar_arm_indexed_cvtmle`, `canonical_mar_attributable`) and the table has five rows. | "Five study modules". Rerun prose (+ `--update`). |
| 5 | Info | 3d40d123 leaves `"mar-attributable-tmle": ("the exact-equality probe ... on both R paths"),` with redundant parentheses (ruff format collapsed the line but kept the parens). | Drop the parentheses. |
| 6 | Info | 1bf8be62 splits the F5 DR-TMLE paragraph mid-flow and leaves a ragged source line "The composite construction is per arm: it". Renders fine. | Optional reflow. |
| 7 | Info | `tests/studies/mar_attributable_properties.py` docstring (edited in ade3136a, before the run, so the manifest hash covers it) names a red-cell owner id `PAR-PAF-MAR` that exists nowhere else. Moot because every gate passed. | None. |

## Checks that passed

Merge e67d65279: parents 4bdc0bb1 + 8f563f6d. 15 files touched by both sides; the only conflict
(references.md, the RM8 audit bullet) is resolved correctly: the F20 link is dropped, the
verdict-page sentence kept, and the "implementation record that follows" sentence kept.

Roadmap (ade3136a):
- Priority 1.3 row and `### F20` section deleted; no remaining `F20` / `#f20-` reference in
  `docs`, `src`, `tests`, `README.md` (whole-word grep).
- F5 grid cell and the new F5 paragraph + four-step table are accurate. Probe: in-sample
  `DRTMLE` with `delta=` refuses `par` and `(paf, ey_obs, ey0)` with the natural-course
  contract sentence, before any learner (0 NeverFit calls). `TargetContext.natural_course`
  exists (`src/cleverly/targets/base.py:419`). Benkeser, Carone, van der Laan and Gilbert (2017),
  Theorem 1, and the pinned `drtmle` 1.1.2 are in `docs/references.md` / the DR-TMLE theorem page.
- F21 cell and section: probe confirms `TMLE(cross_fit=True, repeats=2)` and
  `targeting_scheme="fold"` refuse `par` and the joint request before any learner.
- Verdict row (e): "shipped", links `point-treatment-tmle.md#par-and-paf-with-missing-outcomes`.
  It also says CTMLE keeps its refusal under F5; true (F5 lists PAR/PAF on CTMLE;
  `tests/unit/test_natural_course_boundary.py` covers `strategy="oat"`).
- Ratio test `test_the_ratio_of_the_two_means_is_one_minus_the_paf`: same-platform
  comparisons only (abs 1e-14, rel 1e-10), no literal pin.

Study run (1bf8be62):
- Run log `_f20_study.log`: "800 x n=2000", no `--replicates`, one run, exit 0. Started 07:52
  from ade3136a, artifacts 08:00-08:02, committed 08:21.
- Manifest: `cleverly_commit` ade3136a, seed 20262021, resampling seed 20262022 (= module
  constants), `publication_policy: gated`, 7 scenarios as declared. `cleverly_worktree_clean:
  false` is the known artifact of the plain `tests.canonical.regenerate.main` form (43 other
  manifests record the same); this study's `regenerate.py` uses that form, not `declared_run`.
- Every `study_module_sha256` and `reference_sha256` entry equals the bytes at ade3136a and at
  HEAD. Every artifact sha256 equals the committed git blob; the CSVs and manifest have no CR;
  `.gitattributes` gives `eol=lf`.
- Budgets: properties.csv replicates match the module (1,200 robustness/necessity, 800 rate,
  4,000 calibration, 2,400 bands). replicates.csv.gz: 31 estimands x 800 per implementation.
- Page: 62/62, 31/31, 32/32, max standardized bias 0.0568, min coverage 0.9350, margin share
  2.718e-07 agree with the commit message and grid row. Every pre-run limiting value in the
  control tables (-0.1354, -0.1968, -0.1243, -0.2280, -0.0295, -0.0574, SE ratios 1.951/1.715,
  joint coverages 0.8849/0.8148/0.8829/0.8855) lies inside its measured interval. Six limits on
  the page = "six declared limits" in the grid row; "five default bands" = five band cells.
- Red-cell page row for the scale-probe hook: content correct except the "The test" clause
  (finding 3) and the count (finding 4). `EXCLUDED_HOOKS` key matches the slug.

Linux float pins: no F20 test pins a Windows-computed literal tightly. `test_mar_attributable_design.py`
and `test_influence_gateaux_attributable_mar.py` pin rational truths (abs 1e-12, 1e-7). The only
exact `.hex()` pins in the tree are X23's (finding 1).

Tests run (read-only, -n 4, F20 venv, cleverly imported from the F20 tree): test_red_cell_ledger,
test_method_evidence, test_study_provenance, test_canonical_runner_parity,
test_attributable_mar_capabilities, test_documentation_links, test_documentation_prose,
test_mar_attributable_design, test_natural_course_boundary: 4488 passed, 204 skipped. The F20
worktree stayed clean.
