# X195 Offer valid risk pairs for survival E-values

Priority audit row · S3 · [EFA-009, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L493) · fix

## Evidence

The survival E-value prompt asks for two risks but lists only a risk difference. No argument from
that list can complete the requested analysis.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/B5/selection.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/B5/selection.py)
- [`probes/B5/ties.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/B5/ties.py)

## First step

Contrast a difference-only fit with a two-mean fit. Inspect `sensitivity/evalue.py` against the
time-to-event example. Distinguish available pairs of compatible risks from contrasts in the
parameter index.

## Acceptance criteria

- On a contrast-only fit, explain how to request `RegimeMean` for both arms. On a fit with means,
  offer only valid same-cause, same-horizon pairs and check that following the prompt works.
- Exercise the discrete-time and competing-risk probes. Include an incompatible pair to ensure the
  selector cannot silently substitute a different cause or time.
