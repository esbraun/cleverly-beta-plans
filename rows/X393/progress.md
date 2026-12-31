# X393 progress

## Current state

- State: [Rev 3](plan.md) is [cleared](independent-plan-review-3.md) and ready to build.
- Open PRs: none. cleverly-tmle #1375, the documented limit, merged as 9a4ef451.
- Running jobs: none.
- Open decisions: none.
- Next step: build, after cleverly-tmle PR 1385, with the review's four minors.

## Log

One dated entry per step, newest last.

- 2026-12-30: row opened.
- 2026-12-30: reproduced all three routes, measured defaults and compared with solved refits and exact roots. Stopped on collateral interval loss. No study classification yet.
- 2026-12-30: tested the score split. All 16 sample_size children pass with SE 4.34% short. Stop triggered. X369 paired records project 16 saved fixed-arm intervals.
- 2026-12-30: rule 4 derived. On the exact witness it gives the exact SE under all three stopping rules. Laws and limits [declared](probes/declared-settle.md) before any other draw. Smoke only with seeds 1, 2 and 40999.
- 2026-12-30: D1 to D5 run (CPU 1.9 hours), all limits met ([output](probes/output-settle.txt)). Added after: working models, the parts of the rule removed one at a time, and the default fits beside the pinned ones. Plan rev 1.
- 2026-12-30: review findings run again and confirmed. Small rule [declared](probes/declared-small.md), 4,800 fits, then 2,000 more that were not declared (`small2.py`). Raw draws in `probes/settle/draws-small.tar.xz`. Verdict: documented limit.
- 2026-12-30: PR 1375's review found the failing case. `bound.py` (declared, 4,800 samples), `alpha.py`, `excluded.py` (both not declared), `refit_rule.py` (declared, 1,800 samples). Plan rev 2. Draws of `bound.py` in `probes/settle/draws-bound.tar.xz`.
- 2026-12-30: second review checked, all scripts run again. Docs text corrected and read in a fresh context.
- 2026-12-30 (local) · Replayed the mean and hazard losses, compared a recorded warning with truth, tested its limits and screened all 250 studies. [Rev 3](plan.md) and [timed smoke](probes/smoke3.txt) are ready for review.
- 2026-12-31: independent review of rev 3: implement, 0/0/4.
- 2026-12-31: X369 closed (cleverly-tmle PR 1385), so its files left `rows/`. The older reviews here still quote `X369/...`, and two finished scripts, `probes/split369.py` and `independent-review-2/price.py`, read files of it. To run them again: `git restore --source ed5371ff -- rows/X369`, and do not commit the result.
