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
