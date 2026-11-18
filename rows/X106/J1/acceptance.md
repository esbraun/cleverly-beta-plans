# X106 part J1 acceptance packet: SurvivalCTMLE candidate retention

2026-11-18. Verdict: **READY**. Every gate of [comparison plan rev 3](comparison-plan.md) passes,
every completed pair is bitwise equal, and the claim moves from "proposed optimization" to
"accepted" once the code PR merges.

- Baseline: cleverly-tmle `5d34744c` (main, the branch point).
- Candidate: `1da5f7dc` (branch `claude/project-thread-csqt70`).
- Reviews: [design review 1](design-review.md), [design review 2](design-review-2.md) (rev 3
  adopts its major as written, which it named as the condition for runs), and the
  [implementation review](implementation-review.md) (MERGE AFTER FIXES; the major and the minors
  fixed in `7b51ee42`, re-checked bitwise).
- Runs: a run-only runner thread under [runner-brief.md](runner-brief.md). Results are in
  `evidence/2026-11-15/results/` (`results.jsonl`, `stats.txt`, `environment.json`, logs).
- Machine: `nproc --all` 4, 16,473,760 KiB, thread variables 1. The sentinel diff was empty, and
  `isolation_ok` holds on all 99 records, with HEAD checked against the declared commits.

The gate figures below were recomputed by this thread from `results.jsonl` with `stats.py` and
`pscale.py`.

## Gates

| cell | metric | pairs | 95% bounds | rule | result |
| --- | --- | ---: | --- | --- | --- |
| primary, 100k | peak RSS, baseline / candidate | 8 | 3.62 to 3.65 | lower ≥ 1.5 | pass |
| time, 100k | fit wall, candidate / baseline | 8 | 1.047 to 1.073 | upper ≤ 1.15 | pass |
| small data, 10k | fit wall, candidate / baseline | 7 | 1.007 to 1.029 | upper ≤ 1.10 | pass |
| small data, 10k | incremental fit RSS, candidate / baseline | 7 | 0.152 to 0.156 | upper ≤ 1.05 | pass |
| capacity, 1m | candidate status | 2 runs | 920 s and 929 s, 3,484 and 3,532 MiB | completes inside 2,400 s and 12 GiB | pass; baseline memory-guarded at 12 GiB (censored) |
| p growth, 10k, T = 4 | candidate incremental fit RSS, S1 (p = 6) / S1p2 (p = 2), medians | 3 + 3 | 93.4 / 93.6 MiB = 0.998 | ≤ 1.25 | pass |
| wide, 50k, p = 6, T = 4 | candidate incremental fit RSS | 1 | 425.9 MiB against limit 487.0 MiB | ≤ 5 × S1 10k + 20 MiB, completed | pass (748 s, peak 709 MiB); baseline memory-guarded (censored) |

The pilots set N to 8 at 100k and 7 at 10k. The runner's driver first skipped the acceptance pairs
because of a parsing error in its own wrapper, then ran them with nothing else running. The pairs
counted are the acceptance pairs only.

## Descriptive cells

Peak RSS is the whole process, polled every 20 ms.

| cell | baseline fit s | candidate fit s | baseline peak MiB | candidate peak MiB |
| --- | --- | --- | --- | --- |
| 300k, 3 pairs | 227, 227, 220 | 247, 234, 240 | 5,634 to 5,649 | 1,182 to 1,204 (ratio 4.60 to 4.85) |
| S1 10k (p = 6, T = 4) | 147, 146, 146 | 155, 150, 152 | 4,547 to 4,551 | 361 to 364 |
| S1p2 10k (p = 2, T = 4) | 29.2, 28.6, 29.0 | 32.6, 31.7, 31.9 | 747 to 750 | 359 to 361 |
| S2 10k (5 selection folds) | 14.1 | 14.5 | 517 | 302 |

The `tracemalloc` runs give the same picture: S1 4.77 GB against 384 MB, S2 547 MB against
322 MB, and 100k 2.30 GB against 641 MB.

The candidate's memory no longer grows with covariates: at 10k it is flat from p = 2 to p = 6,
while the baseline grows sixfold. Time rises 4 to 10% where the hazard targeting is cheap, from
re-predicting each candidate's mechanisms out of cached fits (implementation review minor 2). The
1.15 limit is claimed at the probe's p = 2 (R2-8), and the S1, S1p2 and 300k ratios stay inside
it. A one-entry g2 memo could recover part of this cost; it is left as a possible follow-up.

## Semantics

- Same-pair digests are equal at every completed cell (`bitwise_all` true in every summary).
- W1 to W9 and W3c completed at both arms with equal digests.
- W7 records 6 unconverged candidate fits and W9 records 4, with identical warning text at both
  arms. W7's count is nonzero and larger, which shows the double count for a reused arm is kept.
- The spot replay of the 7 survival-ctmle study keys gives equal digests on every line, over
  estimates, fits, selection and warnings. No study moves, and none is regenerated.
- Fast suite: 82 targeted tests pass, the 14 new retention tests among them, with ruff and mypy
  clean on src.

## Claim

J1 cuts SurvivalCTMLE's retained memory with numbers bitwise unchanged:

- 3.6× at 100k (median peak 2,195 MiB to 604 MiB; fit 85.9 s to 91.0 s);
- 4.7× at 300k;
- the 1m fit completes in 3.5 GB, where the baseline exceeds 12 GiB;
- memory no longer grows with the number of covariates.

Time is 5 to 6% higher at 100k, inside the 1.15 limit. There is no guard: J1 removes the growth
instead of guarding it, and part J2 owns the part-J guards.
