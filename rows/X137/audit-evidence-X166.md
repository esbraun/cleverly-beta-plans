# X137 audit evidence from X166 (g-formula and sequential baselines)

X166 measured `SequentialGComputation` (`method="gcomp"`), `SequentialIPW` (`method="ipw"`) and
`ParametricGFormula` (`method="parametric_gformula"`) through the study API, using the X145 harness
on the `longitudinal` family: 5 nodes, 10 Gaussian time-varying covariates per node, and `p`
baseline columns. Every read model is a `GLM`, the methods' default.

- Route: [`external-review/library-audit-2026-12-06/evidence/X166/probes/scale/baseline_route.py`](../X166/probes/scale/baseline_route.py),
  with `route_options.method`.
- Code: cleverly-tmle `f89da19b` for the audit cells, and main `5535a74b` for the g-formula ladder
  and the fix cells.
- Machine: 4 cloud cores, 16 GB, one worker.

Cell spec form: `{"cell_id": ..., "route": "../../external-review/library-audit-2026-12-06/evidence/X166/probes/scale/baseline_route.py:build",
"data": {"family": "longitudinal", "n": N, "p": P}, "learner": "L0", "repeats": 1,
"route_options": {"method": M}}`. The table is in [`external-review/library-audit-2026-12-06/evidence/X166/coverage.md`](../X166/coverage.md),
section C7.

## Chokepoints in scope

| X137 chokepoint | at 100k x 100 | ladder | verdict |
| --- | --- | --- | --- |
| longitudinal routes hold several copies of the widest history design | `gcomp` 2.85 GB, 5.8 designs above the data; `ipw` 8.15 GB, 21.9 designs | `ipw` 20k x 20: 27.9 designs | `gcomp` passes. `ipw` breaches the 8-design line. Filed as major [X166-F9](../../external-review/library-audit-2026-12-06/findings/X166-F9.md), owner X166: each mechanism factor kept an (n, P) projected score for the whole fit. |
| a model's influence-curve pieces kept whole | `ParametricGFormula`, extrapolated: about 13 GB | 5k x 20 to 20k x 100: 0.91 to 4.00 GB, 55 to 132 designs | Blocker [X166-F1](../../external-review/library-audit-2026-12-06/findings/X166-F1.md), owner X166. Fixed in cleverly-tmle #1158: 20k x 100 1.41 GB, 40k x 100 1.60 GB, R0 extrapolated to about 2.2 GB. |

## Other measurements (not X137 chokepoints)

- Wall time at R0: `gcomp` 413 s cold and 392 s warm; `ipw` 401 s and 411 s. The g-formula
  extrapolates to about 5,200 s. Its time goes to its own GLM fits and its Monte Carlo
  simulation, and grows linearly in n: 254 s at 20k x 20, 515 s at 40k x 20.
- The harness counts no `GLM` fit, so the `planned_fits` check used a counting learner (probes p07
  and p15). The counts match.
