# X137 part 2a implementation review 1

Reviewer: Opus 5.5, medium effort, on cleverly-tmle 6e35b97d (after merging main 7f92b9e2).
Verdict: revise (one major). Analysis preservation, `PlanRows` correctness, read-only sharing,
pickling to process workers and the six re-anchored shared-test mutations were confirmed with
file:line evidence; a probe counted the `PlanRows` each pinned fit builds (iterated mean 9, SDR
36 with `rows(None)`, hazard 21 plus 6 current-level calls, 27 pickled at `n_jobs=2`). The plan
re-review found rev 2 resolves review 1's four majors.

| # | severity | finding | remediation (cleverly-tmle a825ac9a) |
| --- | --- | --- | --- |
| 1 | major | Estimates pinned to pre-change main were missing; the fits compared only against the old path monkeypatched into the new code. | `f9/pins/pin_fits.py` ran the three fits at `n_jobs` 1 and 2 on main 98d183c2 (`old.json`) and on the branch (`new.json`): estimates and influence curves are bit-identical in all six. The test pins psi, variance and influence-curve sums of squares to those values at rel 1e-9, not by hash, so CI tolerates last-digit library drift (CLAUDE.md) and still fails on a real change. |
| 2 | minor | The memory witness read node 1, which has no arm range, and its bound was 3.0, not the plan's 2.5. | It reads the second node's treatment cross-fit and asserts `PlanRows` are present there. The 3.0 bound stays: the traced figure includes the fit's own data, about one design (the plan's 2.5 excluded it); the materialising mutation must exceed it by R - 1 designs. |
| 3 | minor | `n_jobs=2` checked for iterated mean only. | Parametrized over iterated mean, SDR and hazard, and pinned at `n_jobs=2` too. |
| 4 | minor | No hand-built design. | A 10-row panel written out by hand (3-level and binary node, `include_current`) pins the frozen loop, `history_design`, and a plan's `PlanRows` rows. |
| 5 | minor | No refusal when a regimen's arm blocks differ in width. | `plan_designs` raises `ValueError` when the arm blocks are not the observed design's width less its window covariates; a test widens `arm_blocks` and expects it. |
| 6 | nit | `rows()` indexed `arms` with the raw index. | Both arrays are indexed by the same `np.asarray(index)`. |
| 7 | nit | Two blank lines in `_fitting.py`. | Kept (a formatter fix). |
| 8 | note | Guard recheck, R1 after, timing pairs outstanding. | Tracked in `progress.md`. |
