# X196 Give actionable continuous-dose mediation refusals

Priority audit row · S3 · [EFA-010, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L533) · fix

## Evidence

A continuous dose in `MediatedTreatment` triggers advice to pass `treatment_kind='continuous'`.
That constructor rejects the keyword, so following the advice produces a second error.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/B6/dose.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/B6/dose.py)

## First step

Follow the proposed keyword on MediatedTreatment. Trace the shared validation message in
`data/validate.py` to the design declaration. Preserve the discrete exposure requirement and valid
continuous-dose routes.

## Acceptance criteria

- Give one early refusal that identifies the exposure and the discrete-treatment requirement. Remove
  the invalid keyword advice for this design and avoid silently recoding the dose.
- Check the 1,250-row example, a discrete mediation control and a point design that actually accepts
  continuous exposure. Verify any recommended next step works.
