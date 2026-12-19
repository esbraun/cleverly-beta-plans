# X188 Correct the E-value decision rule

Priority audit row · S2 · [EFA-004, confirmed](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit-findings.md#L285) · fix

## Evidence

The quickstart treats 3.52 as a minimum for each association. The fitted curve admits the unequal
pair (3.002088, 4.320616). The short assessment can incorrectly reassure a reader about an
unmeasured confounder.

The [audited source](https://github.com/esbraun/cleverly-tmle/tree/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e) is pinned to `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`.
- [`probes/A/reading.py`](https://github.com/esbraun/cleverly-beta-plans/blob/d6416dc457dedf7e17c39f58b7917540b1c7bae6/external-review/external-follow-up-audit/probes/A/reading.py)

## First step

Check the asymmetric pair against the quickstart curve. Compare the README, quickstart and both
short summary paths in `_summary/vocabulary.py` with the standalone report and plot. Coordinate
shared passages with X194 and X198.

## Acceptance criteria

- Explain the equal-strength interpretation and direct readers to the joint trade-off for unequal
  associations. Keep the approximation qualification where the effect is converted to a risk ratio.
- Use the plotted asymmetric pair and the 3.52 equal-strength case as regression examples. Verify the
  prose, rendered summaries and curve agree and the underlying calculation is preserved.
