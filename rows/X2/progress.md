# X2 progress

## Current state

Claimed 2026-11-29 as row 104. Sources `sources.md`, `sources-local.md`. Plan rev 6 `plan.md`
(sizing `size.py`, checks in `checks/`); reviews 1 to 5 all adopted; plan review done (review 5 minors only). Implementation of PR 1 next.
PR 1 code is on cleverly-tmle branch `claude/project-thread-xe2yph` (base main 4dbcb8919), with no PR
opened. The PR body is `pr-body.md`. PR 2 (LTMLE, SDR, IPSI, binned survival) and the S1 study come next.
Related row: X7 (two-phase sampling, row 106) also touches the weighting contract.

## Log

- 2026-11-29: row opened and claimed (row 104).
- 2026-11-29: cloud source audit written; local reading requested.
- 2026-11-29: local reading merged (plans #979); plan rev 1 written.
- 2026-11-29: plan review 1 (amend then implement); plan rev 2 adopts all findings.
- 2026-11-29: repeat review 2 (amend then implement); plan rev 3 adopts all findings.
- 2026-11-29: repeat review 3 (amend then implement); plan rev 4 adopts all findings.
- 2026-11-29: review 4 (amend then implement, 1 major); plan rev 5 adopts all findings.
- 2026-11-29: review 5 (minors only); plan rev 6 folds them in; plan review loop ended.
- 2026-11-29: PR 1 implemented (plan rev 6 section 8 step 1). Detail below.

## 2026-11-29: PR 1 implementation

Drift: the plan read main 305c37ce3, and the branch starts from main 4dbcb8919, which is 194
commits later (41 src files). Every cited site was re-read before it was edited; no plan step
was invalidated by the drift.

### Decisions where the plan was silent or wrong

- `REPLICATE_DF_FLOOR = 15` ships as the plan's provisional value until S1 sizes it.
- `from_arrays` takes the replicate columns as a `replicate_data` mapping (it has no frame).
- `reference_df` widens from int to float throughout (`_summaries.reference_text`, `WaldTest`,
  msm, `_support`, marginal, effect_curves). The bootstrap's `nu_eff` is not whole, and the
  text prints an int when whole, otherwise one decimal.
- A design df below 1 is a fit status (`no_cluster_variance_plugin`), not a construction
  refusal, so the point estimate still reports.
- ~~JKn without `strata=` derives its rscales over one stratum, (n-1)/n.~~ Superseded (impl-review B1):
  JKn with neither `strata=` nor `rscales=` now refuses.
- T8d: the plan's finer-id/coarser-id cases disagree with its own 3.2 grouping rule. The rule
  was followed: an `id=` finer than the replicate pattern is refused (it splits rows every
  replicate treats identically), and a coarser `id=` (a union of whole PSUs) is accepted and
  becomes the groups on Fay only. On the deleting types (BRR, JK1, JKn, bootstrap) a coarser
  `id=` splits a zero pattern and the split check refuses it, which is correct for
  NHANES-style `SDMVPSU` codes (impl-review nit 1).
- The `t0` stopping-rule check of T2b/T13 is deferred and listed as open in the PR body.
- The default simultaneous band is skipped under a t reference; `simultaneous_bands()` on
  request draws the Gaussian band with a t reference on the design df.
- The fold-evaluated constructors are never stamped; they refuse beside replicates.
- `TMLE.fit` kwargs do not take `replicates=`; the design or the data declares them.
- The longitudinal containers (LongitudinalTreatment, binned TimeToEvent, LongPanel) take the
  field and refuse at construction with the interim X2 text.
- The floor status's plain_reason is static text (the registry pins static reasons).
- Bootstrap zero-pattern collisions between PSUs are negligible at realistic R; the derived
  grouping refuses a split rather than guessing.
- EP: the curve has no interval, so the (L) operator has nothing to act on there.
- Dose-response is refused under X95 rather than shipped as plan 1.3 listed it: its curve is
  read through a kernel projection whose replicate variance needs its own witness.
- The plan's continuous-time refusal constant was removed: X6 already refuses
  `TimeToEvent(grid="continuous")` with replicates in the declared list, so no entry point
  reached it.
- SurvivalDRTMLE and CTMLE survival (X62, X51) are unreachable in PR 1 because their designs
  refuse with the interim X2 text.
- `replicate_variance="refit"` on data without replicates is refused
  (`REFIT_WITHOUT_REPLICATES_REFUSAL`) rather than left idle, so every setting is read or refused.
- The jackknife-beside-replicates text is reachable only once the family refusals are lifted;
  T14 lifts them by monkeypatch.
- The replicate refit tilt rule runs after the adaptive_iptw rule in missingness.
- A replicate that gives one arm no weight makes `with_replicate_weights` raise DataError, so
  the refit withholds (`replicate_refit_plugin`) instead of fitting an empty arm.

### Shared test and allow-list edits (for review)

- `tests/unit/test_capability_row_predicates.py`: two pinned rule orders gain `replicate_refit`
  and `replicate_rows`.
- `tests/unit/test_inference_status_registry.py`: PRECEDENCE takes the two refit statuses after
  `jackknife_refit_plugin`.
- `tests/unit/test_documentation_settings.py`: SAMPLE sets `replicate_variance: "refit"`.
- `tests/unit/_capability_sweep_support.py`: six replicate KINDS.
- `tests/unit/test_plotting_result_matrix.py`: two families, EXPECTED shares the ordinary point
  outcomes (`_POINT_OUTCOMES`).
- `tests/docs_map.py`: the observation-weights area adds the two new modules.

### Still open

- No study is registered, so every replicate fit reads experimental until S1.

### Validation

Commands run on the branch (base main 4dbcb8919 for the A side):

- `ruff format --check .` (2904 files formatted) and `ruff check src tests`: clean. `mypy`: no
  issues in 286 source files.
- `pytest -n 4 tests/unit/test_replicate_weights.py test_documentation_settings.py
  test_inference_status_registry.py test_plotting_result_matrix.py`: 1613 passed.
- `pytest -n 2 tests/unit/test_capability_row_sweep.py -k replicate`: 88 passed and 2 failed,
  M1 and M2 on `replicate_brr_refit`. Both mutations do expose the refit kind, so the kind was
  added to their `fails_on` sets and the signatures take the F28 refusal text. A rerun of those
  cases and of `test_each_mutation_names_its_kinds_and_patches_a_seam`: 17 passed.
- 22 targeted files (sweep coverage, cluster jackknife, serialization, bands, marginal, omitted
  variable, missingness, DR-TMLE projection and routing, design replace, causal data, support
  key, options, documentation API, refutation gate, capability row predicates, study provenance,
  docs map): 2006 passed and 7 failed. All 7 are `shift+tuned+missing` KeyErrors in
  test_capability_row_predicates, and they fail the same way on base main 4dbcb8919 (pre-existing).
- 10 further files (band defaults, conditional contrast, projection compositions, score
  assessment, contrast conveniences, dose response, DR-TMLE fit, MSM submodel, access summaries,
  EP contract): 572 passed.
- `test_documentation_runtime.py -k "data-design or inference or settings"`: 13 passed.
- `python -m tests.prose`: no new gated findings against base. There are 8 more advisory
  sentences over 30 words, in inference.md, point-treatment-tmle.md, sensitivity.md and
  data-design.md; I left them.
- `nox -s docs`: build succeeded.
- `python -m tests.docs_impact --worktree --body-file pr-body.md`: PASS.
- A/B replay (T15): `replay --all` on base was stopped after 75 of 184 studies. It took 1.4 h
  and then hung for about 55 min on continuous-survival-bootstrap. The replay therefore ran on
  28 studies that read the changed point, band, DR-TMLE, sensitivity and dose-response paths,
  on both sides with `--replicates 20` and single-threaded BLAS. `compare --rtol 0`: equal on
  all 28. The full 184-study A/B replay has not been run.
- Branch pushed: 5 commits 69ee2bed1..37cfda044 on `claude/project-thread-xe2yph`.

## 2026-11-29: follow-up (coordinator)

- The t0 stopping-rule check is built (`replicate_centring_warning`, `uncentred_estimates`,
  `centring_bound`, `STOPPING_SLACK = 1.01`), and the fit warns from `TMLE.fit`. Decisions:
  - λ comes from `validation.score._column_weights` for arm means, differences, att and atc.
    Other estimates (rr, or, derived contrasts) take λ by least squares onto those curves, and
    only when the fit is exact to a relative residual of 1e-8; otherwise they go unchecked.
  - Under `"relative"`, τ_j is tol·span·score_scale_j.
  - The check skips repeats above 1, unconverged groups, DR-TMLE reductions and declared-rule
    fold targeting.
  - The check runs on the fit only, not on `retarget` or the score assessment.
- T13 (b) uses fixture seed 1 of `_brr_frame(L=31, per=10)` with `LogisticRegression(C=0.05)`,
  `stopping="scaled_var"` and `step_bound=0.01`; the column ratios are -0.980 and 0.989.
  Searching seeds 0..599 found 10 hits; seeds 0..999 with the default C=1 found none.
  The mutation control scales the bound to sd(IC_ate) alone (0.0108 < t0 0.0135), and the
  fit then warns.
- T2b reproduces identity.py (0.0227416, then 0.0221074 after the shift), and the check
  flags a shifted ATE curve.
- Footnote [3]: `replicate_reference_note` names the design type and its design df.
  T13 has a control: a fit clustered by `id=` keeps the "fewer than 40 clusters" note.
- The `unbalanced_psu_folds` qualifier lacked summary words, a PR-1 gap that
  test_summary_contract caught. Words were added in `SUPPORT_QUALIFIERS`.
- The `shift+tuned+missing` KeyErrors are already fixed on main by 77da68792 (PR #908), so
  no fix commit is needed. The branch merges cleanly with origin/main (git merge-tree).
- Validation: ruff and mypy clean. test_replicate_weights: 91 passed. A batch of 12 files
  (summaries, docs API, prose, predicates, registry, plot matrix): 6083 passed, 8 failed.
  Those were the 7 KeyErrors above and the qualifier words, now fixed (3575 passed on rerun
  with test_summary_contract). nox -s docs succeeded and docs_impact passed.
- Commits 287192cfa and 65fd7a8dc are pushed.

## 2026-11-29: impl-review remediation

- Commits 3df2691d8 (B1, B2), 990e57b6e (M1, M2), f48a0c4f5 (M3), a11b45e05 (minors 2, 4, 5),
  36d0caaf1 (minor 5 sibling), 30e6cdeca (M4, nits 2, 3), pushed. Table in impl-review.md.
- ~~Deviation (minor 6): ... they agree on every shipped target.~~ Wrong (impl-review-2 M1): an
  indicator projection over 6 PSUs reads df 3 on a df-32 design. Fixed in 1555ed665: the key
  still reads the design and baseline strata, and `support_for` names the floor for any
  estimate whose own `reference_df` is below it, which meets plan 3.4.
- Validation: ruff and mypy clean; test_replicate_weights 114 passed; docs, prose, links, API,
  settings, docs_map, docs_impact, refusal codes, crossfit and fold, summary contract, status
  registry and cluster jackknife files passed; `python -m tests.prose` clean; docs_impact PASS;
  nox -s docs succeeded.
- No study registered: S1 still gates the refit floor and every replicate row.

## 2026-11-29: impl-review-2 remediation

- Commits 1555ed665 (M1, minors 1-2) and ef42973a6 (minor 3, nits 1-4), pushed. Table in
  impl-review-2.md. Each new witness was checked against its mutation (source copied with its
  sha256, restored, hash checked).
- Validation: ruff and mypy clean; test_replicate_weights 116 passed; links, prose, docs_map,
  summary contract, status registry and refusal codes passed; tests.prose clean; docs_impact
  PASS; nox -s docs succeeded.

## 2026-11-29: impl-review-3 remediation

- Commit 94e756ac5 (B1, nit 1), merged with origin (already up to date) and pushed. Table in
  impl-review-3.md. Mutation check done with sha256 restore. Targeted tests (replicate, score
  assessment, compositions design, docs API and links, summary contract, refusal codes): 9946
  passed; docs_impact PASS.
- Two untracked S1 files from the other agent (`tests/studies/replicate_weight_*.py`) sit in the
  worktree. They were not committed. `ruff check` flags RUF022 in `replicate_weight_laws.py`.

## 2026-11-29: impl-review-4 remediation

- Commit 143c33e95 (m1, m2), merged with origin (already up to date) and pushed. Both mutations
  fail the new L=6 case, and the source was restored and its hash checked. Targeted tests: 3674
  passed. The untracked S1 files `tests/studies/replicate_weight_*.py` were left uncommitted.

## 2026-11-29: S1 declaration

- S1 `replicate-weight-tmle` declared in commit 88c9bd767 (pushed); `s1-declaration.md` holds cells,
  R, gates, red reading, pilot plan, timings, budget and placement (cloud, one runner). Not run;
  `PILOT_READ = False` refuses a declared run. Design test 34 passed; subject differential 74
  passed with 9 of 9 clauses bound; smoke of the pilot (2 draws) and primary driver (2
  replicates) ran. No src/ defect found.
- Deviations from plan rev 6 section 5.1, each with its reason:
  1. Primary phase: the plan is silent. Chose (L) BRR on A31, 1,000 replicates, (EY0, EY1, ATE):
     the study's lead arm on its middle cell.
  2. No pending comparator on the record: a pending Reference needs its runner files, which
     belong to the later comparator PR; the 200-draw comparator inputs regenerate from seeds.
  3. B cells' (L) arms are stamped from one fit through the package's replicate operator, since
     fold allocation follows each type's group codes; a design test checks the stamp equals the
     type's own fit in sample and cross-fitted with `id=psu`.
  4. IID and cluster-IC controls come from `influence_variance` on the fitted curve; the Fay and
     JKn mutations are type "other" declarations with the wrong constants (Fay needs `id=psu`).
  5. `p_not_recalibrated` is read as a paired ratio against (L) BRR, like the other controls.
  6. G1 and the withheld share read the two-sided exact 99% interval: G1 passes 0.94 at coverage
     0.93 with a 0.015 share, so one withheld pilot draw in 400 withdraws that (R) type.
  7. The red reading's "coverage consistent with 0.95" is read as the coverage interval's upper
     end at or above 0.95.
  8. Measured timings are far below the plan (refit 0.015 s, not 0.1 s; config-B fit 0.75 to
     3.9 s, not 10 s): budget 56 CPU-h, not 260.
  9. Kurtosis for sizing is the maximum over a cell's positive arms.
  10. `Q_BOUND` = 26.4 from a conservative normal-tail bound on the outcome.
  11. Shared edits: the properties module joins `UNCOMMITTED_MODULES` and `SYNTHETIC_MODULES`,
      with nine witness rows in `clause-bindings.csv`; the binding search needed a 2,000-draw
      synthetic budget on A31, P and UW (at 200 draws G0 always fails, so G2 never decides alone).
  12. Bootstrap replicate columns draw from their own stream seed, so the bootstrap does not move
      the other arms' draws.
  13. Band coverage is reported, a t-referenced replicate band, not gated.
  14. Levers change only by a declaration edit plus a re-pilot, before any verdict.
  15. No `--shard`: one runner's share (about 12 h) is under 24 h.

## 2026-11-30: S1 design-review remediation

- Commit cf83f210d (pushed) resolves design-review.md: 8 of 8 findings fixed, none
  rejected. The resolution table is appended to design-review.md, and s1-declaration.md is
  updated. Not run; `PILOT_READ = False`.
- Further deviations, each with its reason:
  16. Per-cell R. `SIZED_REPLICATES` replaces the single `PROPERTY_REPLICATES`, which is now
      the floor, and `R_CAP` rises to 40,000. Reason: B1. A correct arm centres below c4
      (oracle 0.972 at df 15; A15 (L) 0.957; A31m (R) JKn 0.952), so a family R sized at c4
      false-reds about 0.9 of the time.
  17. The sizing rule is each cell ≥ 0.90 at the plug-in centres, then the weakest cell steps
      until the family false-red chance is ≤ 0.25 (declared `FAMILY_FALSE_RED_CEILING`). This
      replaces the family-pass ≥ 0.95 rule at c4 and follows the guide's "Calibration budgets
      across arms" route for small pilots. At the planned centres the false-red chance is
      0.245.
  18. The red reading's reference is the arm's pilot plug-in centre, not 1 (the guide) and not
      c4 (rev 6). Reason: S1. The law's oracle ratio and the in-sample fit effect both sit
      below 1 for a correct variance. It is read per arm, not per layout and type, because the
      layout oracle (0.972 at L15) would still send A15 (L) reds to defect suspect.
  19. The df-floor move fires only on a calibration failure. A new A31m (R) clause reads A31's
      (L) arms. Reason: S1.
  20. The withheld rule is the one-sided 99% binomial quantile at rate 0.015 (12 of 400), not a
      zero-tolerance upper end. Reason: S3.
  21. (L) Fay and JKn on two-PSU-per-stratum cells are declared identities of (L) BRR, published
      but not counted in the sizing. Reason: N1.
  22. The declared primary refuses before the pilot is read. Reason: N2.
  23. The budget excludes the pilot (`BUDGET_CPU_HOURS` 79 for 62.6 CPU-h of work;
      `PILOT_CPU_HOURS` 5.3). Reason: N3.
  24. The SE-ratio SD is the larger of the formula's and the oracle influence SD. Reason: N4.
- Validation: the design test 43 passed; the design, driver and line-ending tests 1,241 passed; the property differential slice 74 passed (9 of 9 clauses still bound); TestDeclaredRules, TestPropertyDifferential, provenance, docs_map and property_loops 225 passed; ruff (whole tree) and mypy on the S1 files clean. The revised pilot was smoked at 2 draws on all cells (200 oracle draws), 4 draws on 5 cells and 80 draws on A15 and A31m (4,000 oracle draws); all ran. The primary smoke ran through `regenerate.py --replicates 2` and failed only the expected gates.

## 2026-11-30: S1 design-review-2 remediation

- Commit e24432a2b (pushed) resolves design-review-2.md: 7 of 7 findings fixed (B1, S1 to
  S3, N1 to N3), none rejected. The resolution table is appended to design-review-2.md, and
  s1-declaration.md is updated. Not run; `PILOT_READ = False`. No estimator code under `src/`
  changed, and no defect was found there.
- Further deviations, each with its reason:
  25. Sizing on the predictive pass, Phi((1.07 - h - c)/tau) - Phi((0.93 + h - c)/tau) with
      tau = hypot(sd, se_c). Reason: B1. The plug-in pass treated the pilot's centre as exact.
      A centre near a band edge with SE 0.007 to 0.017 overstated the pass.
  26. Extended pilot (`PILOT_PLAN`): the A cells read their variance factor from 4,000 shared-point
      (L) draws, A31m from 40,000 (L) draws plus 2,000 per (R) type, the single-part cells from
      1,600, and the oracle from 160,000 draws per layout. Reason: B1. This brings the binding
      centre SEs to about 0.004 (`CENTRE_SE_TARGET`). The shared point is checked to 1e-8.
  27. `FAMILY_FALSE_RED_CEILING` is 0.10, reached by a greedy step (the largest gain in log pass per
      CPU second, stopping when nothing gains). The family step runs only when every cell is sized.
      Reason: S3. At the planned values the false red is 0.0997.
  28. The red reading's reference is the layout and type's oracle ratio with a per-class fit
      allowance (in_sample 0.025, misspecified_refit 0.04, cross_fit 0.025; sources in
      `FIT_ALLOWANCES`). This replaces deviation 18. Reason: S1. The arm's own plug-in centre
      contained the arm's own fit factor, so a defect moved its own reference. The pilot's
      stop rule fires when a fit factor's 99% interval lies wholly outside 1 ± a, not when its
      point does. Reason: a point rule would stop on pilot noise alone.
  29. The df-floor clause compares with the reference's lower 99% bound,
      oracle (1 - a) - 2.576 se_oracle, and reads red rows only (a green row is never a
      calibration failure). Reason: B1.
  30. Two new mutation controls, each with its power checked. The first is
      `fay_with_one_minus_rho` (a real design, expected ratio sqrt(1 - rho), below 0.8). The
      second is the A31m (L) arm under misspecification, promoted from a diagnostic to a control
      for the (R) refit path (paired with (R) BRR, above 1.2). `DIAGNOSTIC_PAIRS` and
      `DIAGNOSTIC_GROUPS` are removed. Reason: S1 and N3. Clause binding is 11 of 11.
  31. `PILOT_ROUTE` declares the statuses sized, extend and diagnose. It declares the extension
      (`--extend DIR --cells CELL`, doubling, capped at `EXTENSION_FACTOR_CAP` = 4 times the
      plan), the diagnosis outcomes and the merge rule. Reason: S2. `extend` had no exit.
  32. The summary column `expected_se_ratio` (c4) is replaced by `reference_se_ratio` and
      `reference_allowance`. Reason: N1.
  33. The oracle Monte Carlo writes its chunk raw moments (`pilot-oracle-moments.csv`), and the
      post-pilot test rebuilds the summary from them and recomputes chunk 0. Reason: N2.
  34. A31m joins `DIFFERENTIAL_DESIGN_CELLS`, and `_aligned` cuts paired cells to the shorter
      requested range before pairing. Reason: the A31m control needs a binding witness. The
      extended plan gives A31m's parts unequal counts, which broke the pairing on the pilot
      smoke ("20 of 400 replications").
  35. No `--shard`. The run is 88.3 CPU-h of work (budget 111 with margin), under the declared
      `ONE_RUNNER_WORK_CEILING` of 90, so it fits one 4-vCPU runner in about 23 h. That is tight.
      The post-pilot test fails if the re-sized work exceeds 90 without a shard. The pilot is
      13.8 CPU-h of work (`PILOT_CPU_HOURS` 17.4).
- Validation:
  - The design test passed 51.
  - The design, driver and line-ending tests passed 1,250.
  - The property differential slice passed 76, with 11 of 11 clauses bound.
  - TestDeclaredRules, TestPropertyDifferential, provenance, docs_map and property_loops passed
    225.
  - Ruff (whole tree, check and format) and mypy on the S1 files are clean.
  - The extended pilot was smoked at 4 draws on every cell with 2,000 oracle draws, and an A31m
    extension doubled its counts. Both exited 0.
  - The primary smoke (`regenerate.py --replicates 2`) failed only the gates expected at 2
    replicates.

## 2026-11-30: S1 design-review-3 remediation and the X129 default library

- Commit f38af531a (pushed) resolves design-review-3.md: 7 of 7 findings fixed (S1 to S3,
  N1 to N4), none rejected. The same commit applies the X129 learner policy to config B, which
  keeps its ensemble. The resolution table is appended to design-review-3.md, and
  s1-declaration.md is updated. Not run; `PILOT_READ = False`. No estimator code under `src/`
  changed.
- Further deviations, each with its reason:
  36. `R_CAP` is 60,000. Reason: S1. A15 and A31m sat at the 40,000 cap with no headroom.
  37. New `power_fallback` status and red-reading clause. A cell that misses the sizing rule
      on power alone runs at its count and keeps its gate. Its designed pass and the family
      false red are stated (`POWER_FALLBACK_PASSES`, `STATED_FAMILY_FALSE_RED`). Its red row is
      a power-shortfall red: not a defect suspect, and it moves no df floor. `diagnose` now
      means only a fit factor outside its allowance. Reason: S1 and the coordinator's decision.
      The fallback also covers a cell whose extension is exhausted with its SE still above
      tolerance, because the predictive pass already carries that SE.
  38. The family step takes no step that would carry a shard past 90 CPU-h. Reason: with a
      family-only miss, the greedy step could otherwise push every cell to the cap.
  39. `--shard i/2` and `--merge`, partitioned by cell (`SHARD_PLAN`: 45.4 and 42.8 CPU-h of
      work). Reason: S2. The "disjoint, declared seed streams" are each shard's (stream, cell,
      replicate) labels. Seeds stay functions of the key, so the merge is byte-identical to an
      unsharded run; a per-shard stream would have made the results depend on the shard
      count. The merge fits only the primary. The 90 CPU-h ceiling is checked per shard.
  40. The extension trigger is the SE alone: above 1.25 times the cell's planned SE, whether or
      not the cell is sized. `CENTRE_SE_TARGET` is removed. Reason: N2. A trigger that depends
      on the centre's value is optional stopping.
  41. The fit factor's SE is a joint bootstrap over the shared-point draws (N3); the
      allowances' sources are stated with their SEs and limits (N1); the committed pilot
      files' hashes enter `CONFIGURATION` and so the manifest (N4).
  42. Config B keeps its ensemble, and the arm certifies no learner. No registration string
      names a learner class: the config descriptions key the configuration, and config A is
      described as the correctly specified arm. Reason: the X129 decision (plans
      guide/decisions.md, X129 Path B, 2026-11-29; guide/x129-assessment.md) and guide/studies.md
      #1107, which allows the default library but requires it only at no more cost. Seconds per
      fit, same cells, same machine, single-threaded:

      | cell | B15 | B31 | B63 | S3 | U | P | R0 |
      | --- | --- | --- | --- | --- | --- | --- | --- |
      | default library | 10.12 | 12.99 | 17.63 | 16.39 | 29.19 | 13.02 | 37.92 |
      | ensemble | 0.70 | 2.31 | 3.90 | 0.89 | 1.74 | 1.80 | 7.30 |

      The default library would have made the run 347.6 CPU-h (budget 435) on five shards and
      the pilot 56.2 CPU-h (budget 70.3). A first pass switched config B to it; the switch is
      reverted, and `FIT_SECONDS` keeps its committed values, which the re-timing matches.
  43. The refit-path control has a deliberate-mutation witness: the refit's learners are frozen
      to the full-sample fits on 12 A31m draws. The ratio reads 0.94 mutated and 1.39
      unmutated. Reason: S3.
- Budgets: the run is 88.4 CPU-h of work (`BUDGET_CPU_HOURS` 111); the shards are 45.4 and
  42.8 CPU-h; the pilot is 13.8 CPU-h of work (`PILOT_CPU_HOURS` 17.4). The family false-red
  chance at the plan is 0.0987, with no fallback cell.
- Validation:
  - The design test passed 54 and the shard test 6; with the driver and line-ending tests, 1,259
    passed.
  - The property differential slice passed 76, with 11 of 11 clauses still bound.
  - TestDeclaredRules, TestPropertyDifferential, provenance, docs_map, property_loops and the
    continuous_time_longitudinal shard tests passed 231.
  - Ruff (whole tree, check and format) and mypy on the S1 files are clean.
  - A real 2-shard smoke (`--replicates 2`, 20 and 28 keys) merged with exit 0, reusing all 48
    checkpoints. An earlier 5-shard smoke under the default library also merged. Its first
    merge was correctly refused: the tree had changed under two shards, and the resume key
    holds the git state.
  - The primary smoke failed only the gates expected at 2 replicates.

## 2026-11-30: S1 design-review-4 remediation

- Commit 82446c9cc (pushed) resolves design-review-4.md: 5 of 5 fixed (S1, N1 to N4), none
  rejected. The resolution table is appended to design-review-4.md, and s1-declaration.md is
  updated. Not run; `PILOT_READ = False`. No estimator code under `src/` changed.
- Further deviations, each with its reason:
  44. A power-shortfall red needs the finite-sample interval condition. Reason: S1. A fallback
      cell's interval wholly outside the allowance band stays a defect suspect, as
      guide/studies.md "Red cells" requires. This replaces the coverage-only reading of
      deviation 37.
  45. `calibration_failure` reads a fallback cell's rows like any other, so the df floor can fire
      on a fallback A15 row. Reason: S1. Each of its conditions lies beyond any power shortfall
      inside the allowance.
  46. `POWER_FALLBACK_FLOOR` = 0.5 and a `reporting_only` status (`G0_REPORTING_ONLY`): the
      positives gate on G1 and G2 alone, the summary carries `g0_gated`, and the family false
      red is stated without the cell. Reason: N2. A gate whose red is more likely than not
      carries no evidence.
  47. `PILOT_ROUTE["shards"]`: rebalance `SHARD_PLAN` by cell, or add a shard, when the sized
      counts carry a shard past 90 CPU-h. Reason: N3.
  48. The declared merge path is tested with stand-in fits. Reason: N4. design-review-3.md's
      family false red is corrected to 0.0987 (N1).
- Validation: the design test passed 55 and the shard test 7; with the driver and line-ending
  tests, 1,261 passed. The differential slice passed 76. TestDeclaredRules,
  TestPropertyDifferential, provenance, docs_map, property_loops and the
  continuous-longitudinal shard tests passed 231. Ruff (whole tree) and mypy on the S1 files are
  clean.

## Design review 5

- Commit e259c9fb1 (pushed) resolves design-review-5.md: 2 of 2 fixed (S1, N1), none rejected.
  The resolution table is appended to design-review-5.md, and s1-declaration.md is updated. Not
  run; `PILOT_READ = False`. No estimator code under `src/` changed.
- Further deviations, each with its reason:
  49. The 0.5 floor applies per counted arm, and `G0_REPORTING_ONLY` is keyed `cell__arm`.
      Reason: S1. A cell's pass multiplies its arms, so a cell-level floor dropped the gate of
      well-powered arms. This replaces the cell-level reading of deviation 46, and a fallback
      cell is always `power_fallback`, never a `reporting_only` status.
  50. A reporting-only row keeps G0's defect clause (`g0_defect`): red, and a defect suspect,
      when the interval lies wholly outside the allowance band or wholly outside [0.93, 1.07].
      Reason: S1, guide/studies.md "Red cells".
  51. `calibration_failure` reads the intervals, not `passed`. Reason: S1. This replaces the
      "green row is never a calibration failure" reading of deviation 45.
  52. The declaration states a reporting-only cell's cost at its capped count. Reason: N1.
- Validation (project venv): the design, shard, driver and line-ending tests passed 1,261. The
  differential slice passed 76. TestDeclaredRules, TestPropertyDifferential, provenance,
  docs_map, property_loops and the continuous-longitudinal shard tests passed 231. Ruff (whole
  tree) is clean, and mypy reports no errors in the S1 files.

## Design review 6 and the pilot brief

- Verdict: queue as is. Commit da16ef672 (pushed) fixes both nits: N1 adds an in-band guard to
  `calibration_failure` with a test that pins it, and N2 corrects the witness comment. The
  resolution table is appended to design-review-6.md.
- Commit 283db93a3 (pushed) makes the pilot resumable, a test-code change outside `src/`.
  - Outside the driver the pilot kept no checkpoints. It now keeps each finished key under
    `<output>/checkpoints` and each oracle chunk under `<output>/oracle-chunks`.
  - `pilot-run.json` pins the arguments and the commit, so a resume that differs is refused.
  - Smoke on A15 at 2 draws with 2,000 oracle draws: a run killed with SIGKILL resumed, reused its
    26 keys, and wrote the same pilot files as an uninterrupted run. A changed `--draws` was
    refused.
- Further deviations, each with its reason:
  53. `calibration_failure` has an in-band guard. Reason: design review 6, N1.
  54. The pilot is resumable. Reason: the runner brief needs a relaunch to keep its draws.
- Runner brief: `s1-pilot-brief.md`.
  - It runs on the cloud with one runner: 13.8 CPU-h, about 5 hours to a pushed result. The
    local queue is busy with item 63.
  - The runner commits the pilot files to `tests/canonical/replicate_weight_tmle/` on a new
    branch `claude/x2-s1-pilot`.
- Validation: the design, shard, provenance, docs_map and driver tests passed 279. Ruff (whole
  tree) is clean, and mypy reports no errors in the S1 files.

## Pilot read and the run brief

- The pilot artifacts (`claude/x2-s1-pilot`, `e863c1025`) are merged into the row branch. Commit
  9e1de8e96 (pushed) reads them. The reading is clean: no diagnose, no extend, no withheld refit, no
  fallback or reporting-only arm, every lever met, every control's power at 1, and a family false
  red of 0.0984. The note is `s1-pilot-reading.md`.
- `SIZED_REPLICATES`:

  | A15 | A31 | A63 | B15 | B31 | B63 | A31m | S3 | U | P |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | 12,000 | 6,000 | 5,600 | 11,200 | 5,600 | 5,600 | 11,600 | 8,000 | 5,600 | 5,600 |

  `PILOT_READ` is True.
- Further deviations, each with its reason:
  55. `SHARD_PLAN` is rebalanced by cell on the pilot's measured seconds: shard 1 holds A63, B63, U
      and R0 (24.6 CPU-h), and shard 2 the rest (24.4). Reason: the old split was 16.1 and 32.0. No
      count or seed moved, and the recomputed sizing is unchanged.
  56. `BUDGET_CPU_HOURS` is 62, the larger of the smoke-priced and the pilot-measured work with the
      margin. Reason: the pilot-measured work with its margin was 61.5, which exceeded the
      smoke-priced budget's upper bound of 61.43 by 0.07. The budget test now reads both.
  57. `PILOT_FILES` adds `pilot-run.json` and `pilot-failures.csv`, so the manifest's pilot hashes
      match the committed files. Reason: the hash check failed on `pilot-run.json`.
  58. The pre-pilot tests are adjusted:
      - the planned-sizing tests read the plan, not `SIZED_REPLICATES`;
      - the shard pre-pilot refusal test is removed;
      - the oracle-chunk check compares only that chunk's own columns.

      Reason: these tests assumed `PILOT_READ` False, or that the union moments table never
      carried missing columns.
- Run brief: `s1-run-brief.md`.
  - Two cloud shards, each with its own run branch and data branch, both at `9e1de8e96`, with
    `uv sync --locked` and Python 3.13.14 so the resume keys match.
  - The shard tarballs are pushed to the data branches in 40 MB parts: a partial push at half, and
    a complete push at the end.
  - The coordinator then runs the merge on `claude/x2-s1-results`.
  - Smoke under the new plan, at 2 draws per cell: shard 1 had 14 keys and shard 2 had 34, and the
    smoke merge completed.
- Validation:
  - the design, shard, driver and line-ending tests passed 1,271;
  - the differential slice passed 76;
  - TestDeclaredRules, TestPropertyDifferential, provenance, docs_map, property_loops and the
    continuous-longitudinal shard tests passed 231;
  - ruff (whole tree) is clean, and mypy reports no errors in the S1 files.

## 2026-11-30: S1 merge, reading and registration

- Merge: both shard data branches (shard 1 at `44a9927fc`, shard 2 at `bbc1292f2`) were
  reassembled and merged under the locked environment on Python 3.13.14. The merge reused
  187,600 checkpoints and fitted only the primary. The artifacts were committed at `99a003563`
  on `claude/project-thread-xe2yph`.
- Reading (`s1-reading.md`):
  - the primary passed 3/3;
  - all 56 property rows passed (41 positives, 13 controls, 2 diagnostics), so there is no red
    cell and nothing to classify;
  - the df-floor clause does not fire, so `REPLICATE_DF_FLOOR` stays 15.
- Registration deviations:
  59. The rows are `T59`, not `T57`, because `T57` and `T58` were already taken.
  60. The rows key `outcome_by_arm=True` beside `replicate_type` and `replicate_variance`.
      The support cases set `estimands=("ey0", "ey1", "ate")` to match family `P1`. Reason: a
      default fit also reports ATT and ATC, which take another family and read experimental.
  61. The bootstrap at 15 strata (A15 and B15) is left out of the bootstrap rows. Reason: its
      effective design df (about 13.95) keys `replicate_below_floor`, even though its cells
      passed. The page and `replicate-weights.md#validation` state this.
  62. `declared_cells` takes `dgp=CellLaw(name)`, whose `truth()` returns `study.TRUTHS`.
      Reason: `dgp=None` broke the shared truth and law-reuse checks. The change is result
      neutral, and Python module hashes are not gated.
  63. `test_method_evidence` gains a per-row rule for `replicate_variance` (in
      `ENDPOINT_GATED_PROPERTIES`). Each positive is read on its SE-ratio band, the lower end of
      its coverage CI and its bias equivalence. Each control is read on its declared side of the
      paired SE ratio. The UW control is read on a bias CI beyond twice the margin.
  64. Defect fixed: the F28 refit-floor refusal in `src/cleverly/inference/replicate.py` was
      not an f-string, so it printed a literal `{floor}`. The message now formats the floor.
  65. Stale "provisional / not yet registered" wording was updated in several places:
      - the messages `_support.REPLICATE_BELOW_FLOOR_REASON` and `replicate_refit_floor_plugin`;
      - the comment on `REPLICATE_DF_FLOOR`;
      - the `weighting.py` docstring;
      - scope-and-refusals, roadmap X2 (both places), the natural-extension verdict,
        inference.md, data-design.md, replicate-weights.md (new Validation section),
        evidence.md, the technical-reference matrix (new family row), capabilities.md (new map
        row, plus a `MAP_ROWS` entry), and the learned-weighted page's pointer.
  66. `test_the_record_declares_every_arm_and_its_own_seeds` now expects the slug to be
      registered exactly once. Reason: it had assumed the study was unregistered.
- Validation (targeted only):
  - replicate weights, design, shards, support rows, provenance, docs_map and line endings:
    2,205 passed, after the design-test fix;
  - test_method_evidence -k replicate: 59 passed, 12 skipped;
  - declared run, design and capability map: 135 passed;
  - inference-status registry, capability map and links: passed;
  - the differential slice for `replicate_weight_tmle`;
  - `nox -s docs` passed, ruff over the whole tree is clean, `mypy` (src) reports no issues,
    and the touched test files have no new mypy errors against a HEAD baseline;
  - prose: the ledger is unchanged, and docs_impact passes.

## 2026-11-30: post-run review remediation

`post-run-review.md` holds the resolution table.

- M1: `T59.linearized_stacked_brr_estimated` was dropped. The key records only the
  `weights_estimated` flag, so the row cannot be narrowed to post-stratification. The sources
  (Rao 1994, Section 3; Judkins 1990, p. 224) cover recalibrating post-stratification and GREG
  calibration per replicate, but give no result for raking or nonresponse models. A fit with
  estimated weights now reads experimental, naming the nearest row and the `weighting` axis. A
  witness test pins this, and the condition is stated in the docs, the row limit and the
  `weighting.py` docstring.
- m1: the refusal tests assert the rendered floor, and the pre-fix string fails both.
- m2: the in-sample JKn rows carry a limit for two PSUs per stratum.
- m3: the data-design.md sentence is qualified by type, route, splitting and df.
- n1: the locator is computed.
- n2: `CellLaw` is declared in `provenance-revisions.md`.

## 2026-11-30 20:10Z handoff state (for a successor)

- **cleverly-tmle PR 1 is #951**, from branch `claude/project-thread-xe2yph`. It holds the code, the S1 artifacts, the T59 registration and the docs, and it was merged with main at 748d3ebf4. CI fix round 1 is f6408f147.
- **CI fix round 2 is in progress, not yet pushed.** These failures on f6408f147 are being fixed:
  - the property-differential binding witnesses for replicate-weight-tmle, lost in the merge;
  - the `test_t20_the_dependence_readers` call to `_adaptive_qualifiers`, whose signature main changed (X129 Donsker gate);
  - the asymmetric-audit and interval-audit screens, which lack the replicate-weight-tmle row (regenerate with the tooling);
  - the `test_estimator_contract` root-export pin, which lacks ReplicateDesign;
  - the dose_response_study method-field classification of `inference.replicate_variance`;
  - two OVB tests that monkeypatch `omitted_variable.influence_variance`, which X2 replaced with the replicate operator, so they must patch the real seam and keep their witnesses;
  - `tests (3.13 once, shard 1/5)`, whose runner was lost (likely memory or time): check the X2 once-tier modules against tests/memory_budget.py and ci-budget.json.
  Also run every unit test module main changed since the merge base, before pushing.
- **docs-impact:** the PR body (copy in `rows/X2/pr1-body-final.md`) carries waivers for pull-requests.md, testing-strategy.md and collaborative-tmle.md. Body edits from this session do not start a docs-impact run, so the next push clears it.
- **After green CI:** admin-merge #951 as a merge commit, tell the coordinator, update TRACKER row 104, then plan PR 2 (LTMLE, SDR, IPSI, binned survival, study S2) per plan.md rev 6.1.

## 2026-11-30 22:50Z paused by Eric (release and studies only)

- **PR #951 head is 53ae35e96** on `claude/project-thread-xe2yph`: the fourth main sync plus every CI fix found so far.
  - Main took natural-extension parts (aw) and (ax), so X2's part is now (ay). The support rows stay T59.
  - CI on 75e4400f0 failed only `test_omitted_variable_plugin_design`, which is fixed in 53ae35e96.
- **Not yet verified on 53ae35e96:**
  - one unknown failure, at 96% of the run of test_method_evidence, test_interval_audit and test_asymmetric_audit (few-cluster cases excluded); identify it first;
  - the `-k replicate` sweeps (capability row sweep, refute sampled, planned fits refit);
  - the property-differential replicate slice;
  - docs_impact against `rows/X2/pr1-body-final.md`, and `nox -s docs`.
- **PR body:** the GitHub body equals `rows/X2/pr1-body-final.md`. Its waivers clear docs-impact on the next push.
- **On resume:** read CI on 53ae35e96 and fix any reds. If main moved again, merge it and run the targeted modules. Then admin-merge #951 as a merge commit and update TRACKER row 104. Then plan PR 2 (LTMLE, SDR, IPSI, binned survival, with study S2) per plan.md rev 6.1.

## 2026-11-30 23:05Z PR 1 merged

- Eric merged cleverly-tmle #951 at head 800f96338 (merge commit 54ff6300c) after the fifth main sync.
- PR 2 (LTMLE, SDR, IPSI, binned survival, study S2) stays paused under Eric's 11-30 pause (release and studies only). On resume, plan PR 2 per plan.md rev 6.1 on a fresh `claude/project-thread-xe2yph` from main.

## 2026-12-02 PR 2 started (thread "Start X2 PR 2")

- Plan: `rows/X2/plan-pr2.md` rev 1 (addendum to plan rev 6.1, code at tmle main f87df5c7). Plan review (Opus medium) running; findings go to `rows/X2/plan-pr2-review.md`.
- Code on cleverly-tmle `claude/project-thread-fx9gox` (no PR): containers take `replicates=` (from_frame, from_long_panel, from_time_to_event; LongitudinalTreatment, binned TimeToEvent, LongPanel), interim refusal deleted; LTMLE/SDR/IPSI (L) stamped per draw before the median; LTMLE (R) via `_replicate_refit` (no floor); refusal rows (bootstrap, policy_weighted, jackknife beside, cross-fit refit, SDR/IPSI refit, baselines `api_redirection`); PSU-balanced folds under `strata=`; longitudinal key options + `unbalanced_psu_folds`; tests `tests/unit/test_replicate_weights_longitudinal.py` (30 pass).
- Bug fixed on the way (PR 1): `unmeasured_estimand_plugin` was not among the cluster statuses a replicate fit replaces, and it withheld every refit replicate (refit_withheld now uses ESTIMAND_FLOOR_STATUSES, as the jackknife does).
- Next: plan-review remediation; centring check (plan-pr2 2.8); TARGETING_CURVE_REFUSAL roadmap; sweep kinds and plot family; docs; S2 law/learner/design test/declaration, design review, pilot runner.

## 2026-12-02 03:40Z handoff state

- tmle `claude/project-thread-fx9gox` (no PR yet) at 2b1a1307: PR 2 code, tests (59 in `test_replicate_weights_longitudinal.py`), S2 declaration (`tests/studies/replicate_weight_ltmle*.py`, `test_replicate_weight_ltmle_design.py`), and the implementation-review remediation (plan-pr2 section 11).
- S2 law changed from plan 5.2 (plan-pr2 section 11). `PILOT_READ = False`.
- Next: S2 design review (Opus medium) -> fix -> pilot brief -> coordinator starts runner (`python -m tests.studies.replicate_weight_ltmle --pilot DIR`); meanwhile docs (m7 list in impl-review-pr2.md and plan-pr2 section 7) and `provenance-revisions.md` entry for the S1 laws-module edit.

## 2026-12-02 05:00Z handoff state

- tmle branch at 73975dbc: remediation, docs (roadmap X2 entry still to finalize after S2), S2 review-1 fixes.
- S2 design review round 1 committed (`s2-design-review.md`); round 2 running -> `s2-design-review-2.md`.
- Next: on a clean round 2, write `rows/X2/s2-pilot-brief.md` (cloud runner, ~0.5 CPU-h; output outside the tree, results copied to `tests/canonical/replicate_weight_ltmle/pilot/` on branch `claude/project-thread-fx9gox-s2-pilot`), ask the coordinator to start the runner, read `pilot-decision.csv`, set PILOT_READ, review again, brief the declared run.
- Docs still to do at PR time: docs_impact waivers (list in this session's run), evidence page, index.md, roadmap X2.

## 2026-12-02 03:50Z S2 pilot read: extend

- Pilot 1 (tmle c8a4af41, merged into the row branch): decision `extend`. (L) centre 0.971 (SE 0.011), pass 0.881; (R) BRR 0.986 (pass 0.977, withheld 3/400, spread ratio 1.007); (R) JKn 0.972 (pass 0.900); coverage 0.945-0.947, bias < 0.01 SD; controls 0.683 / 1.243 / 1.403, all on their sides. CPU: (L) 0.16 s, (R) BRR 0.86 s, (R) JKn 1.7 s per draw.
- Declared extension (2x, once): brief `rows/X2/s2-pilot-extend-brief.md`, runner requested.

## 2026-12-02: S2 pre-run review 3 and declared-run brief

- Round-3 review (`s2-design-review-3.md`): fix then run. B1 (paired summary raised on withheld
  draws; latent in S1) fixed with a test; M1 (G0 red reading could never apply) now uses S1's
  allowance band [0.967, 1.017]; minors fixed (pilot comment, status line, withheld clause,
  frozen clause, post-pilot gap/same-factor checks). tmle 5a7d6609.
- Run branch `claude/project-thread-fx9gox-s2-run` pinned at 5a7d6609; brief `s2-run-brief.md`
  (cloud, unsharded, about 1 hour); checkpoints to `claude/project-thread-fx9gox-s2-run-ckpt`.
- Next: runner reports; read against RED_READING; register T60 rows; evidence page; docs; PR.

## 2026-12-02: S2 run passed; registered; PR #979 open

- Declared run (runner, 5a7d6609, ~40 min): 3/3 primary, 7/7 property rows pass; (R) BRR withheld 95 of 5,600 (allowance 106).
- Merged main (3 conflicts: _support.py joint_learner option, _jackknife_data_refusal, provenance-revisions).
- Registered: rows G67 (4), cases, descriptions, evidence page, grid, docs. Registration review (`s2-registration-review.md`) fixed.
- PR esbraun/cleverly-tmle#979 (body `pr2-body.md`), subscribed. Next: green CI -> admin-merge -> tell coordinator -> TRACKER row via plans PR; R comparator follows later (non-blocking). Runner scratch kept until merge; branches `-s2-run`, `-s2-run-ckpt`, `-s2-pilot` can be pruned after merge.

## 2026-12-02 12:35Z: PR 2 merged

- CI fixes before merge: SDR/IPSI methods pass `replicate_variance`; sampled SDR replicate refusal
  pinned; repeat witness named; seed root 20261202 declared shared (auxiliary); S2 added to both
  interval-audit screens and `asymmetric_audit.CURRENT`; S2 clause bindings; SurvivalDRTMLE
  `REPLICATES_REFUSAL` row on scope-and-refusals.md. Two main merges (conflicts only in
  natural-extension-verdicts.md and provenance-revisions.md).
- esbraun/cleverly-tmle#979 admin-merged at 86ae852d after 32/32 green checks.
- Open: R comparators for S1 and S2 (non-blocking, local queue). Runner branches
  `claude/project-thread-fx9gox-s2-run`, `-s2-run-ckpt`, `-s2-pilot` are idle; the cloud proxy
  refuses branch deletes, so weekly branch hygiene prunes them. Runner scratch can be deleted.
