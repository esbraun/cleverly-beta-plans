# X118 progress

One dated entry per step, newest last.

- 2026-11-25: row opened.
- 2026-11-26: claimed (cloud thread "Review over-time example notebooks", row admin and part (a) `point-treatment-tmle`); parts (b) to (h) to their own threads.
- 2026-11-26: (a) plan and Opus review (amend then implement; 0/4/7/3), rev 2 accepts all.
- 2026-11-26: part (e) collaborative-tmle: plan rev 1 (`e-plan.md`), thread "Review collaborative TMLE notebook"; Opus plan review started.
- 2026-11-26: (e) plan review `e-plan-review.md`: amend then implement (0 blockers, 4 majors); rev 2 remediation appended to `e-plan.md`; implementation started.
- 2026-11-26: (e) implementation review `e-impl-review.md`: fix then merge (0 blockers, 1 major, 8 minors); all fixed. cleverly-tmle #826 opened (docs-only). Coordinator asked for a follow-up code PR in this part: derivative strategy silently ignores treatment_learner, DR-TMLE ParametricOutcome bare ValueError, refute simulated_outcome annotation.
- 2026-11-26: follow-up code PR cleverly-tmle #830 opened (unused treatment_learner warning for derivative/lasso C-TMLE, ParametricOutcome refusal in DR-TMLE reduced slots, refute annotation). Opus code review findings M1, M2, N1, N2 fixed in it (e-code-review.md).
- 2026-11-26: part (h) `plots`: plan rev 1 (`plan-h.md`), review 1 (implement after fixes: the
  medication benchmark is empty and the weight-side framing omitted the outcome side), rev 2
  remediates every finding. Branch `claude/project-thread-8w6rja` in both repos.
- 2026-11-26: part (h) implemented on cleverly-tmle `claude/project-thread-8w6rja`; implementation
  review 1 (`reviews/impl-h-review-1.md`, merge after fixes: RMST vs RMTL figure, method-evidence
  pairing, a cap curve that never bound) remediated in full. PR waits on #817 (user-guide plots page
  the tutorial links).
- 2026-11-26: (a) implemented; impl review fix then merge (0/0/7/6), fixed; PR cleverly-tmle #831.
- 2026-11-26: part (f) `survey-nonresponse`: plan (`plan-f.md`), Opus review (implement after
  fixes; the weight-concentration reading named the wrong denominator) remediated; implementation
  review (ship after small fixes) remediated; both page probes rerun at 0.2.8. cleverly-tmle PR
  #832 from `claude/project-thread-yqapvk`. Left out on purpose: SN-P1 (a sampled survey with design
  weights or clusters) and SN-P2 (a declared missing treatment) are new data situations, candidates
  for a new tutorial (X122); SN-P2 would also need a family-table row in `example-notebooks.md`.
  Fixed in cleverly-tmle #835 (X124 closed): the overlap summary's note [2] ("930.0 effective rows of 3,051") divides the
  most uneven column's Kish count by rows that include the other arm's structural zeros.
- 2026-11-26: part (f) done. cleverly-tmle #832 merged (c2d9e0e7) and #835 merged 15:32Z
  (the overlap share now divides by `n_targeted - zero_load`, helper `weighted_load_ratio`).
  #835 checked against the merged notebook before merge: fast and slow `survey-nonresponse` tests
  pass. One CI shard on #835 lost its runner (infrastructure); every other job passed.
- 2026-11-26: part (d) `cross-fitting` started in thread "Review cross-fitting notebook", branch
  `claude/project-thread-ueb5el` in both repos. Plan `plan-d.md`; Opus plan review `plan-d-review.md`
  (verdict revise then implement, no blocker; remediation recorded in the plan). XF-S3 link texts
  handed to parts (a), (b) and (e) in `scope.md`.
- 2026-11-26: part (d) implemented on cleverly-tmle `claude/project-thread-ueb5el`; Opus
  implementation review `impl-d-review.md` (fix first: 1 major, 4 minor, 2 nits, all fixed on the
  branch). PR cleverly-tmle #828 opened.
- 2026-11-26: part (d) merged: cleverly-tmle #828 (merge commit `965659fb`). Prose ledger clean on
  main after the merge. Part (d) is done; the branch `claude/project-thread-ueb5el` can go.
- 2026-11-26: cleverly-tmle #826 (notebook) and #830 (code follow-up) merged; part (e) done.
- 2026-11-26: part (b) `randomized-pilot` started by cloud thread "Review randomized pilot notebook"
  on branch `claude/project-thread-i9dhgd` (both repos). Plan `plan-b.md` rev 1. Findings
  re-checked at cleverly-tmle `3f6dea23`: RP-2 and RP-3 already done by X108; the sweep rerun puts
  RP-1's count at 58 of 200. EC-34 (survival DR-TMLE) is left to X120 (b), which decides it.
- 2026-11-26: part (b) plan review (implement with changes; rev 2 in `plan-b.md`) and
  implementation review (merge after fixes; all applied) done. cleverly-tmle PR #827 opened from
  `claude/project-thread-i9dhgd`: new Go deeper lessons (draw check, sensitivity, ATT/ATC/RR),
  exact `att`/`atc` truths, balance wording for declared chances. Waiting on CI.
- 2026-11-26: part (b) merged: cleverly-tmle #827 (merge commit `15af9144`), all CI jobs green.
  EC-34 left to X120 (b). Part (b) done; the row admin stays with the X118 owner thread.
- 2026-11-26: part (c) twins-causal-inference: plan `plan-c.md` written (branch `claude/project-thread-15jvvm`, both repos); Opus plan review running.
- 2026-11-26: part (c): plan reviewed (`plan-c-review.md`, remediated in `plan-c.md`); implemented on cleverly-tmle branch `claude/project-thread-15jvvm`; implementation review `impl-c-review.md` (1 major, 6 minors) fixed; final re-execution running.
- 2026-11-26: part (c): cleverly-tmle PR #847 opened (branch `claude/project-thread-15jvvm`); waiting on CI, then admin merge.
- 2026-11-26: part (c) merged: cleverly-tmle #847 (merge commit `932fef7e`, merged by Eric before CI finished; main CI watched). Part (c) done; the branch `claude/project-thread-15jvvm` can go in both repos once plans #841 merges.
- 2026-11-26: part (g) population-impact: plan `rows/X118/plan-g.md` written (thread "Review population impact notebook", branch `claude/project-thread-cmtbvh` in both repos); Opus plan review running.
- 2026-11-26: part (g): plan review (implement after fixes) and implementation review (fix then merge) done, fixes in; cleverly-tmle PR #829 open (branch `claude/project-thread-cmtbvh`), waiting on CI. 400-refit review probe: `dummy_outcome` fails on seed 61 (SE ratio 1.0911), passes on seed 62 (0.9780); read as chance, no new row.
- 2026-11-26: part (g) merged: cleverly-tmle #829 (Eric merged 15:32Z, before CI finished; the thread watches main CI on the merge commit). Part (g) done.
