# X94 progress

## Current state

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 2.3
  (`rows/X94/plan.md`; 2.3 takes `API_REDIRECTION` as the refusal code); reviews 1 to 3 (`plan-review*.md`), review 3 verdict implement.
- Branches: plans `claude/project-thread-uaoq5d`; cleverly-tmle `claude/project-thread-uaoq5d`
  (PR A work in progress: torch core, MLP learners, CI job).
- Open runs: none.
- PR A: implementation reviews 1 to 3 in `impl-review-a.md`, clean after the third.
- S-a declared at cleverly-tmle 70c035f93; design reviews 1 and 2 (`design-review-sa*.md`). Pilot at the old ReLU defaults: missing__mlp SE ratio 1.038 ± 0.019 (outcome network error, no defect). Eric chose to retune the defaults rather than add a conservative reading (proposal in `guide-proposal-conservative-se.md`, not adopted). New defaults at d3582cc4f (review 4 in `impl-review-a.md`: fix then merge, minors only). S-a re-pilot at the new defaults running; design review 3 follows.
- PR B (`HazardNetwork`): local branch `x94-part-b` from PR A's head. Reviews 1 and 2 in `impl-review-b.md`; review 2 clean, its minor and nits fixed at 5d5f04259. Next: declare S-b (T = 4) and its design review.
- Next step: S-a re-pilot and design review 3; S-b bias diagnosis (pilot: about 0.5 SD targeted bias on the arm-1 risks).
