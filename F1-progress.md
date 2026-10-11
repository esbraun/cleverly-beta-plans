# F1 progress (implementation agent)

Worktree: C:/Users/erics/Documents/Projects/cleverly-tmle-beta-f1, branch agent/beta-f1,
stacked on agent/beta-x27 (50af4f5a at start).

## Log

- 2026-10-03 start. X27 tip merged (HEAD = 50af4f5a, no F1 commits). Read brief, plan rev 2
  and the orchestrator amendment: R12 deleted; cross-fitted MSM over policy cells on X27's
  pooled construction; policy carry in the per-fold untargeted recursion.
- Design decision (recorded): the stacked fluctuation (per-regimen and MSM) carries the
  per-arm predictions as extra `InitialFit.arms` keys `1.0 + j` beside `_REGIMEN_ARM = 0.0`,
  not as `carry=` items. `apply_logistic` moves every arm by the same steps along the same
  intercept/design rows and the score reads `observed` only, so epsilon and the observed
  targeted array are unchanged; a cell without a policy node passes no extra key (bit
  identity). This is the plan 2.11 "verify which applies" step: the arm route needs no
  stacked-row-count padding.
- Phases B and C committed as 71a0d09a "Add known stochastic policies at a longitudinal node".
  Policy tables re-chosen by a quarter-grid search (min separation 0.0137 from every
  deterministic mean, the observed mean, the label permutation and the partial plan);
  first choice coincided with a deterministic mean (0.46875).
- Deviations from the plan (recorded):
  * `node_kind` column in the support report is conditional (present only when some node is
    a policy node), like `cause`/`horizon`; keeps notebook outputs and the assessment-contract
    column pin unchanged.
  * CausalStudy: a separate `_LONGITUDINAL_POLICY_IDENTIFICATION` used only when a regimen
    declares a policy (`declares_policy`), so committed notebook outputs stay valid.
  * R11 runs in a new `preflight_policy_support` (called from `preflight_terminal_outcomes`
    before its binomial-only early return), for every policy node up to the last horizon and
    every outer training set, before any learner; `_fit_node_regression` repeats it.
  * Oracle split: `tests/discrete_law_longitudinal_policy.py` (no cleverly import, per
    test_oracle_independence) + `tests/longitudinal_policies.py` (estimator side).
  * T8/T18/T19 in new files test_pooled_longitudinal_policy_targeting.py and
    test_longitudinal_policy_msm.py rather than extending the existing ones.
  * X27 test `test_m3_a_fold_targeted_carry_moves_the_stitched_initial_fit` updated: fold
    outputs are 4-tuples (per-arm predictions added).
- Mutation proofs: all monkeypatch-based inside the tests (M1-M9, T8 three, T19 M8, T9
  censoring); no source edit, so no backup was needed. Each asserts failure size > 1e-4.
- Save: policy lambda refuses exactly as a rule lambda (e2e test).
- T16 (C8) done as an A/B array-identity probe (`_f1_ab.py`, outputs in `_f1_ab/`): recorded
  every retained array (psi, IC, cumulative pairs, each step's pseudo_outcome/initial/
  targeted/clever/regression_target/epsilon, MSM beta/IC/design/node epsilons) at the X27 tip
  50af4f5a (x27 worktree, its venv), compared at F1 71a0d09a: 13 subjects EQUAL bit for bit
  (canonical, survival, competing, weighted, categorical, longitudinal-msm in sample;
  their cross-fitted siblings, clustered cross-fit, logit MSM in sample). Stronger than a
  committed-row replay (every intermediate array, same platform), so no study regenerates.
- D1/D2 started: tests/canonical/lmtp_policy_adapter.R (sources the shared adapter, bytes
  unchanged; never calls cf_density_ratios; screens (i)-(iii) on unit rows; bound check),
  tests/canonical/stochastic_categorical_ltmle_runner.R (low via lmtp_tmle_with_folds as the
  categorical runner; mix/taper via the policy adapter, copies = 4),
  tests/studies/canonical_stochastic_categorical_ltmle.py.
  SMOKE (`_f1_smoke.py 3`, image cleverly-lmtp-crossfit:1.5.4, 1 R core): mix paired
  |diff| max 1.5e-10 (< 1e-6 gate), SE diff <= 1.1e-12, initial diff <= 1.5e-10; no prediction
  at lmtp's 1e-5 bound (adapter stops otherwise). low/taper differ by up to 0.025 / 0.012
  (pooled vs stratified designs, as the categorical study). Timing: Python 0.23 s/replicate,
  R about 3 s/replicate single core. Replication identity holds; no fallback needed.
- Study code (D1): tests/studies/canonical_stochastic_categorical_ltmle.py (STUDY, PROPERTY_CELLS,
  fit, rows), tests/studies/stochastic_categorical_ltmle_properties.py (FIT_SETS, declared_cells,
  failure_probe, untargeted longhand, RecordedMechanism/RecordedCellMeans,
  randomizer_projection verdict), tests/canonical/stochastic_categorical_ltmle/regenerate.py,
  registry entry, descriptions entries, tests/unit/test_stochastic_categorical_ltmle_design.py.
  Deviations (recorded):
  * SEEDS: plan's proposal 20261021 is taken by canonical-cde-tmle; declared 20261033 /
    2026103301 (grep across all beta worktrees: unused).
  * survival and MSM calibration cells are labels of interval_calibration
    (policy_risk_h2__*, msm_policy__*) with the derived controls, the route X27 took for its logit
    cell, rather than separate families; shared verdicts unchanged.
  * band cell label `primary` (cells primary__simultaneous_band / __pointwise_joint_control);
    BAND_REPLICATES 2,000 (plan's number): p0 = 0.8560 (ten fits, new seeds), control power 1.0.
  * targeting_necessity untargeted arm = longhand in-sample plug-in (one-fold node 1 already reads
    node 2's targeted value, so the fit's own initial is NOT untargeted: found by the smoke, where
    targeted == "untargeted" to 1e-15). Longhand equals the truth on the exact law (1e-12).
  * Budgets copied from the categorical studies (1,200 DR/targeting/policy/randomizer, 800 ladder,
    4,000 calibration, 800 null/power at n=4,000, 40,000 overfit pairs at n=1,000).
  * Exact-law separations: uniform-policy control 0.5222, both_wrong 1.0017 efficiency-scaled SDs
    (floor 0.25 + 5 MC SE = 0.394 / 0.394).
  Smoke under the declared seeds: mix |diff| max 9.7e-11 (< 1e-6). Property timing (one draw,
  single process): ~2.2 s summed over fit sets; overfit pair 0.28 s x 40,000 = 11,100 CPU-s;
  everything else ~2,700 CPU-s; band 0.08 s x 2,000. Primary R ~3 s/replicate/core.
- Commits: 71a0d09a (code + fast tests), 83679baa (study declaration: adapter, runner, study and
  properties modules, regenerate, registry, descriptions, design test), 9a561343 (docs).
  Checks run: ruff format/check whole tree clean; mypy src clean; F1 test files + longitudinal
  unit subset + e2e multivalue green at -n 2 (remaining failures are the artifact-dependent tests
  of the unrun X27 and F1 studies); documentation runtime gate 78 passed; sphinx -W build
  succeeded; prose ledger 3 findings, 0 undecided (no new finding). Full fast suite NOT run
  (deferred per instructions; X8 holds the cores).

## READY FOR MERGE/STUDY - remaining steps
1. When X27 (or X25/X24/X8 under it) gains commits or lands: merge into agent/beta-f1. If those
   commits touch src/cleverly/longitudinal/{sequential,msm,regimen,estimator}.py, rerun the A/B
   probe: `_f1_ab.py record <x27 worktree>` at the new base, then `_f1_ab.py compare <f1 wt>`.
2. Roadmap (only after X27 lands): delete the F1 grid row (docs/roadmap.md ~:74) and the F1
   section (~:342), and any requests-table row for F1; grep `f1-stochastic` (only the roadmap
   holds it now). X12 and X19 sections: one sentence each naming the private helpers
   `regimen._node_numerator`, `sequential.outcome_design`, `sequential._carried`, `Plan.masks`,
   and that the numerator helper must accept `Mechanism.treatment_observed` (the (n, K) matrix).
   Cross-fitted msm= over policy cells already ships here (T19 at n_folds 5), so X27 needs no
   "policy cells" clause; if its row is still open, note that F1 delivered it.
3. Push agent/beta-f1 (run guard), then once, nothing else running (tracker rule):
   `python -m tests.canonical.stochastic_categorical_ltmle.regenerate` (Python primary, R phase
   with image cleverly-lmtp-crossfit:1.5.4, then properties). Budget: ~14,000 CPU-s Python
   properties (11,100 of them the 40,000 overfit pairs), ~500 CPU-s Python primary, ~6,000
   CPU-s R. Failure rule and red-cell route are in the study module docstring. Verify LF
   artifacts and manifest hashes.
4. `python -m tests.studies.evidence.document --slug stochastic-categorical-ltmle`; write
   docs/technical-reference/method-evidence/stochastic-categorical-longitudinal-tmle.md (measured
   tables; limits: no study cell for weights, clusters, competing risks, a continuous outcome or
   fold repeats (exact-law and e2e evidence only); taper pairs pooled-vs-stratified designs; the
   lmtp pairing is by 4x replication with the 1e-6 smoke gate). Add the validation-grid row,
   the method-evidence index row, and replace "its run is pending" in evidence.md's new row and
   the last paragraph of longitudinal-tmle.md#known-stochastic-policies with the result links.
5. ruff over the tree, mypy, full fast suite `pytest -q -n auto --dist loadgroup`,
   `python -m tests.prose` (+ `--update`, judge), `nox -s docs`.
6. PR body: new study + regeneration command; no existing study or reference file moved (A/B
   probe 13 subjects bit-identical; lmtp_crossfit_adapter.R bytes unchanged); deviations listed
   above (seeds, calibration labels, untargeted longhand, conditional node_kind, policy
   identification constant, R12 gone per X27).

## Impl review remediation (F1-impl-review.md)
- Findings 2-8 fixed in one commit (see git log): real T8 mutations (observed-arm fold carry,
  moved per-level blocks; both read by the longhand stitch), failure-probe test dropped (constant
  kept as a record), four longitudinal-tmle.md statements corrected, logit and survival MSM
  reductions over policy cells added, `_f1_ab.py` now includes cf-msm-r0/r1/simul (16 subjects
  EQUAL), node_kind docstring note, low/ATE ~9e-3 pairing limit in the study docstring.
  "shipped" softened to "implemented; study declared and not yet run" in verdict row (c) and
  the scope row; restore "shipped" when the study lands.
- Finding 1 (Medium) stays on the remaining-steps list: steps 2 and 4. When writing the X12
  sentence use the shipped signatures `_carried(policy, by_arm)`,
  `_node_numerator(plan, data, time)` (no mechanism argument yet), `outcome_design(data, plan,
  time, arm)`, `Plan.masks(data)`; state that X27's cross-fitted MSM over policy cells shipped in
  F1 (T19 at 5 folds). Step 1's post-merge re-run is `_f1_ab.py record|compare` (now with the X27
  cross-fitted MSM subjects). Step 4's page must state the low/ATE pairing limit (~9e-3).

## Study and handoff (2026-10-04 to 10-06)
- Merged X27 (6a0eb146) and later origin/main (58bdf635); 16-subject A/B probe EQUAL both times.
- Roadmap: F1 row/section deleted; X12(b)/X19 helper sentences (da2dbf92).
- Declared run at pushed da2dbf92: 10/10 truth, 5/5 paired (mix 4.9e-11), 29/30 cells. Red:
  power/mix__alternative 0.5575 (99% 0.511-0.603) vs 0.80, design power ~0.54. Declared route
  applied: re-registered `reporting` + owner F1-power-design (60163041, pushed) before the repeat;
  repeat reproduced every artifact byte for byte.
- Published page + grid/index/evidence/ledger (c83fd26c), grid/margin gate fixes (3a...),
  merge of main 39873888 pushed. Fast suite 16266 passed / 249 skipped; mypy, ruff, prose
  (0 undecided), sphinx -W clean. PR body: F1-pr-body.md. Branch merges cleanly into main.
- Post-run review applied (29058ac7, pushed): "underpowered at its declared size" with the
  copied-budget cause (exact power 0.5365, n for 0.80 = 7,460) + reading test; pairing stated as
  mean/largest; null-variant wording; index "and". PR #268 MERGEABLE (BLOCKED = CI pending).
