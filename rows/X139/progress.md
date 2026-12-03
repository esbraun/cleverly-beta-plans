# X139 progress

## Current state

- State: PR A on cleverly-tmle `claude/project-thread-fq426a` (head ed99e875). Impl reviews A, A2 and A3 remediated (A3: `impl-review-A3.md`; fixes in ed99e875, which also makes the Cox internals GIL-free: NumPy matmul for the rank-k update, 1-D running sums over a transposed block). Likelihood and gradient bitwise unchanged from b2072995; information moves at rounding level (<= 4e-13).
- Branches: `claude/project-thread-fq426a` in both repos; runner results branch `claude/x139-equivalence-run` (plans).
- Open PRs: none on cleverly-tmle (opens after 5.1).
- Running jobs: 5.1 equivalence slices (runner on `claude/x139-equivalence-run`, base 628f4134 vs candidate b2072995, nearly done). Candidate must also run at ed99e875 (coordinator asked to relay; base outputs stay valid); compare base vs ed99e875 decides. K1-K6 all pass (`evidence/perf/results.md`; K5 at ed99e875 worst 2.53x, median 2.69x).
- Open decisions: none.
- Next step: read 5.1 `compare.json` for base vs ed99e875; regenerate any study the rule names; docs_impact and nox -s docs; open PR A; then plan PR B.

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
