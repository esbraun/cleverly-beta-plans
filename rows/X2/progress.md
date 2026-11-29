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
