# X106 L acceptance packet

Procedure template (`external-review/scaling-assessment-2026-11-14/review-procedure.md`).
Evidence: [`evidence/2026-11-18/`](evidence/2026-11-18/README.md), verdicts in its
`verdicts.json`; witnesses and their review in [`implementation-review.md`](implementation-review.md).

```text
Component / public entry point / owner:
  AssessmentCache (cleverly.assessment.AssessmentCache, the type of every result's
  assessment_cache): optional max_bytes budget, nbytes, pinned_nbytes, info() (CacheEntry),
  evict(); the eviction rule (_cache_eviction_rule in assessment.py) and the marks in
  cleverly.utils.random (fresh entropy, fit_learner, map_parallel), credited to the innermost
  computation. Owner: X106 part L thread ("Budget the assessment cache").
Baseline revision / candidate revision / evidence directory:
  5d34744c (main) / 8934df03 (branch claude/project-thread-bqc5rh) /
  rows/X106/L/evidence/2026-11-18
Claim: a memory budget that preserves every answer (equivalent implementation, opt-in budget)
Mode: E (bitwise). With no budget the cache files, returns and saves what main does; under a
  budget a dropped answer is recomputed bit for bit (W1), and pinned answers are never dropped.
Scope: every result type that holds an assessment cache; acceptance cells on the plan 5
  fixture (three-level point treatment, linear learners, no cross-fitting) at 10k, 100k, 1m.
  No default changed (the default is no budget).
Plan/design review: comparison-plan.md rev 4.1 after design-review.md rounds 1-3 (REVISE) and
  round 4 (READY). implementation-review.md: MERGE AFTER FIXES; 3 majors and 6 minors fixed
  (its Remediation section), W4 derived-ratio and ordered C-TMLE ratios deferred (see below).
Measurement: fresh subprocess per stage; baseline and candidate alternating with a recorded
  order seed; stage wall time of W by perf_counter; retained bytes by tracemalloc in separate
  runs (released when the cache is cleared after gc.collect()); RSS polled every 20 ms in the
  stage and over the process tree by the parent; t intervals on paired log ratios and on paired
  differences; pilot of 5 pairs sets n by the plan 2.2 rule.
Acceptance limits (fixed in plan 5): M1 candidate <= 64 MiB, pinned 0, reduction >= 100 MiB;
  M2 eviction frees >= 90%; M3 no-budget wall upper <= 1.05 (0.05 s floor); M4 1 GiB budget as
  M3 at 100k, descriptive at 1m; M5 10k wall upper <= 1.10 (0.05 s floor), RSS <= 1.05 (20 MiB
  floor); M6 descriptive; M7 bitwise outputs and key order.
Isolation: each record's cleverly.__file__ lies in its arm's worktree and its _cached sentinel
  matches its arm (6ea1d8f5 base, 5d82160d cand; they differ).                           PASS
Results (147 stage records, none failed, censored or guard-killed):
  M1 1m: baseline 152.6 MiB (12 entries) x3, candidate 45.8 MiB (2 entries, pinned 0) x3,
      identical across runs; reduction 106.8 MiB; counted 45.78 MiB vs traced 45.78 MiB     PASS
  M2 1m: evict() freed 152.63 of 152.63 MiB (99.999%)                                       PASS
  M3 100k, no budget: 25 pairs, ratio 1.012, upper 1.028 (base median 2.24 s)               PASS
  M4 100k, 1 GiB: 11 pairs, ratio 1.005, upper 1.032                                        PASS
     1m, 1 GiB (descriptive): 3 pairs, ratio 0.987 (upper 1.048); sizing 0.003 s per run
  M5 10k, no budget: ratio rule asked for > 30 pairs (0.23 s stage); the 0.05 s floor sized
      12 pairs: difference -0.017 s, upper +0.001 s (ratio 0.94, upper 1.002); stage RSS
      median ratio 0.99, worst difference 0.9 MiB                                           PASS
  M6 1m (descriptive): the second pass of the six elements() calls costs 2.13 s (median)
      under the 64 MiB budget (recomputed) and 0.0004 s without a budget (served)
  M7: 140 timed records at 2k, 10k, 100k, 1m (no budget, 1 GiB, 64 MiB): every returned
      report and the assess() report equal to the baseline's by pickle bytes; key order
      equal with no budget                                                                  PASS
  Witnesses: tests/unit/test_assessment_cache_budget.py 74 passed (1 min 52 s on 3 workers,
      was about 8 min); targeted keys, serialization, contract, refusal round trips and
      available-memory modules 226 passed; documentation API 281 passed; ruff, mypy, prose
      ledger clean. The capability-row sweep, the post-fit battery and the sensitivity
      summaries ran past 59% with no failure before the 2 h cloud limit stopped them; CI runs
      them in full on the PR.
Stage 0 at scale (descriptive, stage0_scale.jsonl): on the fixture each elements() request is
  counted at 32n bytes (16n for the plug-in representer at 1m), every other entry under 33 KB at
  100k and 1m; adaptive TMLE at 100k: 7 entries, 34 KB in all. The baseline M1 total (160.0 MB)
  agrees with the counted 160.1 MB.
Deviations:
  - M5 used the plan's 0.05 s floor with the same count formula on differences (part I's rule),
    because the ratio form asked for more than 30 pairs on a 0.23 s stage.
  - Stage RSS is polled in the stage process and over the tree by the parent, rather than by
    clear_refs/VmHWM; the cells' memory claims rest on tracemalloc (M1, M2).
  - Stage 0's W1 subset at two sizes was not run: the KINDS builders have fixed n. Row scaling
    is measured on the acceptance fixture above and bounded per answer by W4.
  - W4's derived-ratio and ordered C-TMLE nuisance-report ratios were not added: their arrays are
    a few thousand bytes at the fixture sizes, where tracemalloc noise dominates. Every evictable
    answer is still counted by the same walker, and W4's elements bound and its controls hold.
Shared-test edits: tests/unit/test_capability_row_sweep.py (the sweep asserts that no answer the
  rule allows records a mark, and that nothing is sized without a budget; assertions added only).
Studies: none (mode E).
Verdict: READY to merge.
```

Post-merge check (2026-11-18, main `507f853f` after #707, against `5d34744c`; the same stage.py
and run.py, records in `evidence/2026-11-18/postmerge/`): M1 baseline 152.6 MiB x3, main with a
64 MiB budget 45.8 MiB x3, byte-identical to the acceptance runs. PASS.
