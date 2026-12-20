# External follow-up audit findings

- Auditor: Codex (GPT-6), G missingness tilt interval scope
- Date: 2026-12-20
- cleverly-tmle commit: `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`
- PyPI version checked: none in this check. The [worker](runs/wave-g-tilt-scope.txt) used the 0.2.11 source checkout.
- Machine: GCP, Debian 12 x86_64, eight vCPUs, 31 GiB visible, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, Matplotlib 3.11.2, one native thread.
- Time spent: [7.63 s](runs/G/tilt-scope.time) on the worker plus source and record review.

## Summary

The targeted missingness tilt returns a positive validation reading even when the only requested interval is outside the cited study. This happens at γ = −2, a default endpoint, at γ = 5 and at 80% confidence for γ = 1. The full summary accurately describes the narrower study. The short summary and figure notes give no warning for these cases. Both parent ATEs remain experimental. This is one finding about the scope of the tilt's own license. One fixed sample cannot measure coverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| G-007 | S1 proposed | confirmed | validity | SENS | Missingness tilt licenses intervals beyond the measured γ values and confidence level |

## Findings

### G-007: Missingness tilt licenses intervals beyond the measured γ values and confidence level

- **Severity:** S1
- **Confidence:** confirmed by fixed probe, independent challenge pending
- **Lens:** validity
- **Area:** SENS
- **Component:** `result.sensitivity.missingness()`, `MissingnessTilt.readings` and `descriptive`
- **Location:** `src/cleverly/sensitivity/missingness.py:566–601,637–700`, `src/cleverly/validation/_interpretation.py:2754–2811,3062–3079`, `src/cleverly/sensitivity/_objects.py:435–437,521–524` and `src/cleverly/sensitivity/_summaries.py:1354–1369`.

**What is wrong.** Ask for only γ = 5. The returned ATE interval is [0.030320, 0.094461]. Its reading says `licensed=True`, rung `L2`, with an empty `descriptive` tuple. Every cited primary cell concerns γ = −1, 1 or 2. The extra calibration cell concerns γ = 2. The same positive reading appears when asking for only γ = −2, and when asking for only an 80% interval at the measured γ = 1. Even the default sweep includes −2 and −1.5 below the smallest measured value.

**Why it is wrong.** The [method page, What was tested](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/missingness-tilt.md#L3-L28) says “Each interval resolves through the evidence registry” and defines a separate target at each γ. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L3908-L3915) states the three measured γ values. Changing γ changes the functional of the missing outcomes. Changing the confidence level changes the limits whose coverage needs evidence. The [committed 4,000-row results](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/missingness_tilt_inference/summary.csv#L44-L46) cover the three stated targets. The [interval calibration positive](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/missingness_tilt_inference/properties.csv#L2) supplies no additional γ or confidence level. The [asymmetric interval check](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/asymmetric-refit/missingness-tilt-inference/scope.csv#L44-L46) also names precisely these three ATEs at α = 0.05.

The [constructor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/missingness.py#L581-L601) stores `level=1.0 - float(result.config.alpha_sig)` and resolves `_tilt_reading(result, targets[name], declared is not None)` once per estimand. The [scope rule](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L2754-L2811) uses γ to build evidence citations. Neither the requested γ nor the confidence level enters the eligibility conditions. The [object](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_objects.py#L521-L524) defines `descriptive` as the estimands whose nonzero interval lacks validation.

**Reproduction.** The [predeclared check](briefs/G-tilt-scope.md) ran with `bash briefs/short.sh g-tilt-scope 9bd50598e52c88960664671684a48a7d90ee7f85`. From the audit directory, with the pinned library installed from its checkout, the isolated command is `python -u -B -I probes/G/tilt_scope.py "$root"` where `root` is the library checkout. The central calls in an ordinary Python session use the [seeded sample and fitting helper](probes/G/tilt_scope.py#L74-L98).

```python
from probes.G.tilt_scope import sample, fit, figure

df = sample()  # seed 48937, 4000 rows
r95, r80 = fit(df, .05), fit(df, .20)
for r, gamma, direction in [
    (r95, (1.,), None), (r95, (5.,), None), (r95, (-2.,), None),
    (r95, (1.,), {0: 1., 1: 1.}), (r80, (1.,), None)
]:
    t = r.sensitivity.missingness(estimands=("ate",), gamma=gamma, arm_gamma=direction)
    a = dict(t.readings)["ate"]
    print(a.rung, a.licensed, t.descriptive, t.to_frame().to_dict("records"))
    print(t.summary(), t.summary(detail="full"), figure(t)["notes"])
```

Expected an interval-specific qualification outside the evidence, with measured cells still identified in mixed sweeps. The observed singleton results were as follows.

| Request | ATE | SE | Interval | Reading | Short warning and figure note about validation |
| --- | ---: | ---: | --- | --- | --- |
| [95%, γ = 1](runs/G/tilt-scope.jsonl#L6-L14) | 0.153908 | 0.015728 | [0.122587, 0.184348] | L2, licensed | absent |
| [95%, γ = 5](runs/G/tilt-scope.jsonl#L15-L23) | 0.062482 | 0.016350 | [0.030320, 0.094461] | L2, licensed | absent |
| [95%, γ = −2](runs/G/tilt-scope.jsonl#L24-L32) | 0.155789 | 0.012288 | [0.131388, 0.179681] | L2, licensed | absent |
| [95%, γ = 1, explicit equal factors](runs/G/tilt-scope.jsonl#L51-L59) | 0.153908 | 0.015728 | [0.122587, 0.184348] | L0, descriptive | present |
| [95%, γ = 1, treated arm only](runs/G/tilt-scope.jsonl#L60-L68) | 0.192608 | 0.014645 | [0.163488, 0.221014] | L0, descriptive | present |
| [80%, γ = 1](runs/G/tilt-scope.jsonl#L69-L77) | 0.153908 | 0.015728 | [0.133545, 0.173894] | L2, licensed | absent |

The [unsorted sweep](runs/G/tilt-scope.jsonl#L33-L41) and [default sweep](runs/G/tilt-scope.jsonl#L42-L50) each returned a single L2 reading. Seven of the ten nonzero default γ values lack a directly measured cell. Even allowing interpolation within the studied range would leave the two lowest default values and γ = 5 outside it. The γ = 0 row reproduced the parent and is excluded from this count.

**Impact.** A report using the public reading to select validated intervals can include an interval with no matching evidence, even when the user supplied no γ grid. The [user guide, When outcomes are missing](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L471-L476) directs readers to the summary and figure for the descriptive distinction. The different outputs matter for severity.

- **Metadata.** The positive license is on the tilt object. [Both parent estimates](runs/G/tilt-scope.jsonl#L2-L5) read `experimental` with influence-curve inference. The [support catalog](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L8944-L8948) assigns tilt eligibility to its own instrument. The exported frames have empty attributes and no license column.
- **Summary.** The short summary reports the correct confidence level and explains the missingness assumption. It gives no evidence warning on the implicit common-direction requests. The full summary correctly says the study assessed 95% intervals at γ = −1, 1 and 2 at n = 1,000 and qualifies other learners, laws and compositions. It also shows the 80% setting when requested. A careful reader can detect the mismatch. Neither summary literally prints “supported” for these tilted ATEs.
- **Figure.** The interval artist labels record the requested confidence level and the plotted endpoints agree with the table. `plotting.notes(fig)` is empty for the six implicit common-direction calls. For both direction controls it contains a descriptive warning. These are [stored notes](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_core.py#L842-L883), separate from text drawn on the canvas.

**Severity judgment.** The strongest counterargument is that L2 describes evidence for a family of fits, with the measured cells available in the full summary. The [reading's documented subject](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/sensitivity/_objects.py#L435-L437) is the target's interval. In a singleton request outside the range, there is no measured interval in the result to which the positive license could apply. That affirmative answer and its effect on the default warning justify proposed S1 under audit §9. The γ extrapolation alone supports the proposal. The 80% comparison shows another unchecked dimension of the same rule. No failure of numerical coverage, mistaken confidence level, positive parent support or Boolean refutation decision is claimed.

**Suggested fix.** Resolve evidence per estimand, γ and confidence level, retaining the parent at zero. Mark unmeasured intervals descriptive unless an explicit extension justifies their scope, and identify the affected rows in summaries and figure notes.

**Related.** [X176-F1](../library-audit-2026-12-06/findings/X176-F1.md) treated the same type of overbroad positive license as a blocker for marginal sensitivity bounds. Its per-row fix concerns a different method. [CDR-001](../codex-deep-review-triage.md#L14) concerned using the wrong spread. [EFA-098 and EFA-099](C-journey-results.md#findings) concern stale API text and losing an already descriptive reading in the export.

## Coverage

The [deposited stream](runs/G/tilt-scope.jsonl) at plans checkpoint `bfd7d123461` contains all 89 records. All 19 attempts returned, with empty Python warning lists, [status zero](runs/G/tilt-scope.status) and empty stderr. The 50 checks matched the declared implementation predictions, including the suspected excess licenses. No inspection flag fired. All 23 rows had finite, ordered limits and positive SEs. The table retained request order and all bar segments matched the corresponding limits in sorted γ order.

Of 4,000 outcomes, 3,099 were observed. Seven calls shared one fit. Only `alpha_sig` changed on the second fit. The [paired checks](runs/G/tilt-scope.jsonl#L78-L89) show agreement within the declared tolerances across overlapping rows, unchanged numbers for the explicit equal-direction control, and strictly narrower limits at 80% with the same point and SE. The treated-only direction and both extrapolations changed the point. These controls test scope and routing on one sample of the study law. No study was rerun.
