# S-d pilot reading (400 draws, 2026-12-02)

Parts on cleverly-tmle `claude/project-thread-icanou` at d5c29da4f (four shards at d829a8d90).
Report: `sd-pilot-400-report.json`.

- Status `extend` (declared rule): at-target sizing (R = 3,600); plug-in failing JS risk_always_t3,
  risk_always_t5, risk_never_t5 and KS ate_t5, risk_always_t3, risk_always_t5, risk_never_t5;
  bias JS ate_t5 0.21 SD (`bias_short`, not confirmed). Shift floor met (XS1 all targets; XS3
  shift-gated on all 12; XS2 on 3).
- Bias (SD units): JI 0.22-0.49, JSm as JI, JS 0.10-0.21, JSn 0.12-0.27, JS0 and KS within 0.03.
  `JS - KS` equals JS's bias on every target (MCSE 1e-4 to 4e-4): a learner remainder, not a
  construction defect. JS0 (S alone with the network's g) is unbiased because poly2 on (W, L_t) is
  near the law's own form.
- Q: `JS / min(JI, JS0)` 0.92-1.00 (99% upper bound at most 1.01), JS better than JI on all six.
  Weights on the network rise from about 0.3-0.4 at node 1 to 0.7 at node 5.
- SE ratio (sigma_P about 0.038): JS 0.96-1.09, KS 0.95-1.03; no KS ratio confirmed off.
  Conservative trigger not met.
- Failures: draw 73 every poly2 stack arm (JS, KS, JS0, XS1-3) and JSn on draws 76, 264, 276, 380:
  "quasibinomial IRLS did not converge" in the harness GLM.
- Next: opt the declared library into the GLM's `numerical_separation` fallback (changes only fits
  that raised) if draw 73's failing fit is a near-binary separated target; then the extension
  (`--start 400 --draws 1200`) from that commit.

## 1,600 draws (2026-12-03)

Parts on cleverly-tmle at 470d91df8 (six extension shards; 40- and 4-draw parts). Report:
`sd-pilot-1600-report.json`. The extension rule first read 1,597 fitted draws as short of 1,600;
fixed to count draws run (470d91df8).

- Status `diagnose`. JS risk_always_t5 SE ratio 1.065 is confirmed above 1 (sigma_P 0.019);
  JS ate_t5 1.032 and risk_always_t3 1.047 fail the plug-in, unconfirmed. JS ate_t5 bias 0.221 SD
  (plug-in pass 0.20 at R = 3,600; unconfirmed beyond 0.21 at the family-wise z). Family-wise
  at R = 3,600 is 0.18. KS calibrated on all six (0.99-1.00, bias within 0.02). Conservative
  trigger not met (JS risk_never_t5 0.997).
- Bias (SD): J 0.30-0.53, JI 0.23-0.52, JS 0.08-0.22, JSn 0.11-0.28, JS0 and KS within 0.045.
  `JS - KS` equals JS's bias on every target: a learner remainder, no construction defect.
- SE: JS0 (unbiased, same network g) has the same excess as JS (risk_always_t5 1.061, t3 1.043),
  KS has none. The excess comes with the estimated g, the missing g-projection of the part D
  diagnosis, and it is conservative: JS coverage 0.944-0.964.
- Q: JS non-inferior to the better candidate and better than JI on all six (ratio 0.92-1.00).
- Controls: XS1 shift-gated on all six, XS3 on six, XS2 on three.
- Failures: draw 73 (pre-fix commit) on every poly2 arm; JSn 8 draws.
- Reading: the stack cuts the network's bias by half to two thirds but leaves 0.22 SD on the
  five-step ATE at n = 2,000; on this law the regression chain alone (JS0) is unbiased because
  its basis is the law's own form. Decision to Eric (card): run the primary as declared, or plan
  a bias-aware selection first.
