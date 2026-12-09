# X157-F3 fix plan review 2 (rev 2), 2026-12-07

Same reviewer, same model and effort. Verdict: **approve with changes**. Review 1's seven findings
resolved. New items, folded into rev 3:

8. The reason sentence only when both keys hold the option; `:g` numbers; after the "differing on"
   sentence that `plain_support_reason` parses; one test on its output.
9. `rr_delta` read from every `RiskRatioTilt`, `JointPolicy` components included; a `(min, max)`
   tuple with two-sided coverage; witnesses (0.25, 2.0) out and (0.5, 1.0) in; no point `rr_delta`.
10. Mediation gate: `tilt_ratio=None` default, incremental only; ratio `max(d, 1/d)` of `_deltas`;
    both scale calls; a 0.4-out witness; the sentence names the `mediation-incremental` study.
