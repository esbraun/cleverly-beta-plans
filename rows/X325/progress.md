# X325 progress

## Current state

- State: Running GCP checks on `codex/x325-folds` @ c6f0795668ec after clean reviews.
- Branches: Library `codex/x325-folds` @ c6f0795668ec contains `codex/x325-mass` @ a6b0e2e27f3, `codex/x325-witness` @ af6d23d5c1b and `codex/x325-ratio` @ abcecf83054b.
- Open PRs: No library PR.
- Running jobs: One x325-checks-a VM, [commands](checks.md), started 04:24 Pacific for up to one hour. Checkpoints to codex/x325-checks.
- Scratch: temporary worktrees audit-6635plans and audit-6635lib, dependency directory x325deps and cache x325massruff.
- Open decisions: none for Eric.
- Next step: Collect each check on the plans checks branch. Verify X321 #1307 and take any earlier merge, recheck touched paths and delete the VM and disk.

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
