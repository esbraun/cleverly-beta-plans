# X187 Make clustered point inference invariant to arm labels

Priority audit row · S2 · [EFA-003, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L224) · fix

## Evidence

The clustered variance path converts reference `no` to float even for an ATE. For ATT and ATC it
can compare raw 10/20 labels against encoded 0/1 arms. This silently moves experimental intervals
with the point estimate fixed.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/C/labels.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/C/labels.py)
- [`probes/C/centring.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/C/centring.py)

## First step

Replay text ATE and numeric ATT and ATC relabelling. Trace conditional centring in
`estimators/tmle.py`. Resolve references in the treatment encoding used by the mask, and skip this
lookup when a target needs no centring. Coordinate changes to shared variance code with X151.

## Acceptance criteria

- Hold rows, folds, weights and reference meaning fixed across 0/1, 10/20 and text labels. Require
  the same supported ATE where applicable and matching point estimates, standard errors, intervals
  and statuses for each target.
- Exercise weighted and unweighted fits, the balanced cluster variant and the no-cluster control.
  Check the ATT and ATC masks against explicit arm membership so equal results cannot hide a shared
  empty mask.
