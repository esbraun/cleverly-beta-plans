# X315 diagnostic implementation repeat after X237

Verdict — merge after fixes. No fixes required for this diagnostic stage.
0 blockers, 0 majors, 0 minors, 0 nits.

Fresh static repeat under guide/process.md at plans
`98ad75ba71cbe6c8cfb6bd8968c15a28768d50a7`. The prior
[review](diagnostic-review.md) had no findings to remediate. Checked only the
library delta from `11729a2a8d056cc18daad3cb9f23375336a16be5` to
`fb2d39d7d9ed0af3a6f9491255360e534cc3929c` against the reviewed diagnostic.
No tests, fits, smoke or study runs.

- X237 adds two width design modules to ONCE. Neither X315 entry nor the
  tier guard changes. The new longitudinal width fixtures are opt-in.
  No X315 test gets an exemption. The diagnostic, its laws and the TMLE
  calibration hook are unchanged.
- In _design_width.py the binomial point fit can now acquire an experimental
  label from effective events or non-events, pooled or by arm as applicable.
  Preserve the new pin's labels. This check reads the outcome, design and
  fitted rows with weights shared across variants. It does not read the
  calibrated levels. In _arm_leverage.py only the sparse note gains a width
  wrapper, which passes through records without the longitudinal layer.
  Neither carrier counts nor concentration flags change. The Guarded veto
  and the separate supplied-inference and sparse-label screen still apply.
- In inference/results.py and estimators/base.py derived support now receives
  the interval kind. This changes support bookkeeping without changing the
  status, numeric interval, ratio scale or reference calculation. The interval
  audit exclusions concern only longitudinal width label events. No change
  touches the registered log SE, MOVER components or OVB endpoint readings.

The previous implementation verdict carries to the new pin. Design review,
VM smoke and any production or library PR decision remain separate.
