# X94 progress

## Current state

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 3.5 (`rows/X94/plan.md`; rev 3.1 merged as plans #1092; review 7 fixed in rev 3.3; rev 3.4 added PR K, the estimator-wide `keep_learners=` of section 3.8; review 8 fixed in rev 3.5; review 9 (section 3.8 alone: fix M1, then PR K, no further plan review) fixed in rev 3.6). Five PRs: K, A, B, B′, C. The plan follows Eric's Path B with B2 (X129, plans #1084) and his restatement of 2026-11-30 (the library tracks no nuisance learner, so the MLP and `HazardNetwork` limits are dated observations with no re-measurement duty). S-a is not registered, S-b stopped and S-c is reduced (T = 5, mutation controls on the seam, about 110 CPU-h). The MLP and core access hooks (formerly PR A′) join PR A before it merges.
- Branches: plans `claude/project-thread-uaoq5d`; cleverly-tmle `claude/project-thread-uaoq5d` carries PR A (cleverly-tmle PR #927, head 3e31e7524), then PR B. Kept: `claude/x94-sa-run` (cab70c7e1), `claude/x94-sb-pilot` (70ab4d766). B′ and C get their own branches, named here when they open.
- Open runs: none.
- PR A: open as cleverly-tmle #927; implementation reviews 1 to 5 in `impl-review-a.md`, review 5 fixed at 3e31e7524. Next: the MLP and core access hooks on top of 3e31e7524 (plan 3.7.9), their implementation review, then merge.
- S-a: declared run finished at cleverly-tmle cab70c7e1 (branch `claude/x94-sa-run`, kept: the docs cite it with the re-pilot commits 90d2db477 and 232c9fbb9): complete__mlp SE ratio 1.027, missing__mlp 1.041 (bias 0.0020), both oracles green, primary passed. Not registered (Path B).
- PR B (`HazardNetwork`): local branch `x94-part-b` (head 70ab4d766), pushed unchanged to the kept branch `claude/x94-sb-pilot`. Reviews 1 to 3 in `impl-review-b.md`, all fixed. PR B is a rebase of it onto `main`, on `claude/project-thread-uaoq5d`, after PR A merges. Its PR-body draft is `rows/X94/pr-b-body-waivers.txt`.
- S-b: stopped (Path B). Re-pilot f9288dbae and diagnosis 150500821 on `claude/x94-sb-pilot` are cited in HazardNetwork's limits.
- Next step: PR A (#927): the access hooks and the roadmap X94 cell rewrite (review 7 M1), their implementation review, CI, merge; then PR B, B′ and C. In parallel: PR K on its own branch (plan 3.8, rev 3.6). Review 7's m7 (`guide/decisions.md:13`) is with Eric and the coordinator.
