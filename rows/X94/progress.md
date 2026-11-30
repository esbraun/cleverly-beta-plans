# X94 progress

## Current state

Handoff state, 2026-11-30 20:10 UTC. A successor can resume from this section and the branches alone.

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 3.7 (`rows/X94/plan.md`). Scope after Eric's 2026-11-30 decisions: (a) torch core, delivered (#927, trimmed by #934); K1 merged (#943); K2 merged (#953); (c) `LTMLE(joint_learner=TDTransformer())` with hooks, plus study S-c `deep-ltmle-crossfit`, in progress. MLP learners and part (b) are dropped.
- Code branches (cleverly-tmle):
  - `claude/x94-c` at 112d36211: C as reviewed, plus the S-c study code. The S-c pilot runs from this commit, and its runner commits the pilot parts here.
  - `claude/project-thread-uaoq5d` at a0a5d23de: `claude/x94-c` (112d36211) + main merged (712852681) + the joint site's `file_fit` under `keep_learners` (ebd38bc66, review `impl-review-c-keep.md`, no code findings) + its doc fixes. This is the newest C code. Before PR C, merge the pilot commits from `claude/x94-c` into it (or the reverse) and open PR C from one branch.
- Open runs: the S-c pilot, 400 draws, thread "Run X94 Deep LTMLE pilot" (Sonnet, cloud), started 17:54 UTC 11-30, about 22 CPU-h. Brief: project files `x94/sc-pilot-brief.md`. It stops after the sizing report (verdict `declare`, `extend` or `diagnose`) and reports to this row's thread.
- Open decision for Eric: after the pilot, whether to run the extension (1,200 more draws, about 67 CPU-h) and the primary (1,000 draws, about 255 CPU-h more). He chose to decide after the pilot (card 15:27Z 11-30). Do not start either without his go. Runners are Sonnet medium in the cloud (needs PyTorch).
- Next steps, in order: (1) read the pilot report and give Eric the sizing; (2) run what he approves; (3) register S-c (rows in the validation grid, method-evidence page), with `python -m tests.docs_impact` before the PR; (4) open PR C, admin-merge on green as a merge commit; (5) fold the plan amendments below into the plan; (6) close the row and delete `claude/x94-c`, `claude/x94-sa-run` (cab70c7e1) and `claude/x94-sb-pilot` (70ab4d766), or ask Eric if the proxy refuses.

## 2026-11-30 (evening)

- K1 merged as cleverly-tmle #943 (merge eff19268a); review `impl-review-k1.md` (two blocking, fixed; re-review R1 fixed).
- K2 merged as #953 (merge 712852681); review `impl-review-k2.md` (no blocking; S1 constant-target filing and S2 widened 43-study replay done).
- C built on branch `claude/x94-c` (Eric approved the branch, card 17:53Z); review `impl-review-c.md` (two blocking test-strength gaps, fixed; re-review clean). Fold networks are not filed under `keep_learners` yet: C and K2 merged second adds the joint site's `file_fit` (plan 3.6), so PR C now owns it.
- S-c declared and design-reviewed (`design-review-sc.md`): at-target sizing R = 3,600, pilot 400 extended to 1,600 if the screen asks, primary 1,000, sharded driver. Measured 200 s per replicate; about 344 CPU-h in all. Eric chose to size the run after the pilot (card 15:27Z). Pilot brief: project files `x94/sc-pilot-brief.md`.
- Plan amendments to fold in at the next revision: the non-numeric covariate refusal is unreachable (drop the row); the module factory runs twice per fold; S-c cost and sizing as above.
- Joint-site keeping built on cleverly-tmle `claude/project-thread-uaoq5d` (ebd38bc66, a0a5d23de): each fold's `TDTransformer` is filed as `"joint"`, role `"joint_learner"`, under the fold it held out; the keep-sites gate now counts `fit_panel`. Review `impl-review-c-keep.md`: no code findings, two stale doc sentences fixed. Plans PR #1169 merged.
