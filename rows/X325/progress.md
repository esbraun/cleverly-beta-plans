# X325 progress

## Current state

- State: Implementation review clean. Remediating statistical and documentation findings before repeat review.
- Branches: Library `codex/x325-folds` @ 28de48ba9bd, `codex/x325-mass` @ a6b0e2e27f3 and `codex/x325-witness` @ af6d23d5c1b. Ratio wording branch `codex/x325-ratio` @ 18f8199e37ca (base).
- Open PRs: No library PR.
- Running jobs: No X325 VM. Three slots occupied. Review worktrees audit-6635claims and audit-6635implreview.
- Scratch: temporary worktrees audit-6635plans, audit-6635order and audit-6635lib, audit-6635mass and audit-6635witness, dependency directory x325deps.
- Open decisions: none for Eric.
- Next step: Integrate codex/x325-ratio from 18f8199e37ca, record dispositions, repeat the affected reviews, then run checks.md on GCP.

## Study inventory



At b8da26d12e79, tests/studies/omitted_variable_bound.py:160-199 and
ovb_limit_coverage.py:268-307 use in-sample fits. omitted_variable_bound_plugin.py:623-653
uses in-sample or stacked fits. _learned_rule_ovb_limits_law.py:548-589,1106 covers
learned rules, including S6 contrasts and S7 optimal, whose calculation must stay intact.
known_score_att_law.py:395-475 has no clusters and uses in-sample or stacked fits.
few_cluster_point_estimands.py:246-253,617-635 and few_cluster_floor_tmle.py:540-589
use arm means for equal10_crd even with a declared mechanism. The fold-evaluated
ATE and arm mean studies never request known-score ATT or ATC. Verify this scope
again against the implementation before opening the library PR.
