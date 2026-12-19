# X190 Expose and bound first-assessment redraw costs

Priority audit row · S2 · [EFA-006, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L366) · fix

## Evidence

At 100,000 rows × 100 features, the first default `assess()` took 30.84 seconds against 13.70
seconds for a light fit. A repeat measured 21.85 against 8.33. Calibration draws incurred work
without learner refits. These timings establish a cost ratio at one size.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/H1/point.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/H1/point.py)
- [`probes/H2/inspect_assess.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/H2/inspect_assess.py)

## First step

Separate calibration redraw time from cache reads and refits. Profile the inverse-weight redraws
separately from fitting and cached reads. Check the user-facing cost information before the first
call, including `include_refits=False`. X177-F4 covered balance redraws.

## Acceptance criteria

- Give a usable advance estimate of the default work and a way to avoid the expensive step when
  appropriate. Report any residual cost above the fit and explain the choice of default. Preserve the
  reference distribution and flag any omitted checks.
- Repeat the paired benchmark in fresh processes with fixed thread counts, cold timings, at least
  three warm repeats, child-inclusive peak RSS and fit counts. Compare results under fixed seeds and
  include a planted diagnostic failure. Publish the measured first-call and cached costs.
