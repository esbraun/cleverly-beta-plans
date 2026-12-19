# X186 Condition binary TMLE support on the logistic bound

Priority audit row · S1 · [EFA-002, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L137) · fix

## Evidence

Changing `submodel_alpha` from 0.9995 to 0.65 tightens starting probabilities to [0.35, 0.65] and
changes the interval. Both fits cite `T01.binary` with empty limits. The audit found an evidence
gap, without measuring coverage loss.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/D/grid_fit.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/D/grid_fit.py)

## First step

Trace submodel_alpha into the T01.binary decision. Map the effective targeting option from the
public method through fitting and `_support.py` to the study declaration. Keep it separate from
significance `alpha` and propensity `g_bounds`.

## Acceptance criteria

- Require a matching evidence cell to claim support. For unmeasured bounds, check for an experimental
  label with a reason that names the targeting option. Verify this in the estimate and summary.
- Test the measured default, an explicit equivalent, 0.65 and the independent propensity-bound
  control. Check other rows sharing this decision and leave unaffected targeting paths unchanged.
