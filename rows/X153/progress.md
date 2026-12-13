# X153 progress

## Current state

- 2026-12-07: auditing (thread "Audit C-TMLE and DR-TMLE (X153)"), pinned cleverly-tmle `952a8ccf`.
  `promises.md` written. Probes p01 (DR-TMLE equations and curve by hand: pass), p02 (C-TMLE
  strategies, fit counts, targets: pass), p03 (refusals and argument edges) in `probes/`.
- Scale: route `probes/scale/x153_route.py`; planned fits in `probes/results/plan_counts.txt`
  (default greedy: 1.58M fits at n = 100k, p = 100; 13.8M at p = 300). Smoke cells, then R0.
- Scratch: /tmp/x153
- Next: refusal findings, C-TMLE correctness spot checks (p04), DR-TMLE edges (p05), save/load
  and API (p06), R0 cells, coverage.md, findings review.

## Candidate findings (not yet filed)

- `candidates=` naming an unknown covariate fails after the outcome fit with the raw
  `ValueError: tuple.index(x): x not in tuple` (`ctmle.py:4507`); `ordering=` validates names.
- `ordering=` with a repeated name and `candidates=` with a repeated set are accepted.
- `selection_split` labels 1..3 with `selection_folds=3`: the message says the split "declares
  4 folds", not that labels must start at 0.
- Incremental: CT says "wrong by construction, not a gap"; SR and the refusal say
  `implementation_gap`, F5.
