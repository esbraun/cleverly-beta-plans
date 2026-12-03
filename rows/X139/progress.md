# X139 progress

## Current state

- State: PR A on cleverly-tmle `claude/project-thread-fq426a` (head b2072995; b093ba00 adds a pre-existing Cox stall fix found by the perf pilot). Impl review A (READY AFTER FIXES) remediated in d6cbd7b2, except finding 3 (q = 1 score), which the narrow re-review (`impl-review-A2.md`, FIXES NEEDED: 1 major, 3 minor, 5 nits) caught along with a pre-existing memory gap (fitted models' baselines uncounted at the default 10 folds with several causes). All A2 findings fixed in ce1bb37f; 303 targeted tests pass; docs_impact passes; plan A3 and 4.0 amended.
- Branches: `claude/project-thread-fq426a` in both repos; runner results branch `claude/x139-equivalence-run` (plans).
- Open PRs: none on cleverly-tmle (opens after 5.1 and K1-K6).
- Running jobs: 5.1 equivalence slices (runner requested; brief `runner-brief-5.1.md`, candidate now b2072995 because the stall fix can move fits at rounding level; coordinator told). K1-K6 done (`evidence/perf/results.md`): all pass except K5 (threads 2.0-2.5x at 4 against 2.5x; GIL-held work), recorded for the implementation review.
- Open decisions: none.
- Next step: K1-K6 performance acceptance (`evidence/perf/perf.py`); read 5.1 `compare.json` when the runner reports; nox -s docs; open PR A; then plan PR B.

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
