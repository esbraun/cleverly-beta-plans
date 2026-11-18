# X106 C2 acceptance packet: block walk and event-support grid (in-thread cells)

Procedure template of the [review procedure](../../../external-review/scaling-assessment-2026-11-14/review-procedure.md),
for [comparison plan](comparison-plan.md) rev 2.2. Evidence: [`evidence/2026-11-18/`](evidence/2026-11-18/)
(harness, `results.jsonl`, logs, sizing and verdict scripts with their outputs, replay rows; file
hashes in `evidence/2026-11-18/SHA256SUMS`). The 16k to 1m cells, the C2b on/off pairs and the
full section 7 replays go to runner threads ([runner-briefs.md](runner-briefs.md), R1 to R6).

```text
Component / public entry point / owner:
  C2a block-chunked targeting walk and C2b event-support grid. ContinuousSurvivalTMLE.fit /
  fit_data / refit, CausalStudy with TimeToEvent(grid="continuous"), refuter and assessment
  replays, continuous_truncation_curve. Owner: thread "X106 part C2" (Opus medium).
Baseline revision / candidate revision / evidence directory:
  5d34744 (cleverly-tmle main) / 0a312ae (branch claude/project-thread-jlc6ss) /
  rows/X106/C2/evidence/2026-11-18. Section 7 replays ran on d7c43b3; 0a312ae changed only the
  determinism probe, the overflow check's memory and the stratified tables (review findings 1-3),
  none of which moves a shipped-learner risk result.
Claim: optimization acceptance. Risks with shipped learners bitwise; restricted means discrete
  outcomes exact and floats within 1e-8 relative (R-2.2c); every scheduling choice bitwise.
Scope: assessment fixture (bench.py, seed as C1, J = 1) at 1k, 4k, 8k; 8k with no block kept;
  50 keys of both_cf_1k and 200 of functionals_cf_1k. Machine: cloud class, 4 vCPU,
  available_memory() 13.09 GiB, thread variables 1; Python 3.13.14, NumPy 2.5.5, SciPy 1.18.1,
  scikit-learn 1.9.1. Nothing else ran during the timed cells.
Plan/design review: comparison-plan.md revs 1-2.1 (earlier reviews); rev 2.2 (section 11)
  re-reviewed by Opus medium: R-2.2a accept, R-2.2b accept with revised reasoning (applied),
  R-2.2c accept on the condition that key 176 replays bitwise with one block (met, below).
  Implementation review: implementation-review.md, merge after fixes (findings 1-4 and 6 fixed in
  0a312ae, 5a-5c recorded).
Measurement: fresh subprocess per run (drive.py checks cleverly.__file__ and HEAD per arm),
  VmRSS stage markers, incremental RSS = peak minus VmRSS at fit_start, ru_maxrss; pairs
  alternate, baseline first. Pilot 5 pairs per size; acceptance pairs sized by plan 2.2's
  formula (size_c2.py: 7 at every size and metric).
Acceptance limits (plan section 6): output hash equal in every pair; 1k wall upper 95% bound
  <= 1.10 (0.05 s floor) and incremental RSS <= 1.05 (20 MiB floor); 4k and 8k wall <= 1.10 and
  incremental RSS at least 1.5x lower (upper bound of candidate/baseline <= 0.667).
Results (acceptance, 7 pairs each, accept_c2.txt; medians baseline -> candidate):
  1k  hashes equal 7/7. Wall 0.58 -> 0.53 s, ratio 0.927 (upper 0.957). Incremental RSS
      109 -> 48 MiB, ratio 0.438 (upper 0.469). PASS.
  4k  hashes equal 7/7. M 2,454. Wall 17.1 -> 10.2 s, ratio 0.598 (upper 0.605). Incremental
      RSS 1,629 -> 488 MiB, ratio 0.300 (upper 0.301). PASS.
  8k  hashes equal 7/7. M 4,828. Wall 59.7 -> 32.1 s, ratio 0.537 (upper 0.544). Incremental
      RSS 6,265 -> 1,839 MiB, ratio 0.294 (upper 0.294). PASS.
  8k with no block kept (one run): 41.7 s, ru_maxrss 266 MiB, hash equal to the baseline.
  Every run completed; no retries, timeouts or failures.
Section 7 replays (in-thread):
  Risks, 50 keys of both_cf_1k: every hash equal (bitwise).
  Restricted means, replicates 0-199 of functionals_cf_1k: every status, step, halving,
  convergence flag, frozen, bounded and off-grid share equal; 135 of 13,134 floats above 1e-12
  relative on six keys, largest 1.6e-9 (key 176). Key 176 with one block (--one-block, grid on
  and off) is bitwise equal to the baseline, so the difference is the block size's BLAS
  summation order (R-2.2c). Within 1e-8: PASS.
Section 7 full replay (runner R6, evidence/2026-11-18/r6/, candidate 0a312ae):
  Risks, 50 keys: every hash equal. Restricted means: baseline instrumented over all 14,780
  keys, candidate on 340 (replicates 0-199 plus every key with a margin below 1e-9). Every
  status, step, halving, convergence flag, frozen and bounded share equal; no discrete outcome
  moved. Against R-2.2c's 1e-8: every key with margin >= 1e-9 is within (largest key 176,
  1.6e-9). One near-threshold key exceeds it: key 10961 at 3.0e-8, counted under M1 (b). At
  0a312ae with one block it replays bitwise equal to the baseline, and with the default blocks it
  reproduces the runner's numbers (r6-followup/), so like key 176 the difference is the block
  size's summation order. (The R6 brief still quoted 1e-12; R-2.2c sets 1e-8.) PASS.
Scale cells at 4a8427d (runners R2 and R3, evidence/2026-11-18/r2-r3-summary.md):
  100k (R2): completed in 1.79 h against the 10 h limit; ru_maxrss 9.82 GB against 13 GiB;
  walk 9.55 GB against 9.05 GB predicted (limit x1.15, 10.40 GB); 1 step, 4 halvings. Convergence
  and finite estimates are inferred, not read from the record: the loop exits only on
  convergence, 500 iterations, 1,000 halvings or a step below 1e-8, and none of the last three
  holds after 1 step and 4 halvings. PASS.
  300k (R3): censored at the 6 h stop. Memory passes where measured: walk 9.11 GB at the end of
  pass 0 against 8.78 GB predicted (+3.8%), nuisance and initial below prediction. Time does not
  finish: pass 0 took 4,764 s and the first step pass was still running after 14,570 s. That
  is the per-cell cost model (R-2.2h), not block overhead: a pass costs about n x M cells (M
  179,956 here, 59,980 at 100k), 9x the 100k pass, and the 100k step-pass rate predicts about
  16,000 to 20,000 s per step pass here (extrapolation). A 300k claim needs C2c's threads or a
  longer limit; it is a scale cell, not a merge gate.
C2b on/off ratio (runner R5, rows in evidence/2026-11-18/results.jsonl, analyse_c2b.py,
  size_c2b.py; results.jsonl now also holds the runner rows, and SHA256SUMS lists its current hash):
  8k pilot ratio 1.27, sized above 30 pairs: REVISE at 8k, limit unchanged. 32k pilot 1.364
  sized to 8 pairs; acceptance ratio 1.399, lower 95% bound 1.359 against 1.25, all 16 outputs
  hash-equal and completed: PASS at 32k. (A worker restart interrupted the 32k pilot at 5 of 10
  runs; the other 5 ran from the log.)
Semantics: fast-suite witnesses tests/unit/test_continuous_survival_blocks.py (about 48 tests:
  bitwise against a verbatim dense reference, schedule/budget/block-size invariance, ladder
  against the dense loop, grid and overflow witnesses with mutation controls, determinism probe,
  refusal order) and test_continuous_survival_memory.py (per-phase upper bound and 1.10
  tightness on the walk and final phases, nuisance 1.25, overflow-check and stratified-table
  terms, mutation controls). Targeted survival, memory, refute and documentation tests pass.
  Study impact: none regenerated (risks bitwise; restricted means within the revised tolerance).
Library/native decision: none.
Verdict per component: C2a READY and C2b READY on the in-thread cells. The 100k primary claim
  (R2) and the C2b on/off ratio (R5) are runner cells and decide the row's scale claim, not merge.
Rollback / follow-up owner, trigger and next checkpoint: revert the PR. Owner this thread until
  merge, then X106. Trigger: any risk replay hash that differs from main, or a restricted-mean
  discrete outcome moving away from a threshold. X6 PR A: whichever merges second ports the
  other. C2c (threads) is a second PR. Post-merge: rerun the 4k pair once on main.
```

Post-merge check (2026-11-18, cleverly-tmle main `543c874`, with C2a, C2b and C2c;
evidence/post-merge/results-4k.jsonl): 4k, three one-thread runs and one four-thread run, all
completed with the baseline's hash `6f5b837a0dd4`. One thread 11.2 to 13.0 s and 483 MiB
incremental RSS (acceptance median 10.2 s, 488 MiB; walls on a different cloud box, not a
timing claim); four threads 8.4 s, 565 MiB.

## C2c (threads), cleverly-tmle #713

R7 pilot 1 (32k, 5 pairs, `c3d8a8e`; evidence/c2c/r7-summary.md, results.jsonl): output hashes
equal in all 10 runs. One thread over four: ratio 1.51, pilot lower 95% bound 1.49, which by the
plan's rule would have set the threshold at 1.45. The brief's fixed 2.0 claim contradicted plan
section 6 (DR11: the threshold is fixed from a pilot), so it is withdrawn, not missed. Memory:
four-thread final passes read 1.14 to 1.33 times the prediction (one thread 1.08).
evidence/c2c/arena-16k/ traced it to per-thread malloc arenas holding freed kept arrays; #713
`4e6e0cf` writes each step into the kept block's arrays (16k four-thread last pass 1.03 of the
prediction, flat over 15 passes, hash unchanged). R7 continues from pilot 2 on `4e6e0cf`
(runner-briefs.md R7). Opus review of the revision: READY (Q1 threshold, Q2 code), minor
findings adopted. At about 1.5 times, threads alone do not bring the 300k step pass (line above)
within a 6 h budget.

R7 result (cleverly-tmle main `543c874`; evidence/c2c/results.jsonl, r7-threshold.txt,
accept_r7.py; plans #718). Pilot 2, 5 pairs: ratio 1.53, lower bound 1.507, so `T = 1.50`
(pilot 1 would have given 1.45, so the memory fix cost no wall time). Acceptance, 7 pairs: all 14
runs completed with equal hashes; medians 638 s on one thread and 411 s on four; ratio 1.5475,
lower 95% bound 1.490. **Ratio claim NOT MET** (short of `T` by 0.01). **Memory PASS**: every
pass 1.061 to 1.075 times the prediction, fit totals 1.071 to 1.078 (limit 1.15). **n_jobs
invariance PASS.** The registered `T` stands: no rerun and no lower threshold after the
acceptance pairs. C2c ships as results-invariant threads with a measured, unclaimed speedup of
about 1.5 times on four threads at 32k. No page in cleverly-tmle claims a speedup for `n_jobs`
(checked on main), so nothing is retracted. A later speed claim needs a new pre-registered cell
on changed code, for example the per-worker preallocated buffers that plan 2.10 describes and the
implementation does not yet use.

