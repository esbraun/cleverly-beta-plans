# X11 G: reading of van der Laan & Luedtke (2015), Corollary 3

Source: research session (2026-11-01, relayed by the coordinator), J Causal Inference, PMC4517487.

- Corollary 3 does not define $D_g$ as a projection. $D_g$ is whatever term makes the
  $g$-remainder asymptotically linear (eq. 14).
- The projection $-\Pi(D^* \mid T_g)$ is Corollary 2 (eq. 11). It holds for an MLE of $g$ in a
  correctly specified model; the paper extends it to CV-TMLE only "by analogy".

Implications for the study's `misspecified_limit` cell (Q misspecified):

1. $g_0$ known (`treatment_probabilities=`): the variance is exact, so the cell can gate on
   coverage and SE calibration.
2. $g$ fitted by MLE in a correct parametric model: the interval is conservative, so gate on
   coverage at or above nominal, not on SE calibration. This rests on the paper's analogy claim,
   not a proof; the limits text must say so.
3. $g$ misspecified, or fitted by a non-MLE (super learner): no result, so the cell reports only.

A contrast's uncorrected variance is also conservative when both columns use the same MLE $g$
fit and tangent space. That is the research session's own derivation, not a statement in the
paper; label it as such.
