# X405 progress

## Current state

- State: plan rev 1 reviewed, amendment needed.
- Branches: none.
- Open PRs: none.
- Running jobs: none.
- Open decisions: review the additional four-cluster prerequisite and the reading of withheld intervals.
- Next step: amend [plan.md](plan.md) for the major in [independent-plan-review.md](independent-plan-review.md). The reviewer then reads the amendment only.

## Log

- 2026-12-30: row opened.
- 2026-12-31: reproduced both L4 stops at 0f6148eb. X368 already converts configuration sets. Saved the reader prototype, per-parameter checks and the registry timings in probes/. No study rerun or library edit.

## Reproducing the checks

From the directory containing both repositories, set PYTHONPATH to absolute tmle/src and tmle in that order.
Set PYTHONDONTWRITEBYTECODE=1 and BLAS, OpenMP and MKL thread counts to one.
Run each named script under probes/ with the supplied interpreter.

1. reproduce.py (filter third-party FutureWarning noise), observed.py and prototype.py exercise the seeded examples.
2. attack.py and extremes.py resume by key. Their small CSVs are complete. oracle.py writes screen.csv and per-tag.csv, projection.py scales losses and cells.py inventories coverage.
3. register.py streams the committed tables. For the timings, smoke.py measured the first batch, adapters.py the specialized runners and the stratified incremental retry (pass canonical-stratified-incremental-msm). timing.py 0 and timing.py 1 cover the remainder. The original point-assessment ladder timing was interrupted and replaced by a direct key. The two batch setup errors in cost.csv and special.csv have successful retries. four.py checks the separate fold refusal.
4. collect.py merges the last observations by slug into runners.csv. The four-cluster CPU entry is the observed corrected equal40 time from four.py. The torch entry is a pilot proxy. Neither is a successful unmodified local draw. The timings exclude registry loading and interrupted attempts.
