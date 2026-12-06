# X163-F4 fix plan: positivity over the units at risk, not only the followers

Rev 2 (plan review 1, [plan-review-1.md](plan-review-1.md): 3 major, 8 minor, folded below).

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

1. **Node-level positivity over the at-risk units, iterated-mean routes.** For each draw, each
   regimen fit with `steps` (LTMLE, SDR, IPSI and MSM fits on the iterated mean) and each step,
   read the plan's treatment factor `mechanism.treatment[t-1][label]` and censoring factor
   `mechanism.censoring[t-1][label]` (the arrays `sdr.node_factors` multiplies; the competing
   factor is already folded into the censoring factor) of that draw's retained mechanism, on
   `step.at_risk`. No division, so an exact zero factor (a saturated learner) is counted, not a
   `RuntimeWarning`. A test pins that on iterated-mean fits these factors reproduce the ratio of
   successive `cumulative_unbounded` columns where the denominator is positive, in sample and
   cross-fitted (the retained pair the fit divides by). Shares: the fraction of at-risk rows whose
   treatment factor is below the lower `g_bounds` limit, and the same for the censoring factor;
   unweighted and per unit row, as the point family (`estimators/tmle.py:7184`).
   - Nodes with a policy, MTP or tilt (`_node_kind` in `mtp`, `policy`, `tilt`) are skipped node
     by node, so a plan's label nodes keep the check.
   - **Out of scope, stated and pinned by a test:** hazard fits (`scored_nodes` sets at-risk equal
     to followers and the retained arrays are at the observed level), separable fits
     (`steps=()`), g-computation and the parametric g-formula (they skip `_warn_on_truncation`).
     They read `nan` in the new column. The finding file sends hazard to X168, separable to X165
     and the two auxiliaries to X166 as residuals of the same defect.
2. **Warning.** In `_warn_on_truncation`'s caller, one `PositivityWarning` naming each regimen,
   node and component (treatment, censoring) whose share exceeds `_TRUNCATION_WARN_FRACTION`, with
   the draws on a repeated fit. Text modelled on the point family: "x% of the units still following
   plan P at node t have an estimated (or known, when declared) chance of the plan's treatment
   below the lower bound g; for them the data hold almost no followers like them, so the estimate
   there rests on the outcome model's extrapolation". The censoring line says "of staying
   uncensored". The message avoids the word "truncation" (the deep-LTMLE study classifier counts
   it as positivity, which it is).
3. **Report.** `LongitudinalStageRow.share_at_risk_below_bound` (the larger of the two shares,
   `None` out of scope) and its frame column; `LongitudinalDiagnostics.draw_max_share_at_risk_below_bound`
   per draw; docstring of `LongitudinalDiagnostics` updated.
4. **assess().** `assessment.py` `_support_facts` (~5135) and the longitudinal branch of
   `_support_warning` (~6303) read the new per-draw maximum beside `share_truncated`, so `assess()`
   flags the node. `assessment.py` is X178's hot file; X178 has no fix thread yet, so the change is
   made here and named in the PR.
5. No number, label or interval changes. The summary's "Warnings" block shows the new warning
   (pinned by a test); the summary plan table and the `weights_capped` note are unchanged.

## Tests (targeted)

- **Exact witness, no learner:** a declared known mechanism at two nodes with censoring where the
  all-row, at-risk and follower populations differ at node 2: the plan's node-2 arm has declared
  probability 0.004 for units with `L2 > 1` (a share of the at-risk rows computed by hand from the
  frame), the censoring factor 0.003 for another subgroup. Assertions: the reported treatment and
  censoring shares equal the hand-computed at-risk shares exactly; they differ from the shares over
  all rows and over followers (so a mask swap to either fails); dropping the censoring factor would
  miss the censoring line (asserted separately).
- **Dynamic-rule witness:** a rule whose plan arm differs from the observed arm on a known
  subgroup; the share reads the plan arm's probability (reading the observed arm gives a different,
  hand-computed share).
- r06 separation law: warns naming `always` at t=1, in sample and cross-fitted; `assess()` flags it.
- No false alarm: `make_longitudinal`; a five-node law whose cumulative prefix falls below 0.01
  from depth alone; a known mechanism with overlap. A known deterministic mechanism warns with
  "known" in the text.
- Hazard, separable and g-computation fits: column `nan`, no new warning (scope pin).
- Targeted runs: the new module, the truncation and support-diagnostic tests, assessment tests,
  summary snapshot tests, `test_stopping_rule_longitudinal.py`, long-panel and repeated-outcome
  modules (many run under `simplefilter("error")`), and the longitudinal notebook slow tests. The
  whole fast suite runs in CI (project rule: never in the cloud).
- Docs: TR "Finite-sample choices" and the user guide where `share_truncated` is explained: the
  new column, the warning, what the threshold means (the lower `g_bounds`, so a tiny user bound
  silences it; unweighted; noisy on small at-risk sets).
- Studies: none regenerate. `tests/studies/deep_ltmle_crossfit.py` records warning counts per arm
  but gates no verdict on them.
