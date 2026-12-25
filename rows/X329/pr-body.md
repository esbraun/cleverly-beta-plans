<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_013CscbJrJhves7imeu355zq?thread=cmsg_013CscbJrJhves7imeu355zq1cBBTUgMuvkvLQq32K64YB)_

## What this changes

On a cross-fitted fit, the value of a deterministic treatment rule now counts all rows that follow the rule as one weight when the sparse-arm label is decided. This covers a learned rule, the optimal rule, and a known rule beside them, beside a stochastic regime or at an intermediate level. The count uses the weights of the reported estimate, which on a fold-evaluated report also divide by the fold's mass, and on a clustered fit counts clusters. Before, the label read the smaller arm's count, so a learned rule that treats few rows read `experimental` with a reason that did not hold, while the same rule declared as a known regime read `supported`. Start with `TMLE._composition_labelled` in `src/cleverly/estimators/tmle.py`.

#1257 brought the by-arm count after `learned-rule-ovb-limits` had run. A rerun of that study then stopped at `check_support` on cells S4 and S5. That check is unchanged.

The value of a learned rule that gives at most 5% of the rows, by weight, another treatment than its most common one now prints a warning, `one_sided_rule`, and one that treats all rows alike a note, `one_treatment_rule`. Neither sets the label. In S5, samples that learned such a rule tended to overstate its value: 654 such draws of two studies cover 0.87, against 0.95 overall.

No estimate, standard error or interval moves. In-sample fits, contrasts, stochastic regimes and every other composition keep their count.

Row: X329

## Evidence

- Every estimate of all 4,000 S4 and all 4,000 S5 property draws of `learned-rule-ovb-limits` reads `supported`. By arm, 11 S4 draws and 82 S5 estimates read `experimental`.
- Rules frozen from the labelled S5 draws and refitted on fresh samples: the 896 fits with 1 to 20 treated followers cover 0.959.
- On their own samples the 80 labelled draws at z = 1 cover 0.86. The evidence points to selection and not to a short standard error: `Static(0)`, which reads no treated row, covers 0.83 on the same draws. The summary, the evidence page and the limits of T47 now say so.
- **Studies.** None reruns. `ovb-limit-default-level` stands: every draw with a relabelled estimate was refitted (489 of S5, 27 of S4), the share in scope rises (0.970 to 0.993 at S5 z = 1), in-scope coverage moves by at most 0.004, and no verdict turns. Its `recorded-before.md` row and page note say so. No artifact changed.
- Targeted tests pass. The full suite is left to CI.

**Edits to shared tests.** Two stubs in `test_arm_leverage_compositions.py` take the new argument and keep their mutations. In `test_design_width_longitudinal.py`, the list of steps that write a support record names the new shared helper `_with_condition` in place of `with_cluster_condition`, which now calls it; a new test checks that the helper writes beneath the width. In `test_omitted_variable_refusals.py`, the list of public fields of `SensitivityBounds` gains the new optional `rule_conditions`, so its count of optional fields is 17; the required ones are unchanged. No threshold or floor moved.

## Docs

Updated: `inference.md` (technical reference and user guide), `reading-output.md`, `roadmap.md` F44(e), `learned-rule-ovb-limits.md`, `ovb-limit-default-level.md`.

Docs-waiver: docs/technical-reference/index.md: the T47 limits gained one sentence, and the index names no limit of that row
Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the page does not describe the sparse-arm count, which inference.md owns
Docs-waiver: docs/user-guide/sensitivity.md: the bounds and robustness summaries repeat the estimate's two rule conditions, which reading-output.md and inference.md describe

## Checks

- [x] `ruff check .` and `ruff format --check .` pass
- [x] `mypy` passes
- [ ] `pytest -q -n auto --dist loadgroup` passes (left to CI)
- [x] `python -m tests.docs_impact` passes
- [x] `python -m tests.prose` findings are fixed
- [x] `nox -s docs` passes

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Ln1E4aGCmoi9RK9unK461X
