# X163-F4 fix plan: positivity over the units at risk, not only the followers

Finding: [X163-F4](../../../../external-review/library-audit-2026-12-06/findings/X163-F4.md).
Base: cleverly-tmle `main` @ `7fec4e78`; branch `claude/project-thread-tv7w2e`.

## Defect

`LTMLE._warn_on_truncation` (`longitudinal/estimator.py:10047`), `LongitudinalResult._max_truncated`
(`:3997`) and the support diagnostic's `share_truncated` read the clipped share of the cumulative
mechanism prefix on `step.trained_on` only: the units that followed the plan through node t. A
follower took an arm it was likely to take, so a node where the plan's arm has probability near
zero for many units shows nothing there: those units are non-followers. Measured
(`rows/X163/probes/r06_separation.py`, `A1 = 1{W1 > 0}`): at node 1 of `always`, 33.5% of the
2,000 units at risk have a raw probability of the plan's arm below 0.01 (minimum 1.3e-16), and the
fit reads `supported` with no warning. The point family warns on the same node.

## Change

1. **Node-level positivity over the at-risk units.** For each regimen fit and each scored node
   t, take the raw node factor of the plan, `f_t = cumulative_unbounded[:, t-1] /
   cumulative_unbounded[:, t-2]` (`f_1 = cumulative_unbounded[:, 0]`), on `step.at_risk` (the rows
   whose history is observed and consistent with the plan before node t). The share of those rows
   with `f_t` below the lower `g_bounds` limit is the node's positivity share. Node level, not the
   cumulative prefix, so depth alone (a product of moderate factors) does not trigger it, which TR
   "Finite-sample choices" warns against. `f_t` is the product of the treatment factor of the
   plan's arm and the censoring factor at t, the two things a unit at risk must do to stay a
   follower. A zero denominator (raw prefix 0 at t-1) cannot occur on at-risk rows that the
   recursion keeps; guard it as share 1 at that row and say so in a comment.
2. **Warning.** In `_warn_on_truncation`, beside the existing scored-row warning, warn once with
   `PositivityWarning` naming each regimen and node whose at-risk share exceeds
   `_TRUNCATION_WARN_FRACTION` (5%, the existing constant), and the draws on a repeated fit, in the
   existing format. Text: the share of units at risk whose estimated chance of taking the plan's
   arm and staying observed at that node is below the lower bound; those units cannot be
   compared with followers like them, so the estimate there rests on the outcome model's
   extrapolation; inspect `res.diagnostics.support().to_frame()`. It fires in sample, cross-fitted
   (the retained out-of-fold pair), clustered and weighted fits alike.
3. **Report.** Add a column `share_at_risk_below_bound` to `diagnostics.support().to_frame()`
   per regimen and node, beside `share_truncated`.
4. **Scope.** Plans with a policy node (stochastic, MTP, IPSI tilt) are skipped: their node
   "factor" is a density ratio and their positivity is X156's and X157's. Hazard and survival
   routes use the same `RegimenFit`; the check applies where `scored_nodes` and `at_risk` exist.
   No number, label or interval changes; only a warning and a diagnostic column.

## Tests (targeted)

- New tests in `tests/unit/` (the module that tests `_warn_on_truncation` today, found by grep):
  - the separation law warns, names `always` at t=1, in sample and cross-fitted, and the support
    frame's new column reads the hand-computed share (exact, from the retained arrays);
  - **deliberate-mutation control**: computing the share on `trained_on` instead of `at_risk`
    makes the separation test fail (written as an assertion that the trained-on share is 0 while
    the at-risk share is above 0.3, so the two masks are proven different on this law);
  - **no false alarm**: `make_longitudinal(n=2000)` with its own mechanisms gives no new warning
    (the canonical law's minimum node factor is far above 0.01), and a five-node law with
    moderate factors whose cumulative prefix falls below 0.01 gives no new warning (depth only);
  - a known-mechanism fit and a stochastic plan raise nothing new.
- Rerun the existing truncation and support-diagnostic tests, the summary snapshot tests that
  read the support frame's columns, and `tests/unit/test_documentation_*` tests that print the
  support frame, if any.
- Docs: TR "Finite-sample choices" names `share_truncated`; add the new column and the warning in
  one sentence there, and in the user guide where `share_truncated` is explained, after the
  docs-impact step.
- No study regenerates: no estimate, interval or label changes (warnings are not study outputs;
  check `grep -rn PositivityWarning tests/studies` for any study that asserts no warning).
