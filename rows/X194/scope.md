# X194 Explain the final Riesz ATE support label

Priority audit row · S3 · [EFA-007, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L410) · docs

## Evidence

The capabilities guide predicts support for the default direct binary Riesz ATE. The quickstart
says there is no validation study. The probe matches RZ01 and ends up experimental because the arm
leverage check lacks an arm propensity.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/A/catalog.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/A/catalog.py)

## First step

Compare RZ01 with the unmodified runtime leverage check. Compare `capabilities.md` and the
quickstart with the live result, study match and `sparse_arm_plugin` override. Check current
X151-F5 behavior before editing. Coordinate quickstart edits with X188.

## Acceptance criteria

- Explain both the licensing study and the conditions on the final label. Make the outcome type and
  absence of sampling weights and clusters explicit for the checked example.
- Run the documented direct ATE with the leverage check enabled. Match each page to the final status
  and reason. Preserve existing inference safeguards.
