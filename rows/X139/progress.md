# X139 progress

## Current state

- State: PR A implemented on cleverly-tmle `claude/project-thread-fq426a` (head d6cbd7b2): A1-A4, A6, A7 plus the impl-review A remediation (`impl-review-A.md`, READY AFTER FIXES; all 12 findings addressed). 280 targeted tests pass. Docs updated (technical reference survival + longitudinal, user guide exact times); docs_impact passes.
- Branches: `claude/project-thread-fq426a` in both repos; runner results branch `claude/x139-equivalence-run` (plans).
- Open PRs: none on cleverly-tmle (opens after 5.1 and K1-K6).
- Running jobs: 5.1 equivalence slices, runner brief `runner-brief-5.1.md` (base 628f4134 vs candidate d6cbd7b2); narrow re-review of the remediation.
- Open decisions: none.
- Next step: read 5.1 `compare.json`, regenerate any study the binary rule names; K1-K6 performance acceptance (`evidence/`); nox -s docs; open PR A; then plan PR B.
- Notes: if Cox or engine code changes after d6cbd7b2, the candidate arm of 5.1 reruns. `test_each_phase_stays_below_its_prediction...[three causes, restricted mean, cross-fitted, no block kept]` failed on main too when run first in a process (one-time allocations); fixed by a warm-up fit in `_measure`.

## Log

One dated entry per step, newest last.

- 2026-12-03: row opened by the scaling review thread; `scope.md` written.
- 2026-12-03: claimed by thread cmsg_01SGEzGjUnRawkmyRzYxJfL9FnsDQdXCWiidXRzGU7PBYv; diagnoses C-2 (prototype) and C-4 (guard arithmetic) confirmed; plan rev 1.
- 2026-12-03: rev 1 review IMPLEMENT AFTER FIXES (7 major); plan rev 2 remediates all findings.
- 2026-12-03: plan rev 2.1, 2.2 after reviews 2 and 3; plans PR #1303 merged. A1-A4, A6, A7 implemented and pushed.
- 2026-12-03: impl review A READY AFTER FIXES (1 major: nuisance term not an upper bound; 7 minor; 4 nits). All remediated in d6cbd7b2: nuisance term bounds fit growth (1-60 covariates, within 25% from 20), Cox refuses entry > time, user learners hold the learner lock in nuisance jobs, warning-order and n_jobs=3 tests, calendar-entry fit case, pilot recorded (`evidence/pilot.txt`). 5.1 runner brief written.
