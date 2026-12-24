# X325 progress

## Current state

- State: All reviews clean on `codex/x325-folds` @ 29f6e4301360. Waiting for one GCP slot for targeted verification.
- Branches: Library `codex/x325-folds` @ 29f6e430136, `codex/x325-mass` @ a6b0e2e27f3 and `codex/x325-witness` @ af6d23d5c1b. Integrated `codex/x325-ratio` @ abcecf83054b.
- Open PRs: No library PR.
- Running jobs: Waiting for shared capacity. No X325 VM. Scratch: review worktrees audit-6635claims and audit-6635implreview, temporary x325massruff.
- Scratch: temporary worktrees audit-6635plans, audit-6635order and audit-6635lib, audit-6635mass and audit-6635witness, dependency directory x325deps.
- Open decisions: none for Eric.
- Next step: Poll capacity. Recheck both repos and preview one x325-checks VM with the launcher, follow [checks](checks.md), then finalize the body and docs impact before the PR.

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
