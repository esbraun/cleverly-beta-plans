## What this changes

`LTMLE` now estimates the mean outcome under a known stochastic categorical policy at a longitudinal
node. Write the node as `Stochastic(q, name, density_kind="known")` inside a `DynamicRegimen`. The
unit then draws its arm at that node with probability $q_t(a \mid H_t)$. Read
`docs/technical-reference/longitudinal-tmle.md`, section "Known stochastic policies", first.

The estimator integrates the randomizer out of Theorem 3 of Díaz, Williams, Hoffman and Schenck
(2023). The table gives each part.

| part | at a policy node |
| --- | --- |
| policy frame | the history and the earlier treatments, as labels. It never holds $A_t$ |
| regression | one fit with the current arm and the arms of earlier policy nodes as columns, predicted at every level |
| carried value | $\sum_j q_t(j \mid H_t)\, Q^*_t(j, H_t)$ |
| clever covariate | $\prod \pi_s(A_s \mid H_s) / \operatorname{bound}(\prod g_s c_s)$. Only the denominator is bounded |
| fluctuation | the `ltmle::UpdateQ` placement. Every level moves by the same coefficient |
| point mass | a one-hot density resolves as the rule it equals, bit for bit |

The fit composes with cross-fitting, censoring, survival, competing risks, weights, clusters,
contrasts, bands, the truncation replay, `CausalStudy`, and `msm=` over policy cells in sample and
cross-fitted. Each fold's untargeted recursion carries the fold's policy mean. A level that a policy
can draw with no fitted row at that level is refused before any learner, per outer training fold.

This PR also changes the following:

- **Roadmap.** The F1 row and section leave the roadmap. X12 part (b) and X19 name the helpers they
  can build on: `_node_numerator(plan, data, time)`, `outcome_design(data, plan, time, arm)`,
  `_carried(policy, by_arm)` and `Plan.masks(data)`.
- **Comparator.** `tests/canonical/lmtp_policy_adapter.R` pairs a policy with pinned `lmtp` 1.5.4.
  It copies each unit four times, because every policy probability is a multiple of one quarter.
  The shared adapter keeps its bytes.
- **Diagnostics.** The support report adds `node_kind` and the mean policy shares when a fit has a
  policy node.
- **Identification text.** `CausalStudy` states positivity wherever a policy puts mass, for a
  policy regimen only.

## Evidence

| evidence | result |
| --- | --- |
| exact finite law (`tests/discrete_law_longitudinal_policy.py`) | the estimate and the curve equal the g-formula and its Gateaux derivative to `1e-10` on mixed plans, a partial-support policy, and the survival, competing-risk and weighted laws |
| deliberate mutations | M1 to M7 move the estimate or the curve away from the oracle by more than `1e-4`. M8 and M9 fail the targeting witness under a misspecified initial fit. Three cross-fit mutations fail the independent longhand stitch or the pooled score |
| recorded randomizer | on an augmented law the integrated curve is the mean of the recorded curve over the randomizer, and its variance is smaller |
| `msm=` over policy cells | the projection equals its oracle; saturated reductions hold at one and five folds, under the identity and logit links, and over survival cells |
| no deterministic path moved | an A/B probe recorded every retained array of 16 longitudinal subjects at the X27 base and compared them at this head, after the merge of `main`: all 16 are bit-identical. No existing study regenerates, and no existing reference file changes |
| new study `stochastic-categorical-ltmle` | 2,000 x n=2,000, paired with `lmtp` 1.5.4. 10/10 truth tests, 5/5 paired tests, 29/30 property cells |
| pairing | the policy mean has a mean paired difference of `4.9e-11` and a largest of `6.3e-10`. The `low` mean and the two contrasts are not exactness pairs, because `lmtp` pools label nodes over every arm: their mean absolute difference is about `9e-3`, and the largest is 0.042. `taper` reads `2.3e-3` and 0.017. All pass under the default margins |
| randomizer projection | sd(integrated) / sd(recorded) is 0.334, with a one-sided 99% upper bound of 0.356 |
| red cell | `power/mix__alternative` rejects at 0.5575 (99% interval 0.511 to 0.603) against 0.80. Its bias and coverage pass. The cell is underpowered at its declared size: n = 4,000 was copied from the categorical study, where the contrast is 0.125. Here the contrast is -0.0488, and the exact power is 0.5365, inside the measured interval. Exact power 0.80 needs n = 7,460. A reading test pins this from constants committed before the run |
| red-cell route | declared in the study module before the first run. The study was re-registered under `reporting` with the owner row `F1-power-design` (commit `60163041`) before the repeat. The repeat reproduced every artifact of the first run byte for byte |
| regeneration | `python -m tests.canonical.stochastic_categorical_ltmle.regenerate` |

pytest: 16266 passed, 249 skipped.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [x] `pytest -q -n auto --dist loadgroup` passes
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes, if a document or a docstring changed
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [x] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
