# X139 progress

## Current state

- State: PR A on cleverly-tmle `claude/project-thread-fq426a` (head ce1bb37f). Impl review A (READY AFTER FIXES) remediated in d6cbd7b2, except finding 3 (q = 1 score), which the narrow re-review (`impl-review-A2.md`, FIXES NEEDED: 1 major, 3 minor, 5 nits) caught along with a pre-existing memory gap (fitted models' baselines uncounted at the default 10 folds with several causes). All A2 findings fixed in ce1bb37f; 303 targeted tests pass; docs_impact passes; plan A3 and 4.0 amended.
- Branches: `claude/project-thread-fq426a` in both repos; runner results branch `claude/x139-equivalence-run` (plans).
- Open PRs: none on cleverly-tmle (opens after 5.1 and K1-K6).
- Running jobs: 5.1 equivalence slices (runner requested; brief `runner-brief-5.1.md`, candidate d6cbd7b2). ce1bb37f changes no fit result below about 4M event rows at q = 1 (memory accounting, refusals, tests, docs), so the d6cbd7b2 candidate arm stands.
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
