# X106 part L progress and handoff

Thread "Budget the assessment cache" (cmsg_01SGEzGjUnRawkmyRzYxJfL97YHyGx1hjCTeEoxpRQptSD).
Paused 2026-11-15 00:5xZ on Eric's usage stop; resumed 2026-11-18 00:13Z.

- 2026-11-18: code rebased on main 5d34744c; new witnesses 59/59; plan rev 4 then rev 4.1; design review round 4 READY.
- 2026-11-18: implementation review MERGE AFTER FIXES (`implementation-review.md`); all majors and minors remediated (see its Remediation section). Next: re-run budget module + targeted tests, docs build, acceptance M1-M7, PR.
- 2026-11-18: acceptance M1-M7 PASS at candidate 8934df03 (`acceptance.md`, `evidence/2026-11-18/`); cleverly-tmle PR next.
- 2026-11-18: #707 merged as 507f853f; post-merge M1 PASS. Part L done.

## State

- Plan: `comparison-plan.md` rev 3. Design review (`design-review.md`): round 1 REVISE (1-14),
  round 2 REVISE (15-21), round 3 REVISE (22-29: 1 major, 4 minor, 3 nit). All round 1-2 findings
  adopted in rev 3. Stage-0 inventory committed (`evidence/2026-11-15/stage0/`, 116 kinds).
- Code (WIP): cleverly-tmle branch `claude/project-thread-bqc5rh` at `4be311a2` (base main
  `b2cc2573`). `AssessmentCache` (dict subclass, `max_bytes`, `nbytes`, `pinned_nbytes`, `info()`,
  `evict()`, value-reference records, `__reduce__`/`__setstate__`, copies, overridden deleting
  methods) in `_assessment_cache.py`; marks (`note_fresh_entropy`, `note_learner_fit`,
  `note_parallel`, `recording_marks`, innermost-frame crediting) in `utils/random.py`, called from
  `fit_learner`, `map_parallel` and the entropy sites; the eviction rule `_cache_eviction_rule` at the
  end of `assessment.py` classifies in the cache only (round-3 finding 22's recommended route: no
  capability row changed); `check_max_memory_bytes(name=)`; result fields typed `AssessmentCache`.
  Smoke: evict + recompute bitwise on ordinary, drtmle, ctmle_ordered, ltmle, continuous_survival,
  known_score.
- Tests: `tests/unit/test_assessment_cache_budget.py`. Last full run before round-3 fixes: 52 of 57
  passed; the 5 failures were test-side and are fixed but not re-run (the re-run was cut by a
  container restart). Round-3 fixes 23 (alias rule), 24 (value references, deleting methods,
  eager `__setstate__`), 25 (atmle marker removed), 26 (`.fit(` site table) are in the code/tests,
  unverified.

## Next steps, in order

1. Re-run `pytest -q -n 4 tests/unit/test_assessment_cache_budget.py` (about 8 min on 4 cores;
   run in the background, the cloud box was OOM-killed once) and fix failures.
2. Write plan rev 4 adopting round 3: 22 (cache-only classification, plus an argument-carrying
   `assess` equality check and a roadmap note on the under-declared consistent-mechanism cost),
   23, 24, 25, 26, and nits 27-29 (define W4c = `test_every_stop_object_of_an_answer_belongs_to_the_fit`;
   exception-safe frames with a raising-member case; run W9b inside `test_capability_row_sweep.py`
   for all KINDS; name unguarded DR-TMLE and AdaptiveIPTW fixtures for the derived ratio; "declared
   refit at the baseline" wording; a thread-start scan). Ask for a round-4 confirmation review
   (Opus medium).
3. Open the plans PR (plan, reviews, stage 0, this file) and merge on plans-check green.
4. Targeted existing tests: `test_assessment_cache_keys.py`, `test_serialization.py`,
   `test_post_fit_assessment_battery.py`, `test_capability_row_sweep.py`, `test_assessment_contract.py`.
   Docs: `results-assessment.md` cache paragraph, `architecture-invariants.md` caching invariant,
   roadmap X106 (l); prose ledger; `nox -s docs`.
5. Implementation review (Opus medium), then acceptance runs M1-M7 per plan section 5 (harness as
   part A's), packet `acceptance.md`, cleverly-tmle PR, admin merge on green, post-merge M1.
