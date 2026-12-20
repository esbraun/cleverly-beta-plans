# Missingness tilt interval scope

**Hold for independent preflight.** One fixed public-API check on library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. The [script](../probes/G/tilt_scope.py) asks whether the evidence reading for a targeted tilt changes when only γ or the interval level changes. The [hospital result](../reviews/C-tilt-challenge.md) already reads descriptive and cannot answer this question. This check measures no coverage, bias or power. No Monte Carlo study or regeneration of registered results.

## Evidence and competing readings

The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L454-L484) distinguishes targeted intervals and diagnostic spreads. It directs readers to the summary and figure for descriptive status. The [technical reference](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/validation-methods.md#L3908-L3915) specifies γ ∈ {−1, 1, 2}. The in-sample 4,000-row ATE results in `tests/canonical/missingness_tilt_inference/summary.csv:44–46` are precisely those three cells. `src/cleverly/validation/_interpretation.py:2745–2811` attaches 95% evidence and those γ values to the contrast rule. Read the registered 95% estimand intervals separately from the 99% Monte Carlo uncertainty on performance estimates.

The code predicts one reading per target, independent of the requested γ and confidence level. See `src/cleverly/sensitivity/missingness.py:566–601,637–700`. The tilt still uses the fit's `alpha_sig` for its intervals (`sensitivity/_tilt_targeting.py:601,711,733`). The strongest competing interpretation is that the reading describes a fit family and the full summary accurately quotes its measured cells. Inspect the actual wording. A difference between what was measured and a returned license is evidence about scope only. An absent table field alone is already C-115. Do not call this a new S1 solely because an interval exists or a caveat is absent from the table.

## Fixed sample and comparisons

Use the in-sample 4k law and estimator from `tests/studies/missingness_tilt_law.py:1–17,116–132` and `tests/studies/missingness_tilt_inference.py:119–161,283–315`. The source-only script spells out the law and uses a new seed 48937. One normal and one independent binary covariate determine binary treatment and, with treatment, MAR observation and binary outcome. The outcome model includes treatment-by-covariate interaction. Both mechanisms are main-terms logistic. The outcome pipeline uses pairwise interactions, standardization and logistic regression. All three use C = 10,000 and 5,000 iterations maximum. Request the study's five estimands with in-sample TMLE, random state 0, one job. Read only `ate`. Fit once per confidence level, on copies of the same frame. Every 95% call uses one fitted result. Only `alpha_sig` changes for the 80% fit.

| Call | γ | Level | Direction | Predicted reading | Purpose |
| --- | --- | --- | --- | --- | --- |
| anchor | 1 | 95% | implicit common | L2 | measured positive control |
| far | 5 | 95% | implicit common | L2 | outside the measured range |
| negative | −2 | 95% | implicit common | L2 | unmeasured default endpoint |
| mixed | 5, 0, −1, 2, 1, −2 | 95% | implicit common | L2 | separate declared cells, MAR and extrapolation in one unsorted call |
| default | omitted, 11 values from −2 through 2 | 95% | implicit common | L2 | actual default with measured and unmeasured values |
| explicit_equal | 1 | 95% | explicit (1, 1) | descriptive | identical numerical target, declared direction outside study |
| treated_only | 1 | 95% | explicit (0, 1) | descriptive | genuinely different target and warning control |
| level80 | 1 | 80% | implicit common | L2 | unmeasured interval level at measured γ |

The predicted readings are implementation predictions. For evidence adjudication only the implicit common 95% cells at −1, 1 and 2 were studied. Treat γ = 0 as the parent's interval. A theoretical justification for interpolating between measured γ values would still leave −2 and 5 outside the range. An explicitly equal direction is a deliberate syntactic control. Its withdrawal by itself is no defect.

* Inspect each parent, every call's rows and frame attributes, named reading, rung, study and cell IDs, evidence sentence, short and full summaries, plot notes and bar labels. Read all recorded warnings including convergence warnings. `plotting/_core.py:842–883` stores notes separately from the canvas. `plotting/_sensitivity.py:67–98,429–489` sorts γ and draws intervals. Compare each drawn pair of limits to its own row in sorted order. Keep table order as requested.
* Require finite values, positive SEs and limits enclosing the point. Match the MAR point, SE and limits against the parent, overlapping rows across calls, and all four numbers for the equal-direction control. Use equal shapes, absolute tolerance 1e−10 and relative tolerance 1e−9. Require point separation above 1e−8 from the anchor for γ = 5, γ = −2 and the treated-only direction. The 80% call should preserve point and SE and strictly narrow both bounds. These checks establish that the inputs affected the calculation.
* Require a licensed anchor with the correct study and two descriptive controls with warnings in both the short summary and figure notes. If a contrast is refused, lacks usable limits, does not move, or has an unanticipated warning, inspect that comparison separately before inferring anything about silent extension. Preserve every failed control. A measured-only, qualified or withheld reading refutes an unqualified-license claim on that call. A surprising license merits independent review against all surfaces and the named cells. Do not infer that coverage failed, that a parent support label is wrong, or that a full summary hid a restriction it actually prints.

## GCP worker

After independent preflight, the coordinator uses the [VM guide](../../../guide/study-vm.md) with the reviewed plans revision, clean private prefix, slot, spend and preview checks. Use a fresh private eight-vCPU, 32 GiB worker with a one-hour lease. From the audit directory run

```bash
bash briefs/short.sh g-tilt-scope "$REV"
```

The dispatcher should use the locked dev environment with Python 3.13, the pinned library source alone, Agg, one native thread, the 3 GiB available-memory stop and process-group cleanup. Its isolated command is

```bash
one g-tilt-scope runs/G/tilt-scope 360 -I probes/G/tilt_scope.py "$root"
```

Expect under two minutes of probe time, with a 360-second ceiling. Stay active with foreground checks every few minutes until termination. Verify checksums, status zero, stderr, timing, clean library state and no surviving processes. Keep `runs/wave-g-tilt-scope.txt` and the `runs/G/tilt-scope` JSONL, status, stderr and timing files. The complete stream has start and end records, two parent records, eight tilt records, eight plot records, 19 attempt records and 50 checks, totaling 89 records for 23 tilt rows. A zero exit alone does not validate a check. Review exceptions, `inspect`, missing cases and all warnings. The coordinator pushes each verified checkpoint including partial outputs. On interruption reconcile prior deposits and resume only unstarted work under a separately reviewed instruction. Do not replace a result, retry to improve a reading, save individual data, or change any settings. Verify worker and disk removal.
