# X94 progress

## Current state

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 2.3
  (`rows/X94/plan.md`; 2.3 takes `API_REDIRECTION` as the refusal code); reviews 1 to 3 (`plan-review*.md`), review 3 verdict implement.
- Branches: plans `claude/project-thread-uaoq5d`; cleverly-tmle `claude/project-thread-uaoq5d`
  (PR A work in progress: torch core, MLP learners, CI job).
- Open runs: none.
- PR A: implementation reviews 1 to 3 in `impl-review-a.md`, clean after the third.
- S-a declared at cleverly-tmle 70c035f93; design review 1 (`design-review-sa.md`): queue after fixes (oracle gating, primary red reading, MLP pilot). Fixes done (cleverly-tmle 1177ff8a5, local); the pilot at n = 2,000 holds the study: missing-law MLP SE ratio 1.094 ± 0.042 (reported SE about 10% above an empirical SD at the efficiency bound), complete-law 0.970 ± 0.034. Pilot extension to 1,600 draws per MLP cell and a paired SE diagnosis are running.
- PR B (`HazardNetwork`): local branch `x94-part-b` from PR A's head. Reviews 1 and 2 in `impl-review-b.md`; review 2 clean, its minor and nits fixed at 5d5f04259. Next: declare S-b (T = 4) and its design review.
- Next step: read the S-a pilot extension, repeat S-a design review, runner brief; S-b declaration.
