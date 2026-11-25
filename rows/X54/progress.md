# X54 progress

One dated entry per step, newest last.

- 2026-11-14: row opened.
- 2026-11-14: plan rev 1, review 1 (4 blockers, 6 majors), rev 2, review 2 (3 majors), rev 3, review 3: implement.
- 2026-11-14 05:40: Eric (via the coordinator): plot and refutation/sensitivity support is high priority for in-flight rows. Before each X54 PR merges, every new interval or option (B's node supplement, D's per-family floors and `cluster_variance="jackknife"`, E's `adaptive_nuisance` qualifier) must support or refuse, with a stated reason, each plot and each refute/validate/sensitivity operation; new fit kinds join the capability sweep KINDS and the plot matrix (Fix-13). Gates: test_sweep_coverage.py (Fix-14) and the plot-matrix meta-test, once on main. Sensitivity bounds' reference_df fix belongs to Fix-13.
- 2026-11-14: PR A implemented (ad2ff87, 925ad6b, e54d0a0 LP separation test, e7c1031 in-sample per-arm). Registered-failure grep: no committed parquet or failure file holds the two-class or IRLS error text; no study moves. Impl review A: fix then merge (B1 marginal bounds interval on withheld estimates; M-1 SuperLearner complement count 0; M-2 per-arm LTO witness; M-3 sweep KINDS); remediation running. PR B code started on claude/x54-part-b.
- 2026-11-14: impl review A confirmation: merge (B1, M-1..M-3 fixed; mutation controls verified). Registered-study scan (m-1): no committed parquet or failure file holds the two-class or IRLS error text; B1 touches one registered study's marginal bounds (n=8,000, 0 failed replicates), which cannot move. Residual SL leave-two-out count-1 refusal added in PR A. Plan rev 3.1: part (i) hazard path ships with law-B cells; S-i gates only what the supplement changes.
- 2026-11-14: PR A bootstrap check: no registered study moves (1e5 instrumented bootstrap GLM fits in the long-horizon studies, zero took the separation branch; rows match to 3e-16). PR A main merge 903edafa. PR B declared at 03e75140 (design confirmation: run); runner brief runner-brief-b.md; runner requested. PR C study written uncommitted (commit blocked by permission check, Eric's OK asked); plan rev 3.2 for part (e).
- 2026-11-14 13:07: S-i rerun (rev 3.3, start 6c94eeab, artifacts 8169c609): all 72 property rows pass; both primary rows red only on the declared X54-supplement-width SE-ratio leg (1.171, 1.261), coverage 0.947/0.927. Registration in progress. PR E design review: fix then run (pilot too small; 400-draw pilot for the local queue being prepared). PR A main merge 767d513d (Fix-15 interplay fix), CI running.

- 2026-11-18: PR D post-pilot redeclaration `c141ba8f` (see `postpilot-d.md`): S-a R 6,000 for the point families and 4,000 for in-sample LTMLE, shortfalls tmle_in_sample, tmle_fold_evaluated, drtmle_known (anchor-driven, declared route: defect suspect at the anchor, floor kept); S-b R 4,000; 65 + 2 predicted reds owned by X54-cluster-floor; projected 42.9 and 13.3 CPU-h. Next: design-review confirmation, main merge, runner brief.

## State at pause (2026-11-15 00:50Z, usage limit)

Merged: PR A (#658), PR B (#670), PR C (#680), main fix #690 (few-cluster-fold-variance exempt).

**PR D** (parts a, b, c; branch `claude/x54-part-d`, worktree `/home/user/x54-d`):
- Pilot summary crash (NaN SE on withheld draws) fixed in `7c52c1a3`. The few-cluster rule has
  `shown_only`, and the pilot writes its raw rows first; `--from-raw` re-summarises them.
- TMLE pilot done (`a1d08d08`): projected 42.9 CPU-h against 60, with 105 DataError losses.
  The predicted reds are in `tests/canonical/few_cluster_floor_tmle/pilot-sizing.csv`.
- LTMLE pilot done (`03ba966a`): projected 13.3 CPU-h against 22, no losses. Family
  ltmle_cross_fitted: R 4,000, expected floor 19, and 2 predicted reds, both "below floor
  (finite-sample)". Both pilots are on the branch; no PR is open.
- Next: commit the pilot readings into the study modules (R per
  family, PILOT_PREDICTED_REDS, PILOT_SHORTFALLS, JACKKNIFE_SHORTFALLS) and fix m-c5 if it is
  still open. Then a quick design-review confirmation, a runner brief for the declared runs
  (S-a about 43 to 60 CPU-h, S-b about 22), the runs, registration, implementation review and
  the PR. The PR adds sweep and plot families, so merge main right before merging it.

**PR E** (part h; branch `claude/x54-part-e`):
- Pilot done (`3909d6c5`).
- Redeclared at `516cf0be`. See `postpilot-e.md`; the review re-confirmation (`9976a16`) is
  "confirm".
- The declared run (about 279 CPU-h, brief `runner-brief-e.md`) ran for 36 min on a cloud
  runner (00:11Z to 00:47Z) and was stopped for usage. Its checkpoints were in that ephemeral
  container's cache and are lost. Restart it from scratch with the brief's command (empty
  `--output`, no `--fresh`), preferably on the local 16-core queue, where it takes about 17.5 h.
- Before registration: r1 (tighten the owner test to the `red_reading` owner) and `nox -s docs`.

**Plans checkout:** the local `/home/user/cleverly-beta-plans` branch diverged after an agent's
rebase onto main. Push plans from a worktree at `origin/claude/project-thread-49byk0`.

## 2026-11-21: PR D merged

- PR D (parts a, b, c) merged as cleverly-tmle #729 (d5d0d80c). It covers the per-family floors in
  `CLUSTER_INTERVAL_FLOORS` and the LTMLE `cluster_variance="jackknife"`.
- CI fixes in the same PR:
  - `tests/conftest.py` restores xdist loadgroup grouping under pytest 9.2.
  - The evidence checks hold one copy of a study's rows and index cells by position. The
    floor-TMLE group dropped from 64 to 24 min and from about 8 to 3.5 GB.
- Remaining: PR E (part h), declared run at 516cf0be on the local queue.

## 2026-11-24: PR E declared run passed

- The run is committed as 237aca29 on `claude/x54-part-e` (run at 516cf0be), with no PR yet.
- It was relaunched from checkpoints after the 405 CPU-h stop. The whole run took about 470 CPU-h,
  under the raised 700 cap. Wall time was 23 Nov 06:28Z to 24 Nov 05:59Z on 16 jobs, exit 0.
- Results: properties 64/64 pass with 0 failed replicates, and performance tests 1/1 pass. There
  is no comparator.
- None of the three predicted reds (stacked L1 j10, L2 j10, L2 j40) went red. At registration:
  - Remove the predicted-red owner rows (`PREDICTED_RED_OWNERS`; the roadmap rows
    `X54-adaptive-learners` and `X54-parametric-few-cluster`), unless they are still needed.
  - Lift the `T11.stacked` shortfall that was planned below 20 clusters.
  - Check the evidence page's text against the passing rows.
- Registration is deferred while Eric's usage pause holds. On resume: merge main into
  `claude/x54-part-e` (772 commits behind), register the study, update the docs and support
  labels, run `nox -s docs` and the fast checks, open PR E, and admin-merge on green.

## 2026-11-25: PR E merged

- PR E (part h, `few-cluster-adaptive-learners` registration) merged as cleverly-tmle #749
  (b2699f50). Registration added the evidence page, the grid row, and the
  `adaptive_nuisance_measured` qualifier (default library only; at least 10 clusters point,
  at least 20 longitudinal; kept on T11.stacked and G07). Unmeasured adaptive settings read
  experimental.
- A scikit-learn Pipeline of fixed-basis transforms before a parametric final step now reads
  parametric (it had wrongly downgraded the learned-rule T37.few_cluster setting).
- Residual X54 (h) scope is a roadmap row: fold-evaluated, DR-TMLE, SDR, LTMLE below 20
  clusters, other learners, unequal sizes, non-binary outcomes.
- X54 parts a, b, c, e, h, i are delivered.
