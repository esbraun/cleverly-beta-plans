## What this changes

`TMLE(policies=...)` and `LTMLE` plan nodes now take modified treatment policies beyond the
additive shift. Read `docs/technical-reference/point-treatment-tmle.md`, section "Modified
treatment policies", first. Then read `docs/technical-reference/longitudinal-tmle.md`, section
"Modified treatment policies at a node".

| class | map | ratio |
| --- | --- | --- |
| `Shift(delta, cap)` | $a + \delta$, held above `cap` | closed form, bit-identical to `main` |
| `Scale(factor, cap)` | $a \cdot$ `factor`, held above `cap` | closed form, Jacobian `1 / factor` |
| `Piecewise(pieces, closed)` | a `Shift` or a `Scale` per interval. An uncovered dose keeps its value | closed form per piece, with the uncovered set as an identity piece |
| `ModifiedPolicy(name, pieces=...)` | a declared map, inverse and derivative per `Piece` | Equation (3) of Díaz, Williams, Hoffman and Schenck (2023) |
| `ModifiedPolicy(name, apply=...)` | any map of the levels of a categorical treatment | the discrete formula |
| `Randomizer` | branches with known probabilities | the weighted mean of the branch ratios |
| `RiskRatioTilt(delta)` | the `ipsi` rule of `lmtp` on a 0/1 treatment | the discrete formula, on its own `rr_tilt` axis |

`ratio="classifier"` estimates the ratio by stacked classification (Section 5.4). `LTMLE` takes
a policy at a continuous node (`continuous_treatment=`), a categorical node or a vector of
categorical columns. It runs in sample and cross-fitted on the pooled construction, and
`msm=` accepts policy cells. The fit refuses a policy whose pieces fail their checks before any
learner. The checks cover partition, monotonicity, the inverse, and the declared derivative.

### The red-cell rule changes

`docs/development/method-benchmarking.md` has a new section, "Red cells". It replaces the rule
that a verdict freezes the design.

| diagnosis | route |
| --- | --- |
| a genuine problem: an algorithm defect, an inconsistent estimator, or a test or design bug | fix it. Then re-run under a fresh declaration commit that states what changed and why. This is allowed after a verdict |
| no defect, such as a finite-sample limit | publish the cell red under `reporting`, with an owner row. Declare the route before the repeat run |

The rule refuses every change that makes a test easier to pass. Examples are moving a margin,
adding replications to cross a bound, weakening the law, dropping or relabelling a cell, and
substituting an oracle. The roadmap introduction to the owner rows now states the same rule.

### The binned density ratio is now consistent

The first run of `longitudinal-mtp` found red cells at a fixed 80 bins. The diagnosis found an
inconsistent estimator, not a finite-sample limit. At a fixed bin count, the ratio error in the
wide tail bins does not shrink as `n` grows. At `n = 20,000` the binned oracle ratio had a
standard deviation of 0.67 against a true 0.55.

| change | where |
| --- | --- |
| `density_bins=None` is the new default. It resolves to `max(20, ceil(2 n^(1/3)))`, the rate of Scott (1979) | `cleverly.learners.density.default_density_bins`. `TMLE`, `LTMLE` and the sequential estimator pass `None` through |
| an explicit `density_bins=` is honoured unchanged, and the default reaches 26 bins at `n = 2,000` through `fit_conditional_density` and through a `TMLE` fit. A mutation that holds the count at 20 fails both | `tests/unit/test_density_bins_consistency.py` |
| the hazard design grows as `n^(5/3)` at the default count: about 3 GiB at `n = 100,000`. A fit counts the design before it allocates it, and it raises `MethodConfigurationError` with the size and a bin count that fits when the design exceeds the free memory | `cleverly.learners.density`, `cleverly.utils.memory` |
| a witness gives the binned density its exact bin probabilities. The tail ratio error then halves from `n = 1,000` to `n = 100,000` | same file |
| a mutation fixes the count at 20, and the witness then fails | same file |
| the two policy studies grow their oracle bins as `ceil(320 (n / 2000)^(2/3))`. This is faster than the square root of `n`, as a wrong-outcome fit needs | `tests/studies/oracle_density_bins.py` |
| the oracle hazard fit keeps only the bin index (`bin_design = "index"`), and each sample size gets its own memory-capped worker pool | `tests/studies/longitudinal_mtp_common.py`, `tests/parallel.py` |

No registered study used the default bin count. `shift-policies`, the RM18 diagnostic and both
policy studies pass explicit counts. So the default change moves no committed artifact. Both
policy studies ran again under fresh declarations. The declarations record that run 1 found the
inconsistency, and no verdict of run 1 is reused.

### Also in this PR

- **Rename.** `shifts=` is now `policies=`, and `ey_shift` and `ate_shift` are now `ey_policy` and
  `ate_policy`. There is no alias.
- **Support report.** `PolicySupport` reports `capped_fraction` again. The classifier route
  reports `min_density` and `unsupported` as `None`.
- **Refusals.** A typed `ModifiedTreatmentPolicy` refuses a `RiskRatioTilt`.
  `simulated_confounding` refuses a tilt fit. A vector node with a continuous component raises
  `CapabilityError` and names roadmap X31.
- **Roadmap.** X12 and X19 part (b) leave the roadmap. X31 (continuous vector components at a
  node) joins priority 1 before X26. The owner rows `mtp-point-calibration` and
  `mtp-longitudinal-limits` are new.
- **Comparator.** `tests/canonical/lmtp_mtp_adapter.R` hands `lmtp` 1.5.4 the policy dose and
  the density ratio that this package computed, so neither side fits a ratio the other does not
  see. The shared adapters keep their bytes.
- **Relabel check.** `tests/canonical/replay_committed.py` compares a regenerated study with a
  git ref after the estimand rename, and replays committed rows.
- **Line endings.** Both policy studies read CRLF working copies of their R runners. Two rows in
  `tests/canonical/provenance-revisions.md` declare the line-ending-only difference, and the
  manifests keep their recorded hashes. `cleverly_worktree_clean` reads `false` in the three
  manifests of this PR, a known gap of the regeneration harness.
- **Method evidence.** Two new pages, `point-modified-treatment-policies.md` and
  `longitudinal-modified-treatment-policies.md`, with their validation-grid rows.

## Evidence

| evidence | result |
| --- | --- |
| exact finite laws | point: every class, the gap policy, right-closed pieces and asymmetric tilts equal the g-formula and its Gateaux derivative (`tests/unit/test_policy_point_exact.py`). Longitudinal: continuous, categorical, vector, randomized, survival and `msm=` cells (`tests/unit/test_influence_gateaux_longitudinal_mtp.py`) |
| deliberate mutations | dropping the inverse, the Jacobian, a piece indicator, the absolute value, the implicit identity, the right-closed end or the randomizer weight fails. A swap of the tilt branch weights fails at a point and at a node |
| no deterministic path moved | a `Shift` fit on `origin/main` and on this branch is byte-identical in sample and cross-fitted. The first five replications of every longitudinal study and of `shift-policies` agree with the committed rows to 1.7e-15 (`tests/canonical/replay_committed.py`) |
| new study `policy-point-mtp` | 14 of 14 truth cells, 7 of 7 paired rows and 26 of 27 property cells pass. The red cell is the calibration of the halving policy: the standard-error ratio is 1.043, the same at 160 and 320 bins. A diagnostic refit on 2,000 fresh draws reads 0.999, and fewer than 1% of its bootstrap ratios reach 1.043 (`tests/diagnostics/mtp_point_halve_excursion/`). So the cell is a Monte Carlo excursion with no defect. It is published under `reporting` with owner `mtp-point-calibration`. The repeat run is byte-identical |
| new study `longitudinal-mtp` | 44 of 44 truth cells, 22 of 22 paired rows and 37 of 40 property cells pass. The categorical calibration cell is a finite-sample red: its efficiency ratio falls from 1.066 at `n = 2,000` to 1.024 at `n = 8,000`. The cross-fit pair is red because its control is underpowered by design: the control's interval reaches 0.754 against a 0.75 ceiling, and the coverage gain, 0.116 to 0.136, misses its 0.15 floor at its point estimate. In-sample trees fit every outcome exactly, so the control's standard error does not depend on the dose model. Both are under `reporting`, with owner `mtp-longitudinal-limits`. The repeat run is byte-identical |
| regeneration of `shift-policies` | no verdict moved. The relabel check against `origin/main` passes at `rtol` 1e-12 of each column's largest magnitude. The bootstrap bounds of `performance-tests.csv` and `equivalence.csv` draw a new resample, because their stream seed hashes the estimand label. The check reports those columns and fails on every other difference |
| RM18 reading | the reading stays `cleverly density representation`. The (Cb, L) calibration excess bound is 0.064762 against the margin of 0.05, so the paired row stays `inconclusive` under the owner `RM18-comparator-density` |

Regenerate with:

- `python -m tests.canonical.policy_point_mtp.regenerate`
- `python -m tests.canonical.longitudinal_mtp.regenerate` (each sample size caps its own workers
  by free memory)
- `python -m tests.canonical.lmtp_shift.regenerate`, then
  `python -m tests.canonical.replay_committed relabel --study shift-policies --ref origin/main --rtol 1e-12`

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes (16,706 passed, 254 skipped)
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
