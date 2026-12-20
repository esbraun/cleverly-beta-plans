# X230 Correct categorical width in C-TMLE cost guidance

Priority audit row · S3 · [EFA-047, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/b17aff86b41247dddaf0c0351bcb18cc262b97e8/external-review/external-follow-up-audit-findings.md#L2158) · docs

## Evidence

The cost guide assigns one column to each categorical level. The seed-1 example has 365 columns by that rule, but the encoder omits ten reference levels. The 355-column planner and worked total agree. Users estimating cost from raw counts can predict the wrong side of the warning threshold.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.

- [`R-search-results.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b17aff86b41247dddaf0c0351bcb18cc262b97e8/external-review/external-follow-up-audit/R-search-results.md)
- [`briefs/R-search-warning.md`](https://github.com/esbraun/cleverly-beta-plans/blob/b17aff86b41247dddaf0c0351bcb18cc262b97e8/external-review/external-follow-up-audit/briefs/R-search-warning.md)
- [`runs/R-search-warning/greedy.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/b17aff86b41247dddaf0c0351bcb18cc262b97e8/external-review/external-follow-up-audit/runs/R-search-warning/greedy.jsonl)
- [`runs/R-search-warning/ordered.jsonl`](https://github.com/esbraun/cleverly-beta-plans/blob/b17aff86b41247dddaf0c0351bcb18cc262b97e8/external-review/external-follow-up-audit/runs/R-search-warning/ordered.jsonl)

## First step

Compare docs/technical-reference/collaborative-tmle.md lines 110–115 with data/causal_data.py lines 3353–3359 and estimators/ctmle.py lines 3514–3515 at the audit pin.

## Acceptance criteria

- Explain how the retained indicator columns and numeric inputs determine the mechanism width. Show the reduction to 355 and the correct search count in the example.
- Check a planning-only categorical fixture against the published rule, including binary categories and a numeric control. Distinguish search counts from total fits and keep existing warning behavior.
