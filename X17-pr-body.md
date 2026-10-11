<!-- Guides: docs/development/contributing.md and docs/development/pull-requests.md -->
<!-- DRAFT: the study publication waits on the orchestrator's decision about the joint cell and
the fresh `reporting` declaration; placeholders are marked {{...}}. -->

## What this changes

`CTMLE(strategy="oat")` gains `oat_design=`, and the new per-arm design is the default. It ships
**point estimates only**: the registered study found its reported standard errors 8 to 24 percent
too small, so the declared revert is applied (`OAT_PER_ARM_INFERENTIAL = False`). Read
`docs/technical-reference/collaborative-tmle.md#the-per-arm-outcome-adaptive-design` and
`#the-applied-revert` first.

| design | treatment mechanism | status |
| --- | --- | --- |
| `"per_arm"` (default) | for each arm $a$, a binary regression of $1\{A = a\}$ on the one column $\bar Q_n(a, W)$, in sample and inside each cross-fitting fold. The mechanism is off the simplex | `generated_design_plugin` on every fit (the applied revert, F19) |
| `"shared"` | one categorical regression of $A$ on $[\bar Q_n(a, W): a]$, the archived `ctmle3` `LF_oat` construction, unchanged | `generated_design_plugin` on every fit (F19) |

The base result is Benkeser, Cai and van der Laan (2020), *Statistical Science* 35(3), Theorem 1,
for one treatment-specific mean. The per-arm design is that construction for each arm, stacked.
The reported diagnostic (`plugin_std_error`, `plugin_interval`) is Theorem 1's curve
$D(Q_0, G_0(\cdot \mid Q_0))$. Locators are those of preprint v1, arXiv:1901.05056, because the
published article was not reachable from this environment.

**Why the interval is withheld.** Theorem 1 needs its condition (v) (preprint Appendix F, the
remainder $R_{24}$): a bounded derivative of $P(A = 1 \mid \bar Q_n, \bar Q_0)$ in $\bar Q_0$.
For a root-$n$ outcome regression on a continuous $W$ that derivative grows like $n^{1/2}$, so
$R_{24}$ is first order. The remainder $P_0[(Q^*_n - Q_0)(1 - g_0/G)]$ is linear in
$\bar Q_n - \bar Q_0$. For a parametric outcome model the omitted term is $c^\top \mathrm{IF}_\beta$,
$c = E[(1 - g_0/G)\,\partial \bar Q / \partial \beta]$. The paper itself reports SEs that
"underestimat[e] the true variability" (Section 4.1) and "the poor behavior of the confidence
intervals" (Discussion). F19 is widened to own this term and the per-arm red cells.

| part | change |
| --- | --- |
| code | `oat_design`; per-arm nuisances in both builders; `CTMLEOutcomeAdaptiveFit.design` and `treatment_risk_by_arm`; `per_arm_design_admits`; the revert flag `OAT_PER_ARM_INFERENTIAL`, now `False`; a `TMLE._bootstrap_inferential` hook that keeps the full-refit bootstrap a diagnostic on every `oat` fit; `CollaborativeTMLEMethod.oat_design`; the nuisance report reads each arm's own column and learner table when the mechanism is off the simplex |
| statuses | `generated_design_plugin` reworded: both designs, condition (v), the study's red cells. `estimated_weight_plugin` unchanged (DR-TMLE only). The weight report says an `oat` fit reports no standard error and does not call the per-arm curve efficient |
| roadmap | X17 leaves the roadmap. X29 (per-arm OAT with baseline strata and missing data) enters at 1.11, re-scoped to the point estimate (the orchestrator replans it). F19 widens to the per-arm generated-design term $c^\top \mathrm{IF}_\beta$ and owns the per-arm red cells. Natural-extension verdict (k) records condition (v) as the objection; (o) qualifies for the point estimate only |
| diagnostic | `tests/diagnostics/x17_generated_design/run.py` (seeds `900_000 + r`, `python -m tests.diagnostics.x17_generated_design.run`) and its `reading.txt` |

**Default change.** `CTMLE(strategy="oat")` now fits the per-arm design. Neither design reports an
interval, as before this PR. The four registered `ctmle3` study modules pin
`oat_design="shared"`, and no study result moves.

## Evidence

| claim | witness |
| --- | --- |
| no registered study moves | a local probe of 44 subjects before and after (every shared OAT path, the selector paths, the TMLE bootstrap, one replicate of every subject of the four OAT studies): every array equal. The one difference is the stored `BootstrapSummary.inferential` flag of a shared OAT bootstrap (True to False), whose published columns were already diagnostic. `tests/unit/test_shared_oat_replay.py` gates this in the repo: it refits replicate 0 of both `ctmle3` studies to their committed rows at `rtol=1e-10` |
| the design | an exact law (`tests/discrete_law_oat.py`) where arm 0's per-arm design ties two covariate values that the shared design separates: the tied rows take the pooled projection to `1e-12`, and the two designs differ by 0.15 |
| the curve | on that law the diagnostic curve equals Theorem 1's row by row to `1e-12`, and differs from the efficient influence function by more than `1e-3` on the tied rows |
| the construction | in-sample longhands on both study laws, and a cross-fitted longhand with fixed weights, agree to `1e-8` in points, curves, `plugin_std_error` and `plugin_interval` |
| per-arm coefficients | each coefficient equals a scalar fluctuation on that arm's column alone to `1e-9` (logistic and linear); the one-step update solves each arm's equation |
| joint covariance and band | the contrast diagnostic SE is the stacked curve's, with a nonzero cross-arm covariance witness; with the flag set by `monkeypatch`, the band's critical value is computed from the stacked curves |
| weights | integer weights equal duplicated rows to `1e-7` |
| statuses | every per-arm case withholds with a reason naming condition (v) and `ctmle-oat-per-arm`; with the flag set by `monkeypatch`, every admitted case takes the TMLE status, estimated weights take `estimated_weight_plugin`, the band, E-value and VI answer; the revert-flag mutation control (dropping the flag from the key) still fails its check; save and load keep status and design |
| mutations | `TestEachMutationFailsItsCheck` applies 13 mutations by `monkeypatch`. Each fails its check. The status tests add controls for the hook, the strata and delta keys, the revert flag and estimated weights |
| diagnostics | each arm's Brier score and every truncation-curve row are recomputed from that arm's own column, with complement witnesses at two arms |
| capability rows | the 30-kind sweep gains `ctmle_oat` (per-arm) and `ctmle_oat_shared`; both must answer the `_LIVE` rows, and neither lists the E-value |

### The registered study `ctmle-oat-per-arm`

Declared before its run at `ff550d12` (calibration R sized at `e95e688f`). Both laws carry an
arm-specific outcome index and an instrument. The comparator is R `drtmle` 1.1.2 with
`adapt_g = TRUE`, by a binary recode per arm; the runner rebuilds each arm's TMLE curve on its
one-dimensional submodel and refuses a fit unless it reproduces `tmle$cov[1, 1]` to `1e-8`.

The gated run at `ad722652` stopped on its performance gates. The revert cells were red, with no
defect: `drtmle` agrees to `1e-8`, bias is equivalent everywhere, and the cells with the design
pinned to the truth are calibrated.

| cells | SE ratio | coverage |
| --- | --- | --- |
| primary, binary (7 estimands) | 0.78 to 0.85 | 0.888 to 0.916 |
| primary, three-arm (9 estimands) | 0.76 to 0.92 | 0.859 to 0.936 |
| calibration, binary / three-arm / weighted / repeats (R = 2,000) | 0.852 / 0.886 / 0.837 / 0.841 | 0.900 to 0.911 |
| generated design, estimated (R = 4,800) | 0.843, 0.889 | 0.901, 0.919 |
| generated design, oracle design | 0.997, 1.009 | 0.946, 0.950 |
| ladder n = 500 / 2,000 / 8,000 | 0.83 / 0.86 / 0.86 | 0.90 to 0.92 |
| type I, sharp null | 0.88 | 0.904 |
| default band, three-arm | | 0.871 joint |

Diagnostic `tests/diagnostics/x17_generated_design/` (binary law, in sample, 400 draws):

| fit | n = 1,500 ratio / coverage | n = 6,000 |
| --- | --- | --- |
| per-arm, estimated Q | 0.876 / 0.900 | 0.831 / 0.905 |
| + $c^\top \mathrm{IF}_\beta$ (true $g_0$) | 1.034 / 0.960 | 0.983 / 0.950 |
| per-arm, oracle Q | 0.997 / 0.938 | 0.988 / 0.950 |
| TMLE, known $g_0$ (direction control) | 0.944 / 0.915 | 0.921 / 0.935 |

{{Publication under `reporting`: fresh declaration at {{sha}}, red cells routed to F19, joint
cell {{decision}}, regenerated from `_x17_cache`. Results: truth {{x/16}}, paired {{x/16}},
property cells {{x/y}}.}}

## Deviations from the plan

- **The declared revert is applied.** The plan expected the per-arm interval to ship. The revert
  cells were red and the diagnosis found a theory gap (condition (v)), not a defect, so every `oat`
  fit withholds and the study publishes under `reporting`.
- **Estimated weights**: with the flag `False`, a per-arm fit on estimated weights takes
  `generated_design_plugin`. The `estimated_weight_plugin` branch stays behind the flag and is
  tested with the flag set.
- **The robustness control** is the main-terms GLM without `W1`, the confounder. The plan's
  main-terms GLM is no control on these laws (bias about 0). Without `W1` the bias is 0.0755.
  Chosen before any run.
- **The primary size** is `n = 1,500` on both laws. The harness holds one primary `n` per study.
- **The power cell** runs at `n = 2,000` (0.9999 on the per-arm SD, 0.955 on the efficient SD).
- **`root_n_and_efficiency` fits no ordinary `TMLE` on the same draws.** The harness has no
  reported-only family, so the evidence page reads the superefficiency off the ladder against the
  law-level efficient SD instead.
- **The point witness** uses an unpenalized logistic mechanism on the exact law.
- **The treatment learner** fits with `solver="newton-cholesky"` at `tol=1e-10`.
- **Locators** come from preprint v1.

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes: {{counts}} (targeted groups at `-n 2` pass locally)
- [x] `python -m tests.prose` findings are fixed, or carry `accepted: <reason>` in `tests/prose-report.md`
- [x] `nox -s docs` passes (sphinx-build -W locally)
- [ ] `python -m build`, strict Twine validation, archive checks, and clean install checks pass
- [ ] regenerated artifacts carry matching manifest hashes and line-feed endings

🤖 Generated with [Claude Code](https://claude.com/claude-code)
