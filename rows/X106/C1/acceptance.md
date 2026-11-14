# X106 C1 acceptance packet: continuous-time survival memory check

Procedure template of the [review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md),
for [comparison plan](comparison-plan.md) rev 2.2. Evidence: [`evidence/2026-11-14/`](evidence/2026-11-14/)
(scripts, `results.jsonl` final runs, `results-attempt1.jsonl` first runs on `8fd80b80`, logs,
`cells.json`, `check_cost.json`; file hashes in `evidence/2026-11-14/SHA256SUMS`).

```text
Component / public entry point / owner:
  C1 allocation preflight. ContinuousSurvivalTMLE.fit / fit_data / refit, CausalStudy with
  TimeToEvent(grid="continuous"), every refuter and assessment replay, continuous_truncation_curve.
  Owner: thread "Guard continuous-survival memory use" (Opus medium).
Baseline revision / candidate revision / evidence directory:
  ace81996 (cleverly-tmle main) / e2640ec8 (branch claude/project-thread-acmynv) /
  rows/X106/C1/evidence/2026-11-14. First attempt on candidate 8fd80b80 kept.
  Release PR #673 had not merged; if the rebase onto it touches src/cleverly/survival or
  study.py's continuous path, the 2k-8k and refusal cells are rerun before merge.
Claim: optimization acceptance (mode G guard; plus DR1, a bitwise release of a held array).
Mode: guard (G); DR1 equivalent implementation, bitwise.
Scope: assessment fixture (seed 20261114, J = 1, horizons 1 and 2, default Cox and propensity
  libraries, 3/3 folds) at 1k, 2k, 4k, 8k, 100k, 1m; witness fixtures J = 1 to 3, restricted
  mean, cross-fitting, factual tilt, truncation curve, band (fast suite). Machine: cloud class,
  4 vCPU, cgroup 14.34 GB, available_memory() 13.0 to 13.1 GiB, thread variables 1; Python
  3.13.14, NumPy 2.5.4, SciPy 1.18.1, scikit-learn 1.9.1.
Plan/design review: Opus medium, design-review.md: rev 1 REVISE (4 major, 6 minor, 3 nit), rev 2
  READY, rev 2.1 adds R1 to R4. Implementation review: implementation-review.md, merge after
  fixes (0 blocker, 0 major, 5 minor, 6 nit), all fixed in e2640ec8.
Measurement: fresh subprocess per run, PYTHONPATH=<arm worktree>/src with cleverly.__file__ and
  HEAD recorded (drive.py refuses a mismatch), sentinel hasattr(..., "max_memory_bytes") read back;
  flushed stage markers (start, import, fixture, check, fit_start, fit_end) with VmRSS; traced
  peak in a separate run (tracemalloc window opened after the data are built); untraced runs
  poll VmRSS every 50 ms (incremental = max minus VmRSS at fit_start) and read ru_maxrss.
  1k pairs alternate baseline/candidate. Concurrency: attempt 1 ran beside the implementation
  review's single test process; the final runs ran alone.
Acceptance limits (plan section 6): refusal within 5 s and under 1 GiB at 100k and 1m;
  2k/4k/8k must complete at the default budget with predicted >= traced, predicted/traced <= 1.10
  and incremental RSS <= predicted + 256 MiB; 1k incremental RSS ratio <= 1.05 (20 MiB floor);
  1k wall: added work below the 0.05 s floor (rev 2.2).
Results (final runs, e2640ec8):
  100k  candidate refused (ContinuousSurvivalMemoryError, predicted 949.7 GiB, phase walk, budget
        13.0 GiB) in 0.03 s (attempt 1, same code path), whole-process RSS 288 MB; baseline:
        source bound only (not run, as in the assessment).
  1m    candidate refused in 0.28 s, predicted 92.8 TiB, ru_maxrss 487 MB; baseline source bound.
  2k    M 1,193, 2 steps: predicted 410.46 MB, traced 406.27 MB (ratio 1.010); incremental RSS
        409.9 MB <= predicted + 256 MiB. Baseline completes, incremental RSS 448.5 MB (DR1 saves
        about 39 MB = 16 n M bytes).
  4k    M 2,454, 2 steps: predicted 1,674.2 MB, traced 1,669.8 MB (1.003); incremental RSS
        1,711.1 MB (<= 1,942.6 MB). Baseline 1,865.8 MB.
  8k    M 4,828, 1 step: predicted 6,572.8 MB, traced 6,567.9 MB (1.001); incremental RSS
        6,570.5 MB. Baseline 6,570.6 MB (one step, so DR1 frees nothing).
  1k    5 pilot pairs: wall log-ratio mean -0.007, SD 0.097 (attempt 1: +0.022, SD 0.177): the
        sizing rule needs more than 30 pairs, so the paired wall claim is REVISE and is replaced
        by the direct measure: the check costs 0.16 ms median, 0.27 ms p99 (2,000 calls,
        check_cost.json), 0.02% of the 0.8 s fit and 0.3% of the 0.05 s floor. Incremental RSS:
        pilot ratio 1.005, SD 0.034; every pair differs by less than 6.5 MB, inside the 20 MiB
        floor, so the limit holds without a sized run.
  Every run completed or refused as intended; no retries, timeouts or failures.
Semantics: fast-suite witnesses (tests/unit/test_continuous_survival_memory.py, 19 tests): upper
  bound and <= 1.10 on 4 fit fixtures and the truncation curve (all steps >= 2), per-phase upper
  bounds, two mutation controls, refusal at budget - 1 and completion at budget and budget + 1, no
  nuisance fit on refusal, default budget and both override directions, replay reuse (refit,
  truncation curve, refute), facade spelled call bitwise-reproduces the study, unrelated refusals
  unchanged, bitwise-unchanged results with a huge budget, constants pinned. 225 continuous-
  survival and sweep-coverage tests pass. Study impact: none regenerated (G; DR1 bitwise).
  Registered cells (cells.json): 1k cells 0.19 to 0.20 GB per fit; 4k reported cells 2.91 GB
  (M up to 3,001 in other draws: about 2.93 GB, 3.1 GB with S's array), so a rerun declares at
  most 3 jobs on the cloud class and 8 locally (sent to X6).
Library/native decision: none; utils.memory.available_memory() reused, arithmetic prediction.
Verdict per component: C1 guard READY. DR1 release READY. 1k wall claim: READY under rev 2.2's
  direct measure; the paired form stays REVISE (recorded, not hidden).
Rollback / follow-up owner, trigger and next checkpoint: revert the commit, or pass a large
  max_memory_bytes. Owner this thread until merge, then X106. Trigger: a reported false refusal
  (a request the baseline completes). X6 PR A adds its dense (2,n,M) ratio array to the model if
  C1 merges first. Post-merge: rerun the 100k refusal and the 4k completion once on main.
```
