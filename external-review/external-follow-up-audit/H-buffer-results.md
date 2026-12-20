# H · Live mediation buffers at 100,000 × 20

**Neither L0 observation supports a new [§7 copy finding](../external-follow-up-audit.md#7-lens-c-scale-appropriate-to-each-method).** Each trace peaked below the bytes required for nine independent, newly allocated, fully traced designs. Only interventional mediation also fell below the corresponding floor for nine baseline blocks. The number of smaller blocks in incremental mediation remains unresolved beyond the observed lower bound. These results do not reconstruct ownership at the original RSS peaks or clear CatBoost.

## Evidence and controls

Static review of [the brief](briefs/H-buffer.md), [observer](probes/H1/buffer.py) and deposit `c48ef193325dbeb48f398ac09d7eda9ec003f63a`. The [worker](runs/wave-scale-buffer.txt) used plans `7c80c675205b22181127bc3906c55bc72f07fcdb` and library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, Debian 12, CPython 3.13.18, NumPy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, eight CPUs and six one-thread settings. The coordinator verified the four packets. Each command produced configuration, observation and done, with zero status and GNU time exit and empty stderr. Process accounting includes the observer and is excluded from the timing ladder.

The [control](runs/H-ladder-2/buffer-control.jsonl#L2) passed the [prespecified checks](probes/H1/buffer.py#L181-L235).

- A Fortran-order copy beside input and view aliases, a partial copy, reversed rows and unrelated values yielded one extra baseline owner and one complete design. Adding a copy with one changed mediator value raised the baseline count to two while complete designs stayed at one.
- Eight additional C-order copies beside the original independent copy gave nine baseline owners, nine full designs and nine identical designs. The NumPy tracing domain contained nine allocations of exactly 18,400,000 bytes. The weak references expired without forced collection after the candidates were removed. Live traced bytes fell below one design.
- Nine successive allocations released one at a time yielded a maximum of one design and a peak of 18,505,285 traced bytes. The observer distinguished simultaneous ownership from cumulative allocation.

## Matching the two cold inputs

The [original inputs](probes/H1/ladder.py#L104-L153) use seed 7319, 100,000 rows, 20 numeric baseline columns W, binary treatment A, binary intermediate confounder Z and one continuous mediator M. Both routes use two folds, one job and L0 logistic and least-squares learners on the first five supplied columns. The incremental route uses odds multipliers 0.5 and 2. Each process ran one untimed first estimate with a learner-call ledger in place of the timer. There was no preview, warm repeat or post-fit call.

The [reference and observation gates](probes/H1/buffer.py#L237-L300) check the original cold record, exact planned count, environment, sequence of learner fit types and shapes, total learner calls and largest supplied matrix. Both routes matched 20 fits and a largest supplied matrix of 100,000 × 23. Training gathers were 50,000 rows. Both records show two fold entries and returns, one targeting return, one result return, matching learner entries and exits, and no recorded warning.

| Observation | [Interventional, med](runs/H-ladder-2/buffer-med.jsonl#L2) | [Incremental, imed](runs/H-ladder-2/buffer-imed.jsonl#L2) |
|---|---:|---:|
| Learner calls / returns | 58 / 58 | 54 / 54 |
| Fold line events | 136 | 124 |
| Incremental pseudo-outcome line events | — | 93 |
| Arm-design returns / buffer rewrites via `at` | 11 / 48 | 9 / 36 |
| Largest observed baseline / design / identical group | 2 / 1 / 1 | 2 / 1 / 1 |
| Peak traced bytes | 133,852,184 | 161,642,324 |
| Traced bytes at return, result still live | 76,826,325 | 99,234,613 |
| Room for nine baseline blocks, 144,000,000 bytes | No | Yes |
| Room for nine full designs, 165,600,000 bytes | No | No |

The [observer](probes/H1/buffer.py#L48-L150) matches contiguous float64 matrices in either orientation against the original columns in row order, excludes input-sharing allocations and counts at most one match per owning NumPy root per event. The three maxima are nested, can occur at different events and cannot be added.

- Both baseline maxima occurred at [`fit_fold:307`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_nuisance.py#L296-L319). They were the estimator's 16,000,000-byte `data.covariates` and the 16,800,000-byte `mw` with M preceding W. The two [estimator frames](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/mediation.py#L1134-L1144) were at lines 1143 and 1137 respectively. These are library arrays. The fold releases `mw` before constructing later arm buffers.
- The first maximum for a complete design was [`arm_design` returning at line 182](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/estimators/_mediation_nuisance.py#L180-L235) on both routes. One 18,400,000-byte owner held zero A, observed Z, M and W. The largest same-pattern group was also one. The library rewrites this buffer for successive predictions. Repeated calls cannot be counted as retained copies.

These event maxima are **lower bounds**. The independent allocation high-water mark spans study construction through estimate return, after the input frame was created. It includes observer allocations and other tracked objects. Both peaks can accommodate the witnessed payloads. Even between events the combined fully traced payload of nine independent full designs would exceed either peak. The incremental trace exceeding the smaller floor supplies no affirmative evidence of nine W copies.

## What remains open

Retain the [L0 ladder](H-L0-results.md#assessment-against-7) for the original resource measurements. The [med cold rise](runs/H-ladder-2/med-L0-100000-20.jsonl#L3) was 149,594,112 bytes (8.130 design units) and [imed](runs/H-ladder-2/imed-L0-100000-20.jsonl#L3) was 167,923,712 (9.126). At the highest absolute RSS the respective ratios were 2.118 and 5.243. These rises can include temporary arrays, model work and allocator effects. The instrumented calls ran separately, so subtracting traced bytes from the original RSS increases would not isolate native memory.

The [same-size L1 cells](runs/H-ladder-2/summary-L1.jsonl#L24-L25) rose by 453,316,608 and 433,577,984 bytes cold. Neither had this ownership observer. The [earlier controls](runs/H-ladder-2/controls.jsonl#L11-L14) saw two extra baseline blocks at learner entry on different 12k × 100 inputs. They do not settle the [L1 signals](H-L1-results.md#interpretation-and-limits), including the smaller incremental case with persistent warm rises. [X162-F2](../library-audit-2026-12-06/findings/X162-F2.md) concerned a different natural-effects ladder with five mediators and ten folds. This check cannot replace it.

The hook samples selected Python events, direct locals and selected fields. It can miss short-lived arrays, nested or packed storage, noncontiguous, reordered or split layouts and work on other threads. External or untracked native allocations escape the trace bound. Tracing itself can alter lifetimes. Exact copy counts at the original RSS peaks, guard behavior, thread enforcement, other sizes, statistical validity and interval coverage remain outside this evidence.
