# Fix-9 implementation review 2: stages PR 4 and PR 5

Reviewed `claude/project-thread-3rxpsh` at `4f79451f` (rebased onto origin/main `1e5fd2cc`), in a
worktree pinned at that sha. The diff base is `b588fcbf`, the rebased last PR 1 commit. The plan of
record is rev 3.4: sections 3.6, 3.7 and 3.8, witnesses W11 to W16, and 5.3's pin rules.

## Verdict

**Fix, then re-review.** No blockers, 3 majors, 3 minors, 2 nits. The steps, the resolution rule, the
cluster warning, the W16 trim fix and the truncation dispatch are correct, and 15 of 16 targeted
mutations were killed. The majors are a fast-tier break the targeted run found, a W13 row set
that misses the discrete-dose half of the table (a mutation that moves estimates survives), and
5.3's route assertions in the study design tests, which are missing. Each fix is small.

Targeted run (55 files, `-n 3`, pinned worktree): 2,866 passed, 5 failed, 1 skipped. One failure
is the known sequential-pricing tutorial semantics check. The other four are finding 1. Capability
gates (`test_capability_row_sweep.py`, `test_sweep_coverage.py`, `test_capability_row_predicates.py`):
1,214 passed.

## Findings

1. **Major: `test_longitudinal_ratio_trim.py::TestSDR` fails (4 tests).**
   - Evidence: commit `8e3c8a8e` passes the new `trimmed` argument to `partial_weights` positionally
     (`sdr.py:349-351`, 366-368). The test's spy `_recorded_weights.recording` takes six parameters,
     so every call raises `TypeError: ... takes 6 positional arguments but 7 were given`.
   - Effect: the fast tier is red beyond the known failure, and SDR's lmtp weight equivalence for
     `ratio_trim=` does not run at all, including the per-fold threshold and ignored-trim controls.
   - Remediation: give the spy a `trimmed: Any = None` parameter and forward it. With that change,
     all 6 `TestSDR` tests pass at `4f79451f`, so the trim fix leaves static-plan SDR weights equal
     to lmtp's. This shared-test edit is needed and keeps the test's power.
2. **Major: W13 has no discrete-dose rows, and the arm guard has no witness.**
   - Plan: rev 3.4 asks for one row per estimator class "each on a continuous dose or node and on a
     discrete one". `TABLE` holds only the continuous `point`, `panel` and `declared` datasets.
   - Mutation: replace `policy_dose=bool(self.policies) and _has_no_arms(data)` with
     `bool(self.policies)`, and make the longitudinal node-kind test `True`. Every point policy fit
     on a discrete dose then resolves to the classifier. The mutation survives `test_ratio_route.py`,
     `test_policy_point_exact.py`, the two stochastic-categorical files, `test_point_policy_mtp.py`,
     `test_vector_study_spine.py`, `test_point_vector_treatment.py` and `e2e/test_policy_fit.py`
     (291 tests).
   - Effect: the move is real. On a three-level discrete dose with `Shift(1, cap=2)`, `ratio=None`
     changes `ey_policy[+1]` from 1.61465 (density, `NO_DOSE`) to 1.60719 (classifier).
   - Remediation: add discrete rows to `TABLE`: point `TMLE(policies=...)` on a discrete dose, and
     `LTMLE` and `SDR` on categorical nodes, each resolving to density with `NO_DOSE`. Re-run the
     mutation.
3. **Major: 5.3's route assertions in the study design tests are absent.**
   - Plan: 5.3 says "PR 5 adds to each regenerated study's design test an assertion that each
     cell's recorded route is the route its row names". This is the stated guard against an audit
     miss before a study is queued.
   - Evidence: no file under `tests/` outside the three new modules and one mixed-node test reads
     `config.ratio_route`.
   - Remediation: add the assertion to the design tests of every study 5.3 regenerates, before the
     regeneration queue starts.
4. **Minor: the nuisance report names no ratio model on the classifier route, and says nothing
   about it.**
   - The implementer flagged this item. A point fit on either route lists only the outcome model,
     and its report reads "Models: 1 ... no problem these metrics can detect". On the panel kinds,
     the density route lists two `conditional density` rows and the classifier route lists none.
   - 3.8's `nuisance_models` row says "W15 checks the classifier route's report names its
     classifier", so the plan was wrong to call the row working.
   - Since the classifier is now the default, the user's report silently drops the treatment
     model. Remediation: have the report state the omission (or name the classifier's fit summary),
     or open a roadmap item, and amend the 3.8 row.
5. **Minor: W15's route spy covers `refute` only.** The W15 row also names `benchmark` and
   `simulated_confounding` refits, and neither is spied. Remediation: add those two calls to
   `test_w15_every_refit_reads_the_route_recorded_on_the_result` where a kind answers them.
6. **Minor: the cumulative curve on a panel with a categorical node and a continuous MTP node
   has no witness.**
   - Coordinator's question: yes, the "otherwise" case moves estimates. A probe used
     longitudinal-mtp's continuous law at n = 800 with A1 binarized, regimens `(1, NATURAL)` against
     `(1, UP)`, `g_bounds=(0.01, 1)`, and both routes. `_bound_reaches_a_factor` is True. Bounds
     0.01 to 0.3 leave `ey_regimen[s1]` unchanged. At 0.5 the estimate moves by 0.0029 (LTMLE,
     classifier), 0.0032 (LTMLE, density), 0.0058 (SDR, classifier) and 0.0039 (SDR, density), once
     the bound passes the smallest node-1 propensity.
   - Coverage: the other two branches have witnesses. `test_t10_the_bound_moves_a_categorical_reading`
     covers the all-categorical case. `test_vector_density_route.py::test_the_longitudinal_truncation_replay_reaches_the_categorical_factor`
     covers a mixed node on the density route; it is the only test that kills the mutation that
     sends that case to the sweep.
   - Remediation: add the categorical-plus-continuous panel as a W15 row that asserts movement at a
     binding bound.
7. **Nit: three mutation controls patch the code under test only weakly.** W13's placebo control
   and W15's mutation (i) patch `refit` itself, so they show that the spy works, not that `refute`
   picks `result.estimator`. The rule's inputs do not change under a placebo, so the risk is low.
   W16 (b), the clever-covariate identity, is checked on `LTMLE` only.
8. **Nit: two pins drop the old flatness assertion and add no movement check.** These are
   `test_longitudinal_mixed_node.py::test_the_truncation_replay_reproduces_the_fit` and
   `test_mtp_tuned_compositions.py::test_truncation_replay_reproduces_a_tuned_fit`, which keeps only
   `np.isfinite`. The W15 sweep test checks movement on the panel kinds, so no power is lost
   overall. Asserting `trimmed_share > 0` and a nonzero delta at 0.95 would make each test stand
   alone.

## Checks with no finding

- **Per-row, per-fold steps (W11a to W11e).**
  - The step columns come from `_policy_steps` on each branch's `LoweredMap`. Point steps are
    built per policy column (`policy.py:4527-4558`), in the same order as `count`.
  - Longitudinal steps use `plan.fold_plans` on several folds (`_node_steps`).
  - Empirical bounds read `natural[keep]`, the fold's masked (at-risk) training rows, at fit time
    and again at prediction (`_Fitted.train`).
  - The design is `[A, atoms, retained steps, H]`, and constant or atom-equal columns are dropped.
    Duplicate step columns are kept, which the plan allows.
  - `policy_steps="omit"` falls back to `steps=None`.
  - Mutations killed: steps dropped (W11a, W11c, W11d), bounds over the whole sample (W11b),
    bounds over every training row including filler (W11b iii), the opt-out ignored (W11c), and
    the atom-equal drop removed (W11e).
- **Resolution (W13, continuous half).**
  - `resolve_ratio` checks `density_only` first, then dose, bins and `bin_design`.
  - Point code adds the declared-mechanism rule. `ModelSpec`, `TMLE`, `LTMLE` and the survival
    subclasses take `None`, and `methods.py` refuses only an explicit `"classifier"`.
  - Point CTMLE, DR-TMLE and AdaptiveIPTW carry `_density_only_ratio`. Point IPSI fits no policy, so
    it never resolves.
  - The resolved copy is the recorded estimator, and refit, bootstrap and the coverage key read
    its route. The truncation dispatch reads `config.ratio_route`.
  - Mutations killed: the bins rule removed, the declared-mechanism rule removed, and
    `refuse_classifier_settings` made a no-op.
- **isolated_dose_clusters.** The longitudinal warning reads `node_present & uncensored &
  event_free` rows. Mutations killed: every row with filler 0 (W14), and the point warning removed.
  I reproduced C at 2,000 at 12 of 20 draws and S at 2,000 at 0 of 20; the docs state 12 of 20. A
  probe with a declared atom at 0 holding 1% or 30% of rows raises no warning.
- **W16.** The Mechanism and SDR `partial_weights` apply only the lower limit on touched rows of
  `has_policy` plans. Static plans take the old path, and the static two-node test compares the
  fit before and after the fix for exact equality. Mutations killed: the Mechanism fix reverted
  (LTMLE, both routes) and the SDR fix reverted (SDR, both routes).
- **Truncation.**
  - The `policy_ratio` rule refuses the point `g(W)` axis on all nine point kinds, and its removal
    is killed on all nine. The vector-on-density exception applies only where a policy moves a
    categorical component (`166516fb`).
  - The longitudinal sweep, with the fitted-row reproduction check, runs only when the bound
    reaches no factor. Forcing "never reaches" kills t10's categorical reading, and forcing mixed
    nodes to the sweep kills the vector-density test.
- **W15 registration.**
  - `FITS` has 12 kinds (four shapes by three routes). All of them are in `KINDS`, through
    `_MTP_ROWS`, and in the plot matrix, through `_MTP_EXPECTED`. M2, M4 and M5 are extended to
    them.
  - The `family:mtp` exemption was already removed on main by #652 (`ad23570e`), not by this
    branch.
  - Representer and trim-composition mutations (iv) to (vi) are present and assert what W15 names.
- **density_bins bit-identity.** `test_the_classifier_route_ignores_density_bins_bit_for_bit`
  lifts the refusal in all three importing modules and compares point and `LTMLE` estimates
  exactly.
- **The implementer's "plan was wrong" items.** All five are confirmed:
  - hazard refuses `ratio_trim` (already so at `b588fcbf`);
  - dose-response takes no `ratio`;
  - `canonical_mtp_policy_variance.boundaries_fit` is a fifth helper that needs bins only on the
    density route, which is result-neutral by the bit-identity test;
  - the warning rate is 12 of 20, not 15 of 20;
  - the nuisance report does not name the classifier (see finding 4).

## Shared-test edits

| edit | needed? | power kept? |
| --- | --- | --- |
| `ratio="density"` pins: `e2e/test_oracle_shift`, `test_assessment_contract`, `test_density_bins_consistency`, `test_longitudinal_mtp_design`, `test_point_policy_mtp`, `test_time_to_event_input`, `test_mtp_atoms` (2), `test_mtp_declared_support` (panel), `test_longitudinal_mtp_compositions::_sample_fit` | yes: each witness reads the binned density (bins, support cut, inverse map, atom factor) | yes |
| `test_intervention_kind_refusals` density pin | yes: the no-check control needs a learner reached before branches are read | yes on the density route; the default route's ordering is not spied (acceptable) |
| `test_mtp_declared_support::t_a5` drops the classifier case | yes: the steps read a declared support by design (W11b) | yes for the density claim; the classifier claim is false by design |
| `density_bins` only on the density route: `e2e/test_policy_fit` (3), `test_vector_study_spine`, point and mtp tuned caps, components and joint tuning, five `canonical_*` helpers | yes: 3.7's refusal | yes; result-neutral by the bit-identity test |
| `policy_steps="omit"` on six study learners | yes: 5.3 and W11c | yes; their cells do not move |
| `mtp_pricing_properties._row_fold_ratio` appends steps | yes: the control mirrors the package | yes; it differs from the package only in row folds (the retained set is computed over the whole stack rather than per fold, a nit) |
| `e2e/test_sensitivity_and_validation` truncation test becomes the refusal | yes: `policy_ratio` rule | yes; it checks the reason and the `ratio_trim=` alternative |
| `_capability_sweep_support`: `shift`, `policy_means` and `reconfigured_unbounded_scale` lose `truncation_curve`; 12 kinds; M2, M4 and M5 sets extended | yes | yes; M2 now also matches the policy refusal text |
| `test_capability_row_predicates` adds `policy_ratio` | yes | yes |
| `test_plotting_result_matrix`: 12 kinds; `hazard_msm` and `hazard_mtp` re-pins (overlap, calibration `draws`; balance `X103`; learners `ValueError`) | yes: I ran the 8 cells at `1e5fd2cc` and main itself fails them with exactly these values, so the pins come from the X100 merge, not this branch | yes; they may conflict on the next rebase if main repins them |
| `test_point_vector_assessment` truncation unavailable; `test_point_vector_treatment` `_NoStepsLogit` | yes | yes; the vector-to-scalar equivalence keeps its meaning |
| `test_longitudinal_mixed_node`, `test_longitudinal_mtp_compositions::t10`, `test_mtp_tuned_compositions` move to the sweep | yes | t10 adds the grid refusal; the other two lose a movement check that W15 covers (nit 8) |
| **missing:** `test_longitudinal_ratio_trim._recorded_weights` spy | yes (finding 1) | yes, once it forwards `trimmed` |
