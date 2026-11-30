# X94 progress

## Current state

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 3.0 (`rows/X94/plan.md`): Eric's Path B with B2 (X129, plans #1084) stops learner certificates, so S-a is not registered, S-b stopped and S-c is reduced (T = 5, mutation control on the seam, about 105 CPU-h). Section 3.7 adds Eric's PyTorch-access requirement (reviewed in `plan-review-4.md`).
- Branches: plans `claude/project-thread-uaoq5d`; cleverly-tmle `claude/project-thread-uaoq5d`
  (PR A work in progress: torch core, MLP learners, CI job).
- Open runs: none.
- PR A: implementation reviews 1 to 4 in `impl-review-a.md`; review 4 (the default retune) fixed.
- S-a: declared run finished at cleverly-tmle cab70c7e1 (branch `claude/x94-sa-run`, kept: the docs cite it): complete__mlp SE ratio 1.027, missing__mlp 1.041, both oracles green, primary passed. Not registered (Path B); the numbers go into the MLP's documented limits and PR A drops the S-a apparatus.
- PR B (`HazardNetwork`): local branch `x94-part-b` (head 70ab4d766), built on PR A's branch. Reviews 1 to 3 in `impl-review-b.md`, all fixed; both learners retuned. Pushed unchanged to the kept branch `claude/x94-sb-pilot` (70ab4d766; the S-b limits cite f9288dbae and 150500821 there). PR B is a rebase of it onto `main`, on `claude/project-thread-uaoq5d`, after PR A merges.
- S-b: stopped (Path B). Re-pilot f9288dbae and diagnosis 150500821 on `x94-part-b` are cited in HazardNetwork's limits (arm-1 bias 0.09 to 0.17 SD, SE ratio up to 1.08 from the treatment and hazard fits, no defect); keep those commits.
- Next step: plan review 5 of rev 3.0, then PR A (drop the S-a apparatus and `excluded_learners`, add the limits), PR B, then A′, B′ and C.
