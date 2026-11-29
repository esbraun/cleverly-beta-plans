# X94 progress

## Current state

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 2.3
  (`rows/X94/plan.md`; 2.3 takes `API_REDIRECTION` as the refusal code); reviews 1 to 3 (`plan-review*.md`), review 3 verdict implement.
- Branches: plans `claude/project-thread-uaoq5d`; cleverly-tmle `claude/project-thread-uaoq5d`
  (PR A work in progress: torch core, MLP learners, CI job).
- Open runs: none.
- PR A: implementation reviews 1 to 3 in `impl-review-a.md`, clean after the third.
- S-a declared at cleverly-tmle 70c035f93; design review 1 (`design-review-sa.md`) and 2 (`design-review-sa-2.md`, queue after fixes). Pilot at 1,600 draws: missing__mlp SE ratio 1.038 ± 0.019, diagnosed as the outcome network's finite-sample error, no defect. Fixes at ddb8c41c0 (R = 2,800, oracle 4,800); a conservative-SE reading at 6223c35ea awaits Eric's approval (`guide-proposal-conservative-se.md`).
- PR B (`HazardNetwork`): local branch `x94-part-b` from PR A's head. Reviews 1 and 2 in `impl-review-b.md`; review 2 clean, its minor and nits fixed at 5d5f04259. Next: declare S-b (T = 4) and its design review.
- Next step: Eric's decision on the conservative-SE reading, then the S-a runner brief; S-b declaration and pilot.
