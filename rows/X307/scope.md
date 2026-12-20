# X307 Qualify survival walk growth

Priority audit row · S3 · [EFA-124, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/45dd6b276f30266cda2d61d06b0ec7f5fd7d3254/external-review/external-follow-up-audit-findings.md#L5790) · fix

## Evidence

The continuous survival preview says work grows quadratically even when both grid bounds already contain all 20 possible times. Numeric prices correctly scale by ten between the tied examples. Neither the full fit nor its total time is claimed to scale linearly.

[Audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) at e42b72ba6b8aea7dde178f4c02ab8eb85654a62e.

- [R-mid-walk-results.md](https://github.com/esbraun/cleverly-beta-plans/blob/45dd6b276f30266cda2d61d06b0ec7f5fd7d3254/external-review/external-follow-up-audit/R-mid-walk-results.md)
- [reviews/R-tied-price.md](https://github.com/esbraun/cleverly-beta-plans/blob/45dd6b276f30266cda2d61d06b0ec7f5fd7d3254/external-review/external-follow-up-audit/reviews/R-tied-price.md)
- [runs/R-res-mid/tied10.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/45dd6b276f30266cda2d61d06b0ec7f5fd7d3254/external-review/external-follow-up-audit/runs/R-res-mid/tied10.jsonl)
- [runs/R-res-mid/binned.jsonl](https://github.com/esbraun/cleverly-beta-plans/blob/45dd6b276f30266cda2d61d06b0ec7f5fd7d3254/external-review/external-follow-up-audit/runs/R-res-mid/binned.jsonl)

## First step

Trace survival/engine.py:1651–1669 and the technical reference. Distinguish work per pass from the number of passes, and rounding observed follow-up from changing the estimand.

## Acceptance criteria

- Explain work per pass in terms of units, grid times and causes. State when distinct times grow with sample size and when the time support is fixed.
- Check fresh distinct and tied previews against their numeric prices, cause counts and warning decisions. Keep the X170-F3 advance disclosure, alternatives and the X170-F4 caching behavior.
