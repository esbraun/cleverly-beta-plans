# X203 Bound latent tie sampling in continuous survival sensitivity

Priority audit row · S2 · [EFA-020, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit-findings.md#L545) · fix

## Evidence

At 600 subjects and 24 observed causes on distinct times the replay requests 8,388,608 × 200 doubles for one table before any refit. Only one subset can contribute per observation. The 12.5 GiB request was intercepted before allocation under both default and 256 MiB fit budgets. No crash was observed.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`reviews/H2-ties.py`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/reviews/H2-ties.py)
- [`runs/review1/ties.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/runs/review1/ties.jsonl)
- [`runs/seams/ties-24.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/81ea74adeb7cc9c7a3a51f7fce987ef0c9678045/external-review/external-follow-up-audit/runs/seams/ties-24.jsonl)

## First step

Trace the conditional distribution in _simulated_confounding_continuous.py at lines 491–508. Remove impossible subsets and evaluate an exact sampler that scales with positive jumps. Include preparation in cost prediction and memory enforcement.

## Acceptance criteria

- Check the conditional tie law and normalization against exhaustive enumeration for small cases with shared times, disjoint times and differing positive sets. Preserve the recorded winner and seeded reproducibility.
- Run the guarded 24-cause witness without allocating exponential tables. Check genuinely dense ties and varying memory budgets, with actionable refusal before an infeasible allocation. Include a complete public sensitivity surface and account for preparation in the guide.
