# X12 S2 follow-up post-run review (PR #275, 2026-10-08)

Scope: `agent/beta-x12-s2` at `05262c9b` against `origin/main` (merge base `572501b8`): the
declaration `64076439`, the record `dd4f8274` and the merge of `origin/main` `05262c9b`. No repo
file was edited. The review probes are in `_x12s2_review/` beside this file: `hashes.py`,
`replicates_cmp.py`, `replay_pair.py`, `categorical_reading.py`, `categorical_large_n.py` (+ `.log`).

## Verdict

**Approve. CI is green: 9 of 9 checks pass.** There are no blockers. The redesign
is a genuine fix of a test-design defect. It was declared and pushed before the run, and no margin
moved. The categorical diagnosis is correct: the bound is right, the mechanism is estimated, and
the reported excess converges to about 1.00 at the rate 1/n. Every hash in the evidence checks
out, and the committed rows replay bit for bit at HEAD. Four medium or low items follow. M1 and
M2 are wording or record fixes and can be done in this PR without a re-run. M3 and L1 are optional.

## 1. The redesign (crossfit_overfitting pair)

**Genuine fix, not gaming.**
- **The defect is real.** With one fully grown tree and an oracle ratio, the in-sample control
  read 0.737 to 0.750 in `screen.jsonl` with 1, 5 or 10 noise columns. Its gain was 0.12 to 0.14,
  so no budget could pass the 0.15 floor. The cell measured "one tree's plug-in carries outcome
  noise", not "in-sample overfitting understates the SE".
- **The fix restores what the cell claims.** The ensemble has 50 trees, no bootstrap and leaves
  of one row. In sample, every residual is zero, so targeting is a no-op and the control becomes
  the ensemble plug-in. That is the textbook Donsker failure. The control now reads SE ratio
  0.675, 99% CI [0.663, 0.688], against a 0.75 ceiling. The gain is [0.316, 0.341] against a
  0.15 floor.
- **The positive arm did not get easier.** It reads 1.166 [1.146, 1.188], and run 2 read 1.167
  [1.146, 1.188]. The arm changed learner in both arms. Its bias is 3.0e-4 and it is equivalent.
  The control is the same configuration at one fold. So a mutation that ignores the folds makes
  the positive arm read like the control (0.675), below the 0.85 floor.
- **No margin moved.**
  - `OVERFIT_SE_FLOOR = 0.85`, `OVERFIT_SE_CONTROL_CEILING = 0.75` and
    `OVERFIT_COVERAGE_GAIN = 0.15` date from `04e2f16c` (2026-08-24).
  - The 1.20 cap is the registry default `Margins.se_ratio_sanity = (0.80, 1.20)`, which every
    study shares.
  - This PR touches neither `property_verdicts.py` nor `registry.py`.
  - The cap was not chosen for this run, so the run could not have tuned it.
- **Declared before the run.**
  - `64076439` was committed at 2026-10-07 19:18:37 and pushed at 19:18:42 (remote reflog).
  - The manifest records `cleverly_commit 64076439`.
  - All 22 `study_module_sha256` entries equal the `64076439` blobs.
  - `_x12_s2_run3.log` finished at 22:32. The next commit is `dd4f8274` at 23:50.
  - The declaration states the change, the probe and a pre-route for a conservative red.
- **No reuse of run 2's draws.** The screen seeds are `515_000_000 + d`. The probe uses
  `stream_seed(..., "diagnostic", ...)`.
- **The prior review's recommendation was declined with evidence.** The H2 suggestion was to
  learn g in both arms. The one-draw probe gave infinite cross-fitted ratios (SE 1e17 to 1e21,
  NaN at full depth). The control SE was 0.0211 with any hazard. So declining that route is
  justified.

**M1. The positive arm was declared with a low pass probability.** The declaration disclosed this
risk but did not quantify it.
- The committed probe reads 1.204, with a bootstrap SD of 0.040 over 400 draws.
- At R = 10,000 the 99% upper end sits about 0.022 above the point. So the arm passes only if
  its point is at most about 1.178.
- From the probe alone, P(pass) is about **0.23**. Pooled with the screen's `et50_u1` (1.168,
  400 other draws), it is about 0.4.
- The design test asserts only `1.15 < positive < 1.25`. That range accepts failing values, so
  it records the value and does not size the cell.
- **This is not gaming.**
  - The cap pre-exists, and more R cannot remove a structural conservatism.
  - The pre-route to `reporting` was declared.
  - The run's own estimate, 1.166 ± 0.008, implies a pass probability of about 0.92 on a redraw.
    So the pass is a measurement and not a lucky tail.
- **Fix (record only).** State the pre-run pass probability, about 0.2 to 0.4, in the study
  docstring's third-declaration paragraph and in the PR body. Say why R is not the lever. The
  brief's R-sizing rule covers calibration cells. This cell is the nearest analogue.

**M2. The design-screen record is incomplete in three places.**
- The PR body says `screen.jsonl` "records every run". The tree-learned hazard probe is not in
  it. It lives only in the uncommitted `_x12_overfit_probe.log`. This PR also deletes the page
  paragraph that described it, so the repo no longer holds the evidence for "a tree learning the
  dose hazard gave infinite cross-fitted ratios". The study docstring still states that claim.
- The ten-fold check (1.188) and the `max_features=1` check (1.201) are cited in the docstring.
  They exist only in `_x12_overfit_design_probe.log`, outside the repo.
- `screen.jsonl` holds `tree_u1_step1` (positive 1.43, control 0.478, gain 0.34). The PR table
  omits it. That design changes the policy step, so it changes the estimand. Rejecting it was
  correct, but the table should list it with that reason.
- `DESIGNS` also lists `nn_u10`, `et50_u0` and `tree_u1_step075`, and none of them has a line.
  `step075` failed its quadrature assertion, according to the plans log.
- **Fix.** Add a line or a note for each of these. Either commit the hazard and folds probes'
  numbers into `screen.jsonl` or the docstring with their scripts, or soften the wording to
  "the design screen ... except ...".

**L1.** The control's coverage loss is partly bias. Its standardized bias is 0.89 empirical SD,
because the in-sample "TMLE" is the ensemble plug-in. The SE-ratio clause measures the SE
understatement directly, so the pair still tests what it claims. One sentence on the page would
help a reader read the 0.6455 coverage.

## 2. The categorical red

**The diagnosis is right.**
- **The bound is the nonparametric EIF variance.**
  - `finite_contrast_sd` takes the complex-step Gateaux derivative of the plug-in functional
    with respect to a point mass. The derivative is taken over all 288 normalised cells of the
    finite law, with g and the L2 law not held fixed.
  - `test_the_finite_efficiency_bounds_are_the_complex_step` pins 0.41811 at 1e-12.
  - The test passes.
- **No ratio is used as known.**
  - The cell's mechanism is `CellProbabilities`, saturated and estimated.
  - With a saturated g on a finite law, the TMLE equals the NPMLE, whatever the outcome
    learner. The prior review measured the gap at 2e-9 times sqrt(n).
  - So the estimator is efficient at this bound asymptotically. A known ratio would have broken
    that equivalence.
- **The reported excess vanishes like 1/n.**
  - The committed diagnostic gives 1.103 at n = 2,000 and 1.023 at n = 8,000. I reproduced both.
  - My large-n probe (`categorical_large_n.log`, 20 draws each, the declared fit) gives 1.019
    at 8k, 1.005 at 32k and **1.003 ± 0.001 at 128k**.
  - A wrong bound or an inefficient curve would plateau above 1. This excess does not.
- **1.103 at n = 2,000 is plausible.** The law has 2 × 6 × 2 × 6 × 2 = 288 cells, so about 7
  rows per cell. Node-2 histories of 1 to 3 rows per level give noisy saturated ratios. The
  five-fold arm (1.389) is worse, as expected: out-of-fold cells are sparser, and unseen cells
  fall back to the marginal.
- **"Byte-identical to #269" holds.** The categorical row of `properties.csv` is unchanged. All
  57,000 `property-replicates` rows outside the pair are byte-identical to `origin/main`, in the
  same positions. `replicates.csv.gz`, `summary.csv`, `equivalence.csv` and
  `performance-tests.csv` have the same hashes as `origin/main`.

**M3. The wording overstates two points. No change to the verdict.**
- **The label.** `correctly_specified` is the shared calibration stream name. In this cell both
  outcome regressions are misspecified:
  - node 2 is a logit-linear GLM on a linear-probability Q;
  - node 1 is linear least squares on a node-1 regression that is nonlinear in A1, because g2
    rotates with `w + a1 + 2 l2`.

  The page discloses only node 2. Add node 1, and add the one-line reason the estimate is
  unaffected: a saturated g makes the fit equal the NPMLE.
- **"The excess falls about four times".** This holds for the *reported* ratio (0.103 to 0.023).
  The leg that fails hardest is the *empirical* ratio, 1.120. On the diagnostic's 300 draws it
  reads 1.107 [0.98, 1.22] at 2k and 1.052 [0.92, 1.19] at 8k. That is too noisy to show
  convergence by itself.

  The argument for the empirical ratio is the NPMLE equivalence: the point estimates do not
  depend on the outcome learner. With it, the run-1 saturated-learner probe (1.066 to 1.024)
  covers the same estimates. Say so, or scope the sentence to the reported ratio. The roadmap
  row, the page and the reading-test docstring all carry the unscoped sentence.

## 3. Evidence integrity

- **Manifest (`hashes.py`).**
  - All 6 artifact hashes match the worktree and the HEAD blobs.
  - All 6 `reference_sha256` entries are gated. Each matches the worktree, the HEAD blob and
    `origin/main`, and each file is LF. The runner is now `0361795c`, the LF hash.
  - Two `study_module_sha256` entries differ at HEAD. Both are ungated and expected:
    - `canonical_longitudinal_mtp.py`: the run-3 docstring was added after the run, in
      `dd4f8274`.
    - `fractional_glm.py`: main's X13 commit `f1a8743a` arrived through the merge. It changes
      only the former raising branch, and this study has 0 failed replicates.
- **Replay at HEAD (`replay_pair.py`), including X13's src changes.** I refitted 3 replicates of
  each pair arm and of the categorical cell. Every estimate and SE equals the committed row
  exactly (0.0).
- **Line endings.** All 18 changed text files are `i/lf w/lf`. The `.gz` files are binary.
  `property-replicates` decompresses with no CR.
- **Verdict counts.** `properties.csv` holds 40 cells, 39 with `property_passed`. The only red
  is the categorical cell. This matches the grid ("39/40"), the page claims (`property_cells_passed`
  39, coverages 0.9743 and 0.6455), red-cells.md (owner count 1, total 75) and `CLAIMS`.
- **`declared_cells()`.** `test_the_declared_cells_are_the_cells_a_run_publishes` passes.
- **Provenance rows removed.** Each removed row was stale.
  - The runner line-ending row recorded `8df2968f`, which no manifest under `tests/` holds now.
    The gate rejects such a row.
  - The 3 "omitted module" rows (`discrete_law_competing.py`, `longitudinal_mtp.py`,
    `categorical_longitudinal_common.py`) are now in the manifest with matching hashes.
- **"Every artifact outside the pair is byte-identical to run 2".** This holds (section 2).
- **Targeted tests (`-n 2`).** `test_longitudinal_mtp_reading`, `test_longitudinal_mtp_design`,
  `test_red_cell_ledger`, `test_study_provenance` and `test_documentation_prose`: 153 passed.
  `test_method_evidence` passed on CI (see section 5).
- `cleverly_worktree_clean: false` is the known harness gap. The module-hash match and the
  bit-exact replay cover it.

## 4. The diagnostics

- **`longitudinal_mtp_categorical_efficiency`.**
  - It is reproducible. I re-fitted 4 rows (both arms, n = 2,000 replicate 0 and n = 8,000
    replicate 1), and every estimate and SE matched exactly.
  - Its seeds are in the `diagnostic` stream namespace.
  - It uses the declared fit: `study.fit(..., CATEGORICAL, n_folds=1)` is the same call as
    `properties.categorical_fit`.
  - It sits beside `mtp_point_halve_excursion` and has the same layout (`__init__`, `run.py`,
    `rows.csv.gz`).
  - The reading test rebuilds the numbers from the rows.
- **`longitudinal_mtp_overfit_design/run.py`.** The probe uses the study's own sampler and fit,
  and it is placed correctly.
- **`screen.py`.**
  - It is a script with a `sys.path` insert, run as `python <file>`.
  - Its noise column comes from its own `rng([seed, 7])`, not `sample_continuous(noise=True)`.
    So its `et50_u1` line (1.168) is not on the study's draw path. The committed probe is.
  - That is acceptable for a screen, but say so in its docstring.

## 5. CI (`gh pr checks 275`)

| check | state |
| --- | --- |
| docs, lint, typecheck, package, minimal-install (pandas), minimal-install (polars) | pass |
| tests (3.11), tests (3.12), tests (3.13) | pass (35m14s, 34m56s, 31m57s) |

All nine checks pass. The Linux tests include `test_method_evidence.py`, which checks the manifest
hashes, the grid and the page claims. My local `-n 2` run of that file lost its xdist workers when
the shell moved it to the background ("node down", an execnet stdin error), not on a test failure.
I stopped the rerun because CI had already passed it.

## Summary of actions

| id | severity | action | needs a re-run |
| --- | --- | --- | --- |
| M1 | medium | state the positive arm's pre-run pass probability (about 0.2 to 0.4) and why R is not the lever | no |
| M2 | medium | complete the screen record: hazard probe, fold and max_features checks, the step designs and the unrun designs | no |
| M3 | low-medium | node-1 misspecification and the NPMLE reason; scope "falls four times" to the reported ratio or cite the equivalence | no |
| L1 | low | one sentence that the control's coverage loss is partly plug-in bias | no |
