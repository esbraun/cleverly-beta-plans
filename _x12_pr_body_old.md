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

This PR also changes the following:

- **Rename.** `shifts=` is now `policies=`, and `ey_shift` and `ate_shift` are now `ey_policy` and
  `ate_policy`. There is no alias.
- **Support report.** `PolicySupport` reports `capped_fraction` again. The classifier route
  reports `min_density` and `unsupported` as `None`.
- **Refusals.** A typed `ModifiedTreatmentPolicy` refuses a `RiskRatioTilt`.
  `simulated_confounding` refuses a tilt fit. A vector node with a continuous component raises
  `CapabilityError` and names roadmap X31.
- **Roadmap.** X12 and X19 part (b) leave the roadmap. X31 (continuous vector components at a
  node) joins priority 1. The owner rows `mtp-crossfit-construction` and `mtp-point-calibration`
  are new.
- **Comparator.** `tests/canonical/lmtp_mtp_adapter.R` hands `lmtp` 1.5.4 the policy dose and
  the density ratio that this package computed, so neither side fits a ratio the other does not
  see. The shared adapters keep their bytes.

## Evidence

| evidence | result |
| --- | --- |
| exact finite laws | point: every class, the gap policy, right-closed pieces and asymmetric tilts equal the g-formula and its Gateaux derivative (`tests/unit/test_policy_point_exact.py`). Longitudinal: continuous, categorical, vector, randomized, survival and `msm=` cells (`tests/unit/test_influence_gateaux_longitudinal_mtp.py`) |
| deliberate mutations | dropping the inverse, the Jacobian, a piece indicator, the absolute value, the implicit identity, the right-closed end or the randomizer weight fails. A swap of the tilt branch weights fails at a point and at a node |
| no deterministic path moved | a `Shift` fit on `origin/main` and on this branch is byte-identical in sample and cross-fitted. The first five replications of every longitudinal study and of `shift-policies` agree bit for bit between `origin/main` and this branch (`tests/canonical/replay_committed.py`) |
| new study `policy-point-mtp` | PENDING |
| new study `longitudinal-mtp` | PENDING |
| regeneration of `shift-policies` | PENDING |
| RM18 reading | PENDING |

Regenerate with:

- `python -m tests.canonical.policy_point_mtp.regenerate`
- `python -m tests.canonical.longitudinal_mtp.regenerate` (the 320-bin fit sets cap their own
  workers by free memory)
- `python -m tests.canonical.lmtp_shift.regenerate`, then
  `python -m tests.canonical.replay_committed relabel --study shift-policies --ref origin/main --rtol 1e-12`

## Checks

- [ ] `ruff check .` and `ruff format --check .` pass
- [ ] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes
- [ ] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [ ] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [ ] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
