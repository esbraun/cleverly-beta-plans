# X94 progress

## Current state

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 3.7 (`rows/X94/plan.md`). Eric's decision of 2026-11-30: the package maintains no nuisance learner code, so the MLP learners leave and part (b), `HazardNetwork`, is dropped (no PR B or B′). X94 is now (a) the shared torch core (delivered: #927, trimmed by #934), PR K (`keep_learners=`) as K1 (point family) and K2 (longitudinal), and (c) `LTMLE(joint_learner=TDTransformer())` with its access hooks and the reduced S-c study (T = 5, about 110 CPU-h). Part C owns the live-object refusal for its hooks (#934 removed the `_validate_learner` torch walk), the joint-learner validator and its fold networks under `keep_learners`.
- Branches: plans `claude/project-thread-uaoq5d`; cleverly-tmle `claude/project-thread-uaoq5d` carries #934 (head 348b40551), then K1. K2 and C get their own branches, named here when they open. `claude/x94-sa-run` (cab70c7e1) and `claude/x94-sb-pilot` (70ab4d766) are history only: no docs cite them, they have no keep-list line, and they can be deleted at row close. `rows/X94/pr-b-body-waivers.txt` is unused.
- Open runs: none.
- PR A: merged as cleverly-tmle #927 (ddb1189d0).
- #934 (drop the MLP learners, keep the core; tests drive the core through the test-only `CoreRegressor`): open. When it merges, send X129 the hand-over of plan section 3.4.
- Next step: PR #934 merge; K1; then C.

## 2026-11-30 (evening)

- K1 merged as cleverly-tmle #943 (merge eff19268a); review `impl-review-k1.md` (two blocking, fixed; re-review R1 fixed).
- K2 merged as #953 (merge 712852681); review `impl-review-k2.md` (no blocking; S1 constant-target filing and S2 widened 43-study replay done).
- C built on branch `claude/x94-c` (Eric approved the branch, card 17:53Z); review `impl-review-c.md` (two blocking test-strength gaps, fixed; re-review clean). Fold networks are not filed under `keep_learners` yet: C and K2 merged second adds the joint site's `file_fit` (plan 3.6), so PR C now owns it.
- S-c declared and design-reviewed (`design-review-sc.md`): at-target sizing R = 3,600, pilot 400 extended to 1,600 if the screen asks, primary 1,000, sharded driver. Measured 200 s per replicate; about 344 CPU-h in all. Eric chose to size the run after the pilot (card 15:27Z). Pilot brief: project files `x94/sc-pilot-brief.md`.
- Plan amendments to fold in at the next revision: the non-numeric covariate refusal is unreachable (drop the row); the module factory runs twice per fold; S-c cost and sizing as above.
