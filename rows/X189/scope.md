# X189 Correct the omitted-variable benchmark denominator

Priority audit row · S2 · [EFA-005, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L329) · docs

## Evidence

The sensitivity guide attributes 99.5% of remaining outcome variation to W1. With residual variance
falling from 1.969323 to 0.986889, W1 explains about 49.9%. The larger fraction describes a
hypothetical additional variable.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/G/benchmark.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/G/benchmark.py)

## First step

Recompute both fractions from the guide’s residual variances. Check “Compare with a covariate you
recorded” and its management advice against `omitted_variable.py` and the validation reference. Use
the same absolute gain with each of the two denominators.

## Acceptance criteria

- Show how the observed fraction (0.498869) differs from the proxy (0.995486) and identify the
  baseline for each. A reader should be able to reconstruct both from the example.
- Run the example and retain the correctly calculated proxy bound [1.205, 1.721] at the reported
  precision. Reconcile any other text using this example.
