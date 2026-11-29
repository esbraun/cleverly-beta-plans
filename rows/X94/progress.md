# X94 progress

## Current state

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 2.3
  (`rows/X94/plan.md`; 2.3 takes `API_REDIRECTION` as the refusal code); reviews 1 to 3 (`plan-review*.md`), review 3 verdict implement.
- Branches: plans `claude/project-thread-uaoq5d`; cleverly-tmle `claude/project-thread-uaoq5d`
  (PR A work in progress: torch core, MLP learners, CI job).
- Open runs: none.
- PR A: implementation reviews 1 to 4 in `impl-review-a.md`; review 4 (the default retune) fixed.
- S-a declared at cleverly-tmle 70c035f93; design reviews 1 and 2 (`design-review-sa*.md`). Old ReLU pilot: missing__mlp SE ratio 1.038 ± 0.019. Eric chose to retune first (d3582cc4f, review 4 in `impl-review-a.md`, fixed at 230e07b67). Re-pilot at the new defaults (90d2db477): complete__mlp 1.001 ± 0.019, missing__mlp 1.032 ± 0.020 (outcome and treatment fits share the excess, no defect). Eric then adopted the conservative-SE reading (guide/studies.md "Red cells", 2026-11-29). Applied at 232c9fbb9; design review 3 (`design-review-sa-3.md`) queue after fixes, fixed at 0e49aed29 (entry point, torch version). Runner brief `runner-brief-sa.md`; run requested.
- PR B (`HazardNetwork`): local branch `x94-part-b` from PR A's head. Reviews 1 and 2 in `impl-review-b.md`; review 2 clean, its minor and nits fixed at 5d5f04259. Next: declare S-b (T = 4) and its design review.
- Next step: S-a run (Sonnet runner, about 21 CPU-h), then read and register. S-b: re-piloted at the new defaults (f9288dbae), arm-1 bias down to 0.09 to 0.17 SD, SE ratio above 1 on four cells; diagnosis (150500821) finds no defect, and the guide's conservative reading is declared. Design review 1 (`design-review-sb.md`): queue after fixes, repeat review needed (pilot extension to 1,600, primary bias sign error, entry point, torch version, Super Learner on 200 draws). Fixes running.
