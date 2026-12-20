# G · Band-rank placebo scope at the public interface

Release b266d4d6332d0e2a808cfd425a0c88706adf5fcf, library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e, [environment](runs/wave-g-band-fixed.txt). The [fixed comparison](briefs/G-band-fixed.md) completed at f5bb8a3b955. The environment and results packets both verified. [Thirteen records](runs/evidence/g-band-fixed.jsonl) contain all 164 refits, with finite estimates and standard errors and no failed draws. This is a metadata check only. No inference about false rejection probability or power follows. See [the independent source challenge](reviews/G-band-challenge.md).

## Results and documentation

The reported LJ1 null rejection count and the reference's promise about replacing a classifier are G-003 and G-004, now EFA-079 and EFA-080. With the published classifier and ordinary logistic replacement respectively the 20-refit calls produced L2 on both designs. In the table, values are the test's two-sided p-values. All six verdicts were passed. The four-refit column reports the actual rung on a separate control, for which the result carried no Boolean decision.

| Law | Fitted route | Original support | 20 refits | Four refits |
| --- | --- | --- | ---: | --- |
| PJ1 | Published classifier | experimental | .87781 | L0 |
| PJ1 | Logistic classifier | experimental | .93368 | L0 |
| PJ1 | Conditional density | experimental | .55764 | L0 |
| LJ1 | Published classifier | supported | .88253 | L0 |
| LJ1 | Logistic classifier | supported | .82153 | L0 |
| LJ1 | Conditional density | experimental | .68135 | L0 |

Changing the PJ1 draw to band_draw at 20 refits also returned L0 with no decision. The comparison used a five-fold configuration throughout. Changing the learner alone has a separate product-rate qualification. Both density cases used the same requested logistic learner as the corresponding replacement classifier. The saved configuration records the resolved estimation route on each parent fit. Inspect the refits separately before asserting which route each of them used.

## Findings

### G-005: Band placebo checks can pass using a density method excluded by their calibration study

- **Severity:** S1 candidate, under independent challenge
- **Confidence:** reproduced on the original samples, pending independent review
- **Lens:** seam
- **Area:** REFUTE
- **Component:** Band-rank placebo verdict, point and three-node longitudinal shifts
- **Location:** [Study limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/refuter-calibration-band.md#L149-L152). The density reading “stays descriptive”. See `src/cleverly/validation/_interpretation.py:386–452,539–595,1000–1026,1694–1736,3067–3082` and `src/cleverly/validation/refute.py:4600–4613,5069–5097,6981–7014`.

**What is wrong.** The two 20-refit checks returned `passed=True` with a scope sentence describing classifier calibration. Their parent fits report `actual_route="density"` and experimental effect estimates.

**Why it is wrong.** Neither band study cell measured the density route. The configuration used to resolve the verdict leaves out the ratio method. The placebo null target of zero does not on its own assign an error rate to the t decision. The public result warns against interpreting the check as evidence against confounding, but does not identify this exclusion.

**Reproduction.** Use the [fixed probe](probes/G/band_fixed.py) with the library root and its src on PYTHONPATH, as specified by the [brief](briefs/G-band-fixed.md). The central calls reduce to

~~~python
for name, n, draw in (("PJ1", 2000, fixture.draw_point), ("LJ1", 3000, fixture.draw_panel)):
    data = draw(n, seed=7)
    fit = build(name, data.copy(deep=True), "density")  # fit seed 8
    for count in (20, 4):
        t = refute(fit, estimand=fixture.CELLS[name].estimand, tests=("placebo",),
                   n_replicates=count, random_state=11)["placebo"]
        print(fit.config.ratio_route.route, t.rung, t.verdict, t.passed)
~~~

Expected descriptive output at both counts. Observed L2 passed at 20 and L0 descriptive at four. See [point](runs/evidence/g-band-fixed.jsonl#L6-L7) and [longitudinal](runs/evidence/g-band-fixed.jsonl#L12-L13). The point fit warned about extrapolation. The longitudinal fit warned about sparse influence. Similar refit warnings occurred. Neither message addressed the eligibility of the placebo verdict.

**Impact.** Users can treat a descriptive result as having passed a calibrated test. The point or longitudinal treatment effect, its standard error, the effect of confounding and the operating characteristics of either placebo test are outside this comparison.

**Suggested fix.** Include the actual ratio route in decision matching and restrict these two verdicts to the measured classifier method. Keep descriptive output and a precise explanation on unsupported routes.

**Related.** EFA-080 concerns a change within the classifier method. EFA-012 concerns the meaning of a different negative control.
