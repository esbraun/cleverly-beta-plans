# X54 progress

One dated entry per step, newest last.

- 2026-11-29: row opened for part (l), after parts (j) and (k) closed (archive `afa6e13`). Plan rev 1 next.
- 2026-11-29 23:3x: plan rev 1 written (pilots `diag/l-pilot/`); plan review 1 next.
- 2026-11-29 23:5x: plan review 1 (`plan-review.md`): amend then implement, 2 blockers (B1 the share law fails the in-sample ATE at 10 clusters too; B2 the refactor loosens unmeasured LTMLE labels), 8 majors, 10 minors, 4 nits. Remediation next, after the #921 main fixes in cleverly-tmle #924.
- 2026-11-30 01:0x: plan rev 2 (all 24 review-1 findings adopted, remediation table in `plan-review.md`): B1 confirmation first; M1 scope adds every other estimate, with `unmeasured_estimand_plugin` below 40 for the unmeasurable ones; budgets S-l1 750, S-l2 1,360, S-l3 3,860 CPU-h. Plan review 2 next.
- 2026-11-30 01:1x: plan rev 2.1 for X129 (no learner tracking): section 2 states that no floor, status or qualifier keys on a learner; the study GLMs are the estimator-isolating arm; the few-cluster adaptive gate is unchanged and its re-keying stays with X129. No study, floor or budget changed.
- 2026-11-30 01:2x: plan review 2 (`plan-review-2.md`) of rev 2.1: amend then implement, 2 blockers (B1 the derived-estimate rule covers only `contrast()`; B2 the per-key sizing rule cannot terminate), 7 majors, 10 minors, 3 nits; no X129 finding. Rev 3 next, after the #924 main fix.
- 2026-11-30 04:1x: plan rev 3 (review 2 remediated: table in `plan-review-2.md`, none declined; derived-estimate rule at `smooth_contrast` and `ratio_contrast`; sizing by the restricted predictive with 0.5 expected chance raises over 737 keys and R_cap 8,000; Holm readings for the confirmation; learned-rule value measured, optimal-rule value unmeasured for a learner reason; magnitude ranges as keys; censoring on realized events; strata laws with fixed counts; budgets S-l1 620, S-l2 1,280, S-l3 3,520 CPU-h); plan review 3 next
- 2026-11-30 05:0x: plan review 3 (`plan-review-3.md`) of rev 3: amend then implement, 1 blocker (B1 the learned-rule cells read a constant rule), 2 majors (M1 the derived bootstrap skips the rule; M2 rule and stochastic LTMLE entries are not bounded by the static ones), 7 minors, 3 nits; no X129 finding. Rev 4 next.
- 2026-11-30 06:0x: plan rev 4 (review 3 remediated, table in `plan-review-3.md`, none declined): learned-rule fit on four rule laws with a treatment-interacted study arm and a per-cell pilot witness (`probe_learned_rule.txt`); derived bootstrap labelled from the derived status, with the fit's count recorded; `LTMLE` rule and stochastic kinds and point regimes keyed on the follow share; every study at R = 8,000; budgets S-l1 600, S-l2 1,280, S-l3 3,520 CPU-h. Plan review 4 next.
- 2026-11-30 05:3x: plan review 4 (`plan-review-4.md`) of rev 4: amend then implement, 0 blockers, 2 majors (M1 the point follow-share bound sits inside sampling noise, add adverse rules; M2 the learned-rule kinds are measured on favourable laws only), 6 minors, 3 nits; no X129 finding. Rev 5 next.
- 2026-11-30 05:4x: plan rev 5 (review 4 remediated, table in `plan-review-4.md`, none declined): point regime fit adds `1{W1 < 0}` and the propensity-index rule, follow-share bound per (regime, law), planning 0.277; one adverse `LTMLE` rule per categorical design in S-l2, stochastic kinds narrow; two anti-aligned rule laws and learned-rule kinds keyed on the learned rule's follow share (owner-accepted under X129), planning 0.354; exact half-space value integral; derived-status precedence and `ParameterEstimate` floor fields; budgets S-l1 640, S-l2 1,520, S-l3 3,520 CPU-h. Plan review 5 next.
- 2026-11-30 06:0x: plan review 5 (`plan-review-5.md`) of rev 5: implement, 0 blockers, 0 majors, 3 minors (fold into the implementation PRs: m1 coefficient check with a Monte Carlo fallback, m2 observation indicator in the point follow share, m3 pilot-based LTMLE fallback), 3 nits. Plan approved; implementation next.
- 2026-11-30 06:5x: confirmation (5.1) run on the PR 0 branch (cleverly-tmle #942 at `80ba97d3f`). It reads **not confirmed**: 98 of 112 gating cells adequate and 14 inconclusive, no fail and no defect (sandwich gap 4.8e-16). The lowest cell is the in-sample ATE on `unequal_share` at 6 clusters, at 0.881 (Holm p 0.054). The row-level arm shows no need for a cluster-constant covariate. Outcome table: nothing; S-l1's transfer cells decide. Files are in `diag/l-confirm/`. PR 0 is in CI; PR 1 (floor tables, `unmeasured_estimand_plugin`) is written and opens after PR 0 merges.
- 2026-11-30 13:2x: PR 0 merged (cleverly-tmle #942, merge commit `e138ed38a`). It also carried the fixes for main's red tests (memory HEAVY entries, the cache-budget entry, the row-fold control, the property-loop declaration, the mtp-density-tails limit count). It added two `tests/ci-budget.json` allowances owned by this row: the `few-cluster-arm-means` verdict group at 1,700 s and its interval-audit screen node at 1,600 s. Main CI was green on the merge.
- 2026-11-30 20:2x: PR 1 (step 3/4) is cleverly-tmle #949, branch `claude/project-thread-9wjk78`, with main merged in at `b25c54009`. Its CI is running; merge it as a merge commit when green.
  - Scope: the floor tables, the kinds and `panel_design`, `unmeasured_estimand_plugin`, the derived-estimate rule, the floor fields and accessors, tests 1 to 9, and the docs. CI found 12 tests pinning the old statuses below 40, now updated.
  - Eric's decision (card, 15:28Z): the learned-rule value at 30 clusters (`T37.few_cluster`) reads experimental until S-l1's learned-rule cells set its floor. Recorded in the row's limits, `learned-rule-compositions.md` and `point-treatment-tmle.md`.
  - Deviations, stated in the #949 body:
    - the snapshot was generated at `80ba97d3f` (src equal to main then), not at `69f2ff1e7`;
    - the snapshot omits `first`, the RMST and the stored restricted mean;
    - some mutation witnesses patch the status set.
  - Not yet confirmed done (a successor checks these before S-l1):
    - the step-3 probes of every composition 1.1 marks "probe in step 3";
    - whether review 5's minors m1 to m3 were folded in.
  - Open follow-ups owned by this row:
    - make the `few-cluster-arm-means` verdict and interval-screen recomputation fast enough to drop the two ci-budget allowances;
    - add a VerificationBudget for `few-cluster-floor-tmle`.
  - Next: step 5 (S-l1).
- 2026-11-30 21:3x: PR 1 merged (cleverly-tmle #949). Next: step 5, S-l1 (check the two items in the previous entry first).
