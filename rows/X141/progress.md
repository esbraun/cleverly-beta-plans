# X141 progress

## Current state

- State (2026-12-17): stage A and X141-F1 merged as cleverly-tmle #1196. Stage B (per-fold
  streamed moments, each fold centred on its own span and shifted exactly to a union's span;
  the tpqrt dictionary screen; the vectorized transform) is done on cleverly-tmle
  `claude/project-thread-dy0om6` at bb54610e, after four Opus medium reviews (last: no
  blocker or major left after its fixes). C2 at 100,000 x 20: 1,143 s (stage A 2,133 s, bar
  900 s); 10,000 x 20 is unchanged at about 650 s (its time is in the path loop, which is
  stage C's). C1 pre-flight passed (`f2/c1b/`); the C1 brief is `f2/brief-c1-f2b.md`, run
  branch `claude/x141-c1-run-8` (frozen at bb54610e).
- Carry into the stage B PR (review minors on #1196's test fixes): the near-duplicate test
  docstring says the point "is counted as inexact" without asserting it; the X141-F1 replay
  checks the fixed point against the tolerance only (measured 0.93 of the slack); call the
  near-duplicate stall "observed". Pinned-test edits to note in the PR body: the additive
  basis range (now 120-140 MiB) and the selection-peak assertion (`prediction >= lasso`).
- Decision: Eric chose "Speed up all stages, document times" (2026-12-17 17:33Z). Stage C
  plan `f2/plan-stage-c.md` rev 4 passed plan review (three rounds): adaptive TMLE reads
  `Runtime.n_jobs`; nuisance fits, outer selections, and (pooled form) inner fold paths run
  in processes, sized by the memory budget; the docs state measured times. Code on
  cleverly-tmle `claude/x141-f2c` (from stage B).
- C1 for stage B passed (`f2/c1b/attribution.md`): all 52,400 replicates complete and
  matching, every row equal to stage A's; study moved: none. Stage C (`Runtime.n_jobs`) is
  done on cleverly-tmle `claude/x141-f2c` at a2a8ddeb after two Opus medium reviews; its bitwise
  shard matches stage B and its C2 times are in `f2/c2-stage-c.md` (10k cv 518 s to 237 s at
  n_jobs=4; 100k cv 954 s to 460 s).
- 2026-12-18 22:45Z (latest): part 2 MERGED (cleverly-tmle #1222; C1 verdict plans #1716, C2
  #1714). Part 3 C1 PASSED (plans #1710, `p3/c1-results.md`); next: merge main into
  `claude/x141-p3`, docs_impact, open the part 3 PR, merge on green. Then X141 is done except
  closing the row.
- 2026-12-18 20:40Z: part 2 code on cleverly-tmle `claude/x141-p2` at 2cbfdf0345 (docs
  for the program check added; PR body draft passes docs_impact). Eric chose "Check it when it
  runs" (16:07Z). C2 PASSED (`p2/c2-results.md`; 100k x 3 7.3x faster, 3.5 GB to 0.69 GB; 1M x 3
  completes in 1 h at 1.9 GB; no cell over its prediction). C1 (`p2/c1-results.md`, plans
  #1713): runner A all 5,600 keys match; runner B 6 keys off the declared rule, settled by 16
  reference reorderings (Opus review: no defect; amendment needs a held-out check). The
  held-out confirmation runner is requested (`p2/brief-c1-confirm.md`, results to
  `claude/x141-p2-c1-confirm`). Next: read it, write the C1 verdict, open the part 2 PR (note
  shared-test edits; Docs-waiver lines are in the draft). Committed Riesz artifacts moved by
  the seeding-only #1052 stay as committed (coordinator, 12-18). Part 3 still waits on its C1
  runner.
- 2026-12-18: part 2 on cleverly-tmle `claude/x141-p2` at 44ba04f62c. Reviews 4 and 5
  answered (`p2/impl-review-4.md`, `p2/impl-review-5.md`): 42 calibration records, the program
  measured alone (`program.jsonl`), checked when it runs (`riesz_memory.check_program`) rather
  than counted upfront; MARGIN 1.35, FACTOR 2.75. Eric's card on that choice is open; work went
  ahead on the recommended "Check it when it runs". Next: the confirmation review, then part 2's
  C2/C1 and PR. The m10 member cell (user-1500-theorem-m10) is not in the records (it ran past
  four hours). Part 3 (`claude/x141-p3` cf33e1d954) waits on its C1 runner, then its PR.
- 2026-12-18: stage B merged (#1206), stage C merged (#1207, aafe5f1d). Part 4 (X159-F5,
  projection basis copies) is PR #1209 (branch `claude/x141-p4`, reviews `p4/impl-review-*.md`),
  in CI; merge on green, then mark TRACKER 9e fixed.
- Part 2 (Riesz direct representer): plan `p2/plan.md` rev 4.1 merged (plans #1691). Code on
  cleverly-tmle `claude/x141-p2`: streamed solver (`riesz/_moments.py`,
  `min_distance.fit_members`/`fit_streamed`), one block pass for every member, streamed
  prediction and diagnostics; dense baseline `tests/unit/_riesz_dense.py` with golden records;
  tests `tests/unit/test_riesz_streamed.py` (122 tests, about 2 min on 4 workers). Every Riesz
  capability fit matches main to 4e-16. 100,000 x 3: 70 s, 0.67 GB (main 372 s, 3.41 GB).
  Implementation reviews 1 and 2 (`p2/impl-review-{1,2}.md`; library correct, tests only)
  answered (6b723dbfda; the loss-from-moments control is back, on the rounding bound).
  Note: the member fixture stays at n = 1,500; at n = 600 its cross-validated paths near the
  unbounded region take minutes in `coordinate_descent`'s `_finish` (main's code too).
- Part 2 step 2b (guard calibration) in progress: harness `tests/diagnostics/x141_riesz_memory/`
  (`cases.py` grid, `run.py` one cell per process, reading each stage fit's peak above entry by
  resetting `VmHWM`, `fit.py` the linear-program fit of the plan's term shape). Pilot (16
  cells): the shape fits every reading over 32 MiB within 1.5x. Grid of 34 cells: brief
  `p2/brief-calibration.md`, frozen run branch `claude/x141-p2-cal-run` (2161ec079d), records to
  plans `claude/x141-p2-cal-records`; runner requested from the coordinator.
- Part 3 (blip, SNMM): plan `p3/plan.md` rev 3.1 (`p3/plan-review-{1,2,3}.md`). Stacked solver
  on cleverly-tmle `claude/x141-p3` (`fluctuation/_stacked.py`; `target_prefix` calls it, no
  kron design). Implementation review 1 (`p3/impl-review-1.md`): no blocker; equivalent to the
  kron path on 9,000 fuzzed problems; its test gaps fixed in 9d31456e4c (1,500-problem seeded
  differential, line-search mutations). Carry into the guards: the stacked solve peaks at about
  13 `(r, n)` double arrays above its inputs (review minor 3), so `P_stack` is `13 q_t`, not `q_t`.
- 2026-12-18: part 2 implementation review 3 (`p2/impl-review-3.md`): 1 blocker, 4 majors. B1:
  the phase had no per-member accumulator and the LP could set exact terms below 1, so it
  under-predicted at 8 treatment levels (0.82 of the peak). Answered on `claude/x141-p2`
  b07793c9f0: accumulator and per-inner-fold triangle terms (one set for policies), exact terms
  floored at 1, a leave-one-cell-out margin, the stage history counted exactly, the preview and
  the fit reading one cache threshold (M1), the reference pages (M2), new tests (M3). Four member
  cells (6 and 10 levels, two shift policies) are added to `cases.py` (`MEMBER_CELLS`) and run in
  this thread; the runner's 34-cell records stay valid (the readings do not depend on the term
  shape). Release notes: none in progress for the next release; the PR body carries the note.
  Implementation review 4 follows the member cells.
- Part 3 StructuralNestedMean guard done on `claude/x141-p3` c6feef2be9:
  `longitudinal/_structural_memory.py`, larger of a draw phase and a band phase, calibrated on 46
  fits run in this thread (`tests/diagnostics/x141_p3_memory/structural.jsonl`; about 40
  CPU-minutes, so no runner): within 1.53x of every peak, margin 1.35, factor 1.75. Plan
  amendments: the J cells are dropped, because `StructuralNestedMean(n_jobs=)` starts no
  worker (`_regress` passes `n_jobs=1`; the docstring's "Workers for the nuisance fits" is
  wrong, a finding for the SNMM owner); `K = 2` is refused by the fold floor, so the cell is
  `K = 1`; a `blips` term was added (fitted 0).
- Part 2, 2026-12-18 later: runner records merged (plans #1701; 33 of 34 cells,
  `arm4-33614-theorem-m3` hit its 90-minute cap). First fit on those plus two member cells was
  loose (factor 6.25): a Riesz block never spans two inner folds, so below 64 MiB it holds one
  inner fold's rows. Fixed on `claude/x141-p2` 9bc9b82a1b; fit on 35 records: margin 1.4,
  factor 2.75. Member cells `user-1500-theorem-m6` and `-m10` still running in this thread
  (scratch, 4-hour cap; `appendix-m6` and `policy-33614-theorem-m2` done). Then: final fit,
  commit records and constants, implementation review 4, C2, C1 brief, PR.
- Part 3 guards done and reviewed on `claude/x141-p3` 269bc69075 (blip implementation review 1:
  1 major, answered; implementation review 2 of both guards: 4 majors, answered; confirmation
  pass: none left). SNMM: 54 fits incl. 90 blips over 40 columns and 64 regimens, band counts
  its curves, margin 1.35, factor 1.75; a test pins that `_regress` passes `n_jobs=1`, so
  tmle #1216 (X165, SNMM honours `n_jobs`) cannot merge after this without a worker term; if
  #1216 merges first, part 3 adds the term (share fitted from `--tree` cells) before its PR.
  Blip: pre-pass reads each node's stage-A LTMLE counts before any learner, node fits run no
  guard of their own; 86 fits from 5,000 to 300,000 units incl. late declared nodes (`[8]`,
  `[7, 8]` on 8 nodes), margin 1.35, worker share 0.1, factor 2.0. Records in
  `tests/diagnostics/x141_p3_memory/{structural,blip}.jsonl`.
- Part 3, 2026-12-18 later: docs of section 7 done (21bf6f84bd; settings.md waived, neither
  estimator has a study route). C1 harness `tests/diagnostics/x141_p3_c1/` (kron vs stacked,
  calibration on a unit permutation, field floors, near-tie and self-tie rules, three controls)
  passed design reviews 1-3 (third: no blocker; its major and minors answered in a0d2657022).
  C2 script `tests/diagnostics/x141_p3_c2/`; predictions and the ratio-bar amendment in
  `p3/c2-predictions.md` (the 50%/25% bars cannot hold while the K fold arrays remain; the bar
  is now "candidate below main at every node, ratio reported"). Frozen run branch
  `claude/x141-p3-run` = 727b72c529. Briefs `p3/brief-c1.md` (records branch
  `claude/x141-p3-c1-records`) and `p3/brief-c2.md` (fresh quiet container, records branch
  `claude/x141-p3-c2-records`); runners requested from the coordinator. Then: interpret, put
  C2 times into run-time-and-memory.md, the PR (add the SNMM worker term if #1216 merges first).
- Running jobs: part 2 member cell `user-1500-theorem-m10` in this thread (relaunched about
  11:23Z after a worker restart; `theorem-m6` done, 764 MB, 5,737 s).

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-07: claimed; X154 handed over the byte guard (X154-F1), F2 and F3.
- 2026-12-07: plan rev 1 written (part 1, adaptive TMLE).
- 2026-12-07: X159 routed X159-F5 (projection TMLE holds about nine basis copies) to X141 as part 4.
- 2026-12-07: plan review 1 (amend: 2 blockers, 7 majors); plan rev 2 remediates all of them.
- 2026-12-07: plan review 2 (amend: 1 blocker, 7 majors); plan rev 3 remediates them.
- 2026-12-07: plan review 3 (amend: 0 blockers, 2 majors); plan rev 4 remediates them.
- 2026-12-07: plan review 4 (amend: 0 blockers, 5 majors); plan rev 5 remediates them.
- 2026-12-07: plan review 5 (amend: 0 blockers, 1 major on LARS memory); plan rev 6 caps LARS at q steps.
- 2026-12-07: a default fit at n = 500, p = 14 stalls the lasso (rank-deficient Gram, q = 337, rank 307): one coordinate-descent fallback took 176 s and feature-sign (new and bcf54f01) did not finish in 15 min. Two fixes tried (LARS starts, Cholesky solves); a Fable medium plan for the solver was requested under the project's Fable exception. Captured problem: scratch `cd1.pkl` (not durable).
- 2026-12-07: Fable medium planned the solver fix (`solver-plan-fable.md`): semismooth Newton fallback, 64-step feature-sign cap. Implemented on the code branch (`da833a10`); the stalled problem solves in 0.24 s. Plan review 6 (2 majors: TSQR kept every row, tightness fixture never finished) remediated in rev 7.
- 2026-12-07: plan review 7 (amend: 1 major, last-resort SVD memory); fixed in code `ed2674ed` and plan rev 8.
- 2026-12-07: plan review 8: verdict implement (0 blockers, 0 majors); minors fixed, plan rev 9. Implementation review 1 started.
- 2026-12-07: implementation review 1 (changes requested: 3 majors, 6 minors, 4 nits) and X154's guard review (export `WorkingBasis`); all remediated in code `72027013`. X154's additive-basis cell (976 s library time) profiled: LU solves of the active block; the kept Cholesky factor (`a2564029`) cuts a selection from 199 s to 65 s.
- 2026-12-07: solver sources cited (references.md, adaptive-tmle.md, docstrings; LST Thm 2 for
  non-unique lasso, T13 for dependent columns).
- 2026-12-07: C1 design review 1 (amend: 2 blockers, 7 majors) remediated: hook compares values,
  refusals and completeness, saves mismatch inputs, counts solver paths; fast mutation test;
  plan section 5 and brief rewritten. Hooked-vs-unhooked smoke (2 replicates, `--fresh`): trial
  `python-rows` identical apart from `fit_seconds`, `truth_seconds`, `cell_seconds` (34 rows);
  hook summaries trial 34/34 and selective 4/4 complete, all match, largest coefficient gap
  1.1e-12, dictionary values exact. Implementation review 2 also showed hooked = unhooked on
  five scenarios including `h2_pooled`.
- 2026-12-07: implementation review 2 (2 majors, 3 minors) remediated at `777ea33a`.
- 2026-12-07: implementation review 4 approved; C1 design review 5 ready. C2 so far: n 600 x 10
  paired 5 times with `bcf54f01`: 6.9-7.5 s against 10.2-10.9 s, identical estimates (passes);
  n 1,000 x 20: 290 s, misses the 2 min bar. Profile: feature-sign steps 180 s of 309 (the
  factor's follow 89 s), Newton fallback 59 s, LARS starts 49 s. A step cap of 32 gave 307 s and
  16 gave 695 s (loaded), so remedy (iii) fails; (ii) cannot help, since LARS runs from the top
  of the path. Column removal moved to LAPACK `qr_delete` (`f05b5fe5`, about 3x faster there).
- 2026-12-09 (other subscription's thread): laptop C1 trial at `874e935c` (spooled-write fix
  #1087 and the hook-nesting fix) passed 47,600 of 47,600; selective reached 1,186 of 4,800.
- 2026-12-15: resumed in the cloud. Merged main; added the hook's `shard`, multi-directory
  `summarize` and `compare`; smokes match. C1 design review 6 (amend: 2 blockers, 3 majors)
  remediated at `5134d28c`; plans `tools/wait_run.py` now pushes at the deadline (review 6 B1:
  `--checkpoint-every 60` with `--max-minutes 50` never pushed mid-run in any brief).
- 2026-12-15: design reviews 7 (2 majors) and 8 (1 blocker: plans `.gitignore` drops `*.gz`, so
  checkpoint pushes need `git add -f`; 1 major) remediated; `wait_run.py` keeps its push clock
  across calls and starts no push in a call's last fifth. Docs build (`nox -s docs`) passes.
- 2026-12-16: design review 9 ready; six Sonnet runners ran C1 on `129134cb` (shards: trial
  `269815ae`, `a142a7f5`; selective `3ad2f716`, `4d13d237`, `aea76e7a`, `f9142c1d`). Both studies
  complete and match (`c1/cloud/*-summary.json`). Compare against main: trial 0 keys over
  tolerance; selective 86, attributed to main's drift by 50 hook-free refits at `5535a74b` and
  `129134cb` (`c1/cloud/selective-attribution.json`). Part 1: study moved: none.
- 2026-12-16: C1 recorded (plans #1646). Part 1 PR #1185 opened; main merged in (4 prose
  conflicts on the memory-guard pages); CI found 5 tests from main pinning A-TMLE internals
  (export roster, fit sites, divisions, seeding site), fixed by a single `fit_basis` site in
  `_working_basis` and updated pins. Green, merged as `f152f0ce`.
- 2026-12-16: F2 plan by Fable medium (two speed remedies had failed); plan reviews 1-5,
  verdict implement at rev 5. Review 2 found X141-F1 (feature-sign diverges on a singular
  active block and Newton starts from it), fixed in the F2 PR.
- 2026-12-16: stage A and X141-F1 implemented (`8ab50aa3`, `5fe99ecb`); implementation review 1
  (1 blocker: tier listing; 1 major: homotopy acceptance gates untested) remediated, review 2
  approve. C1 pre-flight (1-in-50 of both studies, run in the thread) complete and matching.
- 2026-12-17: F2 C1 in eight cloud shards: both studies complete and matching; selective rows
  identical to part 1's (the 86 drift keys of main again); 0 bails or fallbacks. C2 10k and
  100k x 20 measured; 100k profile meets stage B's gate.
- 2026-12-17: F2 PR #1196 merged after CI found four tests whose witnesses depended on rounding (fixed with forced or replayed witnesses, two Opus reviews) and one long docs paragraph.
- 2026-12-17: stage B code reviewed four times; C2 100k x 20 1,143 s; C1 pre-flight passed; stage B C1 brief written.
- 2026-12-17: Eric chose to speed up all stages and document times; stage C plan rev 4 passed three plan reviews.
- 2026-12-17: stage C implemented on cleverly-tmle `claude/x141-f2c` (two implementation reviews remediated); C2 `f2/c2-stage-c.md`: 10k x 20 cv 518 s serial, 237 s at n_jobs=4; 100k x 20 954 s / 460 s. Bitwise shard against stage B's pre-flight running.
- 2026-12-18: stage B C1 read: 8 shards complete and matching; rows equal stage A's; study moved: none (`f2/c1b/attribution.md`).
- 2026-12-18: stage C merged (#1207). Part 2 plan rev 4.1 merged (plans #1691); part 2 step 2 implemented on `claude/x141-p2`.
- 2026-12-18: part 2 review 2 answered; part 3 stacked solver reviewed (no blocker) and its test gaps fixed; part 2 calibration harness started.
- 2026-12-18: part 2 calibration pilot done; runner brief written.
- 2026-12-18: part 3 docs, C1 harness (three design reviews), C2 script and predictions, C1 and
  C2 briefs; run branch `claude/x141-p3-run` at 727b72c529.
