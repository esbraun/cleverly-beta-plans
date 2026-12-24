# X321 progress

## Current state

- State: done and reviewed. Study D ran, passed and is registered. cleverly-tmle PR 1307 is open.
- Next step: fix any red CI job, merge PR 1307 as a merge commit, run `close-row X321`, and delete `claude/x321-default-level-s1`
  and `-s2` in cleverly-tmle and the two `-ckpt` branches here.
- Open decisions: none.
- `python -m tests.docs_impact` needs waivers for six pages: `api/plotting.md`, `development/pull-requests.md`,
  `development/testing-strategy.md`, `user-guide/assessment.md`, `plots.md` and `refutation.md`.
- If the study is held up for more than two days, the code part merges alone (plan section 8).

For the implementer:

- [evidence/repro.py](evidence/repro.py) shows every fault and should read differently after step 1. It holds the
  fits for the witnesses of plan section 4.
- [evidence/size.py](evidence/size.py) gives the pass probabilities of study D. The design test replaces it, with the shipped interval rules.
- An E-value report is cached on the fit, so each `alpha_sig` needs a fresh fit in a test.
- The strata of an E-value by stratum must be among the covariates.

## Log

One dated entry per step, newest last.

- 2026-12-23: row opened.
- 2026-12-23: finding rechecked at `6a08da3d` and plan rev 1 written.
- 2026-12-23: review 1 fixed in plan rev 2; study D resized to 20,000 draws; X326 opened.
- 2026-12-23: review 2 found no blocker or major; its minors are fixed in plan rev 3. Handoff written.
- 2026-12-23: implementation phase claimed by its thread.
- 2026-12-23: scope A, B, C and E implemented; implementation reviews 1 and 2 closed.
- 2026-12-23: study D declared. The pilot was extended for S5 and S7, the size stays at 20,000 draws, and the design review is closed.
- 2026-12-24: study D merged and registered, .95 added to every rule, docs updated, reviews 3 and 4 closed, PR 1307 opened.
