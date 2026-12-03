# X139 progress

## Current state

- State: PR A merged (tmle #992). PR B on `claude/x139-pr-b` head a781ca20: main merged in with its refusals and underflow share ported; every plan 11.6 gate passes (`results-B.md`); review B3 READY AFTER FIXES (comments, a streamed-path test), fixed in a781ca20.
- Branches: `claude/project-thread-fq426a` in both repos; `claude/x139-pr-b` (tmle); results `claude/x139-equivalence-run` (PR A) and `claude/x139-pr-b-run` (PR B, f87d069f).
- Open PRs: tmle PR B (to open), plans results PR.
- Running jobs: none.
- Open decisions: none. Eric 12-03: no new rows after this one.
- Next step: open PR B, merge on green, close the row.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-03: claimed by thread cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv; diagnoses C-2 (prototype) and C-4 (guard arithmetic) confirmed; plan rev 1.
- 2026-12-03: rev 1 review IMPLEMENT AFTER FIXES (7 major); plan rev 2 remediates all findings.
- 2026-12-03: plan rev 2.1, 2.2 after reviews 2 and 3; plans PR #1303 merged. A1-A4, A6, A7 implemented and pushed.
- 2026-12-03: impl review A READY AFTER FIXES (1 major: nuisance term not an upper bound; 7 minor; 4 nits). All remediated in d6cbd7b2: nuisance term bounds fit growth (1-60 covariates, within 25% from 20), Cox refuses entry > time, user learners hold the learner lock in nuisance jobs, warning-order and n_jobs=3 tests, calendar-entry fit case, pilot recorded (`evidence/pilot.txt`). 5.1 runner brief written.
- 2026-12-03: narrow re-review A2 FIXES NEEDED (A2-1 major: fitted baselines uncounted, pre-existing at the defaults; A2-2 q = 1 score not addressed; A2-3 to A2-9 minors and nits). All fixed in ce1bb37f; the earlier "all 12 addressed" note was wrong about finding 3. Pilot rerun with one-row blocks; fit tolerances set at 100x.
- 2026-12-03: perf pilot (`evidence/perf/`): K1 Cox fit 20,000 x 101, base 15.8-19.2 s vs candidate 0.25-0.39 s (40-77x), traced peak 308 MB vs 197 MB; K3 default nuisance phase n 2,000 p 50, base 119-144 s vs candidate 8.1-8.6 s (about 14x). Repetitions stay at the plan's default (5, 3 at the large K1 cell).
- 2026-12-03: the pilot's default fits warned "did not reach a score" for CoxHazard('treatment') on both arms: a pre-existing stall without entry (halving slack below the likelihood's rounding at about 1,000 events; 12 inner fits in one K3 fit). Fixed in b093ba00 by applying review S2's whole-step rule to every fit; test with mutation; 380 + 627 + 279 targeted tests pass. 5.1 candidate moved to b2072995.
- 2026-12-03: K1-K6 measured (`evidence/perf/results.md`): K1 34-111x worst paired, traced peak 35-36% of base; K1b 300k x 501 in 26 s; K3 25x; K4 phases 0.42-0.89 of prediction; K6 1.02-1.23x; K5 short (worst 1.99x, median 2.30x vs 2.5x). Single-batch nuisance dispatch committed (cleverly-tmle 713f99fa); results unchanged.
- 2026-12-03: Review A3 remediated and GIL-bound Cox calls fixed (cleverly-tmle ed99e875; SciPy dsyrk wrapper copy and axis-0 cumsum held the GIL). K5 now passes: nuisance stage 2.69x, 2.53x, 3.08x; Cox-only stage 2.03-2.28x (was 1.35-1.64x); whole fit bitwise identical at n_jobs 1 and 4. 5.1 candidate moves to ed99e875.
- 2026-12-03: 5.1 first pass: no study regenerates. PR B exploration and walk design committed; plan rev 3 -> 3.1 -> 3.2 after plan review 4 (B3 prefix-sum score and B4 windows dropped; B2 streamed nodes on the C2 walker pattern).
- 2026-12-03: PR B B1-B8 implemented (tmle 7107cf3e..1207b1b9). B6 found and fixed: the dense walk held six node states (initial, rejected candidate and old direction kept alive), now four; a kept-block count smaller than a node's blocks walked that node whole at about four times the priced cost, now every node streams under a count; the `_prefix` censoring products were uncounted. Traced peaks at n 300 within 1.03-1.28x of the prediction (whole and streamed, p 2 and 50, block sizes 2^14, 2^17, default); kept-block price within bounds with a doubled-block mutation failing.
- 2026-12-03: PR A opened as tmle #992 after the 5.1 second pass came back clean. Implementation review B1 REVISE: guard picked the dense walk in a band, no learner lock on block threads, cost statement missing; fixed in bafdd454; re-review B2 READY, minors in 0749ea70. Study review B FIX FIRST (compare skipped integer count columns: fixed and rerun, still clean; L2s barely streamed at 2 GiB: 0.25 GiB; L3 rate from walk_node time; traced and untraced runs split; run script with killed markers; integer-grid rounding).
- 2026-12-03: PR A merged (#992). main merged into PR B (c6ae7384) with main's refusals and underflow share ported into the blocked walk; 262 targeted tests pass.

- 2026-12-03: PR B runs (runner, `claude/x139-pr-b-run`): equivalence clean, L1 0.56-0.72x base, L2 completes where base refuses, L2s bitwise equal at 0.25 GiB, L3 rate 1.03x of L1, L5 completes. L4 and L3 traced peaks 1.2x over the guard were the harness's wrapper holding the initial fit; list handover (2fa1d7ae) and rerun put every peak under its prediction. Review B3 READY AFTER FIXES, fixed in a781ca20.

