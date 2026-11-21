# X106 G5 acceptance packet

Owner: thread "Bound refuter memory and add refit preview". Plan: `comparison-plan.md` rev 4.
Candidate: cleverly-tmle `claude/x106-part-g5` at `a288fdbf8` (implementation `69a39e3cd` plus
the [review fixes](implementation-review.md)). Baseline: `claude/x106-part-g3` at `27ddaf49b`.
Container: 4 cores, threads pinned to 1, nothing else running. Harness and records:
`evidence/2026-11-20/` (`harness/measure.py` builds each cell; `drive.py` runs one fresh process
per arm in a seeded random order; `analyze.py` is the plan 2.2 paired log-ratio t-interval and
count rule).

Every pair of every cell below printed bitwise-identical refutation values and standard errors on
both arms (`values_sha`).

## Counted results (100k)

Speedup is baseline time over candidate time for the refute stage. Each counted cell used the
count from the plan 2.2 formula on its own 5-pair pilot (`pilot-*.jsonl`, pair ids 0–4), with
fresh pair ids from 100 on.

| item | cell | pilot speedup (lower 95%) | count rule | pairs | speedup | 95% interval | rule | result |
| --- | --- | --- | ---: | ---: | ---: | --- | --- | --- |
| G5c `future_treatment` control without a band | C (`main-C.jsonl`) | 11.70 (10.51) | 7 | 7 | **12.38** | **10.74** to 14.27 | lower ≥ 5.0 | **PASS** |
| G5e longitudinal plasmode law built once | EL (`main-EL.jsonl`) | 1.77 (1.72) | 7 | 7 | **1.711** | **1.657** to 1.767 | lower ≥ 1.4 | **PASS** |
| G5e clustered plasmode members computed once | EC1k, 1,000 clusters (`main-EC1k.jsonl`) | 1.35 (1.19) | 12 | 12 | **1.336** | **1.233** to 1.448 | lower ≥ 1.10 | **PASS** |
| G5g refits of a banded fit drop the band | G, ate/rr/or (`main-G.jsonl`) | 18.14 (16.71) | 7 | 7 | **16.95** | **15.29** to 18.80 | lower ≥ 5.0 | **PASS** |

## Controls and nonregression

The nonregression limit is a candidate/baseline time ratio with upper 95% bound at most 1.10
(speedup lower bound at least 0.909).

| control | cell | pilot count rule | pairs | candidate/baseline | upper 95% | result |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| iid plasmode (no clusters) | ECiid, 100k (`main-ECiid.jsonl`) | 57 | 57 | 0.985 | **1.006** | **PASS** |
| one-estimate TMLE refits (no band) | G1, 100k (`main-G1.jsonl`) | 9 | 9 | 0.971 | **1.013** | **PASS** |
| G5c at 10k | C (`nonreg10k-C.jsonl`) | — | 7 | 0.127 | 0.157 | **PASS** |
| G5e longitudinal at 10k | EL (`nonreg10k-EL.jsonl`) | — | 7 | 0.587 | 0.663 | **PASS** |
| G5g at 10k | G (`nonreg10k-G.jsonl`) | — | 7 | 0.098 | 0.107 | **PASS** |

The iid pilot (`pilot-ECiid.jsonl`, 5 pairs) had an upper bound of 1.145, so the count rule set 57
counted pairs; the counted cell passed. The 10k cells used 7 pairs, the minimum, since each
candidate was several times faster.

## Descriptive

- EC10k, 10,000 clusters (`desc-EC10k.jsonl`, 5 pairs): speedup 2.89 (2.44 to 3.42).
- ELF, the EL call through `result.diagnostics.refute` (`desc-ELF.jsonl`, 3 pairs): baseline
  20.0 to 21.9 s, candidate 12.1 to 13.0 s, speedup about 1.7, the same as the direct call. The
  facade no longer adds a second law build on either tree.

## Witnesses

`tests/unit/test_refuter_input_reuse.py`: 27 passed, 1 skipped. They cover the band-free
future-treatment control (G5c), the learner clauses including a structural continuous control
(G5b), the longitudinal law built once and the static-regimen shortcut (G5e), the clustered
members with permuted labels (G5e), and bandless refits for point TMLE and a held learned rule
(G5g), each with values equal to the old path.

## Deviations

1. The G5g witnesses use `dummy_outcome` as the generated test. It runs the same
   `_empirical_draw` path as the plan's named test.
2. No witness shows a refit value that moves when the band is dropped. The acceptance pairs
   compare every refit value bitwise instead, and all were equal.
3. The clustered equality witness compares values at the truth level; the acceptance pairs check
   every reported value bitwise.
