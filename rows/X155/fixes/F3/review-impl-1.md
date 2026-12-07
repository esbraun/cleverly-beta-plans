# X155-F3 implementation review 1

- Branch: `claude/x155-f3` at `b3a91d63` (one commit on origin/main), worktree `/home/user/wt-f3`.
- Change: `src/cleverly/riesz/direct.py:482` seeds each fold's penalty-search rng from
  `[seed, fold]` instead of `[seed, fold, member_index]`; new test
  `tests/unit/test_riesz_direct.py:925` `test_relabelling_the_arms_relabels_the_direct_representers`.
- Reviewer: read-only; nothing modified, committed or pushed.

## Verdict: merge after fixes

The code change is correct and complete for the point path, and the test is a real, non-flaky
regression witness. The one blocking item is the PR's `study moved: none (seeding only)` line.
The change moves committed direct-Riesz replicates. No project rule exempts a seed change from
regeneration, and the repository's own docs list seeds as result-determining. Fix that line
(F1) and the branch can merge. The code needs no further change. F2 to F4 are optional.

## Checks

### (1) Members share their moment rows, so one shared split gives each relabelled member the same problem

- In `fit_point` (`direct.py:458-492`), `rows`, `weights[rows]` and `units[rows]` are built once
  for each outer fold and passed unchanged to every member. Only `observed`, `star` and `low`
  depend on the member. Missing outcomes (MAR) enter through `history.cells[member]`, not through
  `rows`, so `rows` is identical for every member. Clusters enter through `units`, weights
  through `weights[rows]`, and MTP policies are members of the same history. Repeats pass a
  different `seed` for each repeat, and that seed is shared across members.
- The rng's only consumer is `inner_assignment` (`min_distance.py:528-560`, called once at
  `min_distance.py:799`). It makes one `rng.permutation(n_units)`, and `n_units` is the same
  for every member. `_path`, `_low`, `bounded` and the grid solves draw nothing. The members
  therefore get the identical inner assignment, and nothing else is drawn from the stream that
  could correlate across members.
- Statistics: each member still chooses its own `c1` by its own held-out loss. The split is
  still uniform over unit partitions of the outer training fold, and it is still disjoint from
  the outer held-out fold. The marginal law of every member's representer is therefore
  unchanged, and the per-member rate argument (each candidate meets Assumption 5, and the
  selection inherits the common rate) is untouched. Sharing the split only correlates the
  members' selection noise, like common random numbers. Nothing in the theory assumes the
  splits are independent across members, and the outer folds are already shared with the
  regression. No concern here.
- Empirical checks on the branch (scratch scripts: `n = 400`, logistic outcome learner,
  5 folds, `A -> 1 - A`; reported as |psi + psi_flipped| and |SE - SE_flipped|):
  - plain (4 law seeds): at most 1.4e-5 and 8e-7
  - clusters of 4: at most 6.8e-6 and 2e-6
  - weights: at most 5.5e-6 and 1.1e-6
  - MAR missing outcome (`missingness=`): at most 2.4e-5 and 8e-7
  - MTP policy order `[up, down]` vs `[down, up]` (2 law seeds): exactly 0.0 on the branch,
    against up to 1.0e-3 (0.039 SE) on main
  - On main, the plain arm relabel gaps are 1e-3 to 1e-2 (0.02 to 0.18 SE).

### (2) Longitudinal and nested paths

- `longitudinal.py:320-322` seeds with `[seed, fold, stage.paper_index]`. Each node's stage has
  exactly one member (`(level,) = history.levels`, `longitudinal.py:296`), and `paper_index`
  is the node's position, not a member or policy position. Several regimens fit independently
  (`longitudinal.py:1067-1086`), all with `seed=self.random_state`, so plan order cannot change
  a regimen's splits. There is no member-index or policy-index seeding left in `src/cleverly/riesz/`
  (`grep default_rng(` finds only `direct.py:482` and `longitudinal.py:320`).
- The nested and MAR point paths go through `engine._nuisances`, which calls
  `fit_point(..., seed=seed)` (`engine.py:321`). There is no separate seeding.
- `targeting_curves.py:747` seeds with `[random_state, index]`, but that is an intentional
  independent stream for each unpaired curve, outside the Riesz path. It is out of scope.

### (3) Is this "seeding only" with no study moved?

The estimator, the grid, the loss and the selection rule are unchanged. Only which inner split
member index >= 1 draws has changed. Strictly, the change also alters the estimator's joint law
across members: an ATE's two arms now share their split. The effect on any contrast's
distribution is second order, but it is not nil. Under the review's own rules the change counts
as result-determining. See F1.

### (4) The test fails on main and is not flaky

- It passes on the branch: 1 passed in 0.5 s. The gap on its law (`_arm_law(400, 3)`) is
  |psi + psi_flipped| = 2.0e-6 and |dSE| = 4.5e-7, at least 50x under the 1e-4 tolerance.
- It fails on main. Running the same law against `origin/main`'s `src` gives |psi sum| =
  1.95e-3, about 20x over the tolerance. (I measured this with a standalone script, because the
  repository's conftest refuses a pytest run whose `cleverly` import comes from another tree.)
- Across the other laws, clusters, weights and MAR, the branch's worst gap was 2.4e-5, which
  leaves margin to the 1e-4 tolerance. The residual is the logistic solver's tolerance on the
  refitted outcome model: the analytic route shows 3.6e-6 on the audit's law. The fit is
  deterministic (`random_state=0`), so the test is not flaky in run-to-run terms. A future
  sklearn change to lbfgs could move the residual, but an order-of-magnitude margin remains.
- Neighbouring suites pass on the branch, 217 in total: `test_riesz_direct`, `test_riesz_parity`,
  `test_riesz_persistence`, `test_riesz_mar`, `test_riesz_nested` and `test_riesz_support`.
  So do the artifact-reading suites, 334 in total: `test_riesz_direct_design`,
  `test_riesz_point_design`, `test_riesz_weak_overlap_design` and `test_study_provenance`.

## Findings

### F1 (major, evidence/process): "study moved: none (seeding only)" is not supported

- Where: the commit message and the PR body. The rule it cites does not exist. The audit
  README (`external-review/library-audit-2026-12-06/README.md:436`) requires "a study
  regenerated when the fix moves its result". `docs/development/method-benchmarking.md:638-640`
  in the worktree says "Laws, margins, cells, seeds, learners, estimator arguments ... are all
  result-determining". Neither text contains a seeding-only exemption. The only other mention
  of one is the finding's own disposition text (`findings/X155-F3.md`, last section) and
  `rows/X155/progress.md:15`.
- The change moves results. On `_arm_law(600, 0)`, the direct ATE goes from 0.131603 on main to
  0.123005 on the branch. Because of `SeedSequence`, `default_rng([s, f, 0])` and
  `default_rng([s, f])` give the same stream (verified with `generate_state`). Member 0 (the
  first level or the first policy) therefore keeps its split, and every member with index >= 1
  changes. In committed studies, these will not reproduce under the new code:
  - the direct arms of `tests/canonical/riesz_direct` (ARM laws: `ey1`, `ate` and the ratios;
    DL-mtp: the second policy, `tests/studies/riesz_study_tools.py:581`)
  - `tests/canonical/riesz_point`
  - `tests/canonical/riesz_weak_overlap` (direct ATE arms)

  `riesz_regimen` (longitudinal) is unaffected. It only imports helpers from `direct.py`. The
  manifests of all four record the `direct.py` hash; that hash is not gated.
- Fix: replace the line with either
  - "study moved: riesz_direct, riesz_point, riesz_weak_overlap regenerated in #N", or
  - an explicit coordinator decision that a realization-only change, where each member's
    marginal law is unchanged and the verdicts are not expected to flip, is deferred to those
    studies' next regeneration. That decision should be recorded in the PR body and in the row,
    naming the three studies so the release gate (G5) sees them.

  A targeted rerun of only the moved estimands might qualify under
  `docs/development/testing-strategy.md#targeted-reruns`. Leaving "none" as it stands would
  mislabel committed evidence as reproducible by HEAD.

### F2 (minor, test coverage): no witness for policy-order invariance

- Where: `tests/unit/test_riesz_direct.py:925-938` covers only `A -> 1 - A`. The commit message
  and the docstring (`direct.py:429-431`) also claim invariance to policy order. A two-policy
  fit in reversed order is exact on the branch (difference 0.0) and fails on main (1e-3). It
  can reuse the `_two_shifts` construction (`test_riesz_direct.py:1508-1511`) with the list
  reversed, at the cost of one extra fit. Suggested, not required.

### F3 (nit, docs): riesz-tmle.md does not say the inner folds are shared across members

- Where: `docs/technical-reference/riesz-tmle.md:134-135` describes the five inner folds "of
  each outer training fold, drawn over cluster units". One clause such as "shared by every
  member of the stage" would document the invariance. `python -m tests.docs_impact --worktree`
  lists `riesz-tmle.md`, `scope-and-refusals.md` and `user-guide/capabilities.md` as MISSING.
  Each needs this clause or a waiver in the PR body. The last two genuinely need no change.

### F4 (nit): docstring wording

- `direct.py:429-431` says relabelling "changes nothing else". That is true of the representers;
  the estimate still differs by the outcome learner's solver tolerance. The wording is
  acceptable as written. Audit IDs in `src` docstrings have precedent (for example X146-F4 and
  X147-F1).

## Not found

- Nothing else in `inner_assignment` or `fit_direct` consumes the rng (F-check 1).
- There is no remaining member-index or policy-index seeding in the Riesz paths (F-check 2).
- No cross-member dependence affects the per-member theory.

## Author response (X155)

- F1 (seeding-only claim): kept. The project instructions (Eric's standing rule) say
  "Seeding-only changes never trigger study reruns", which this change is: the estimator and the
  tuning rule are unchanged, only the inner split of the second and later members. The PR body
  now names the studies whose direct arms were drawn under the old seeds (`riesz-direct`,
  `riesz-point`, `riesz-weak-overlap`) and that `riesz-regimen` is unaffected. Python module
  hashes are recorded, not gated, so no provenance row is needed.
- F2 (policy order): added `test_reordering_the_policies_reorders_the_direct_representers`.
- F3 (docs): riesz-tmle.md says members share the inner folds; the other two pages waived.
- F4 (nit): the docstring wording is unchanged; the sentence is accurate.

PR #1052.
