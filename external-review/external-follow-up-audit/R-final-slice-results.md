# R · Refutation, sensitivity, diagnostics and support labels

**Nine packets completed. The bands replay stopped after one result.** No historical erroneous verdict, estimate reuse or false support label recurred in the recorded cases. The current band rule excludes the old ten-draw verdict by construction, with limits on what ran below. Two new presentation failures obscure real distinctions at licensing thresholds. Several control fits stayed experimental for independent reasons.

## Evidence

[Worker](runs/wave-finalslice-all.txt) at library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, plans `0feb96db17612c3aeb6f8e451db7b075c64a2fa2`, receipts at `df503d28952189b36fc9ade83b5b41078d7b370d`. Debian 12 x86-64, 8 CPUs, 31 GiB, no swap, six one-thread limits, Python 3.13.18, cleverly 0.2.11 from source, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1 and scikit-learn 1.9.1. No PyPI comparison. [Brief](briefs/R-final-slice.md), [historical revisions and blob IDs](R-final-slice.md), [dispatcher](probes/R/final_slice.sh) and [driver](probes/R/final_slice.py). The assignment used

```bash
bash briefs/short.sh finalslice-all 0feb96db17612c3aeb6f8e451db7b075c64a2fa2 bands,gamma,tips,cache,units,propensity,missing,walk,clusters,assessment
```

## Regression of earlier fixes

Each receipt links to text stdout. Timing columns give seconds against the cap and peak RSS in KiB. Each status agrees with GNU time. All nine zero exits include a completion marker. Only bands and clusters have stderr. Some historical scripts suppress warnings or print them on stdout.

| earlier id | receipt | exit | seconds | KiB | still reproduces? | close variant fails? | EFA id |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| [X173-F1][173] | [bands](runs/R-final-slice/bands.jsonl) | 1 | 5.93 / 480 | 272884 | Old keyword refused. One default result had no verdict. Remaining gate derived below. | n = 400 and mutation unrun. | — |
| [X176-F1][176a] | [gamma](runs/R-final-slice/gamma.jsonl) | 0 | 43.80 / 900 | 316520 | No. All seven licensing decisions correct. | Pair straddling 1.5 loses the distinction in summary text. | R-129 |
| [X176-F3][176b] | [tips](runs/R-final-slice/tips.jsonl) | 0 | 12.12 / 600 | 309624 | No. Risk ratio defaults match explicit one. | No on odds ratio or interval searches. | — |
| [X178-F1][178a] | [cache](runs/R-final-slice/cache.jsonl) | 0 | 6.50 / 300 | 356896 | No. Arrays and Series yield two distinct matching answers. | No after in-place edit and restoration. | — |
| [X178-F3][178b] | [units](runs/R-final-slice/units.jsonl) | 0 | 11.26 / 480 | 386452 | No on all four archived scripts. | No with declared bounds in either split setting. | — |
| [X182-F5][182a] | [propensity](runs/R-final-slice/propensity.jsonl) | 0 | 6.77 / 300 | 270992 | No on p12. The p13 coverage question remains untested. | Truncation reasons distinguish all added settings. | R-130 related derivation |
| [X182-F7][182b] | [missing](runs/R-final-slice/missing.jsonl) | 0 | 6.37 / 300 | 269648 | No false support. The reason changes above 0.01. | 0.010001 displays as 0.01 in both reasons. | R-130 |
| [X182-F10][182c] | [walk](runs/R-final-slice/walk.jsonl) | 0 | 6.61 / 420 | 304608 | No. All three estimates lost support on the short walk. | No when halving the bound. | — |
| [X182-F13][182d] | [clusters](runs/R-final-slice/clusters.jsonl) | 0 | 6.03 / 360 | 270724 | Neither reconstructed extreme read supported. Other guards intervened. | Size effect isolated at 200 clusters. Ten-cluster control inconclusive. | — |
| [X182-F18][182e] | [assessment](runs/R-final-slice/assessment.jsonl) | 0 | 6.04 / 420 | 273016 | No. Count alone demotes both readings at 200. | No at the 799/800 boundary or after moving one row. | — |

### X173-F1 · One recorded result and the remaining verdict rule

The [first and only record](runs/R-final-slice/bands.jsonl#L5) uses the p06 Gaussian frame of 1,000, data seed 173960001, fit seed 1, refutation seed 3. Ten simulated-outcome draws gave L1 and `passed=None`. Bias, SE ratio and coverage were 0.3381, 1.0438 and 1.0. Each `inside` was false and each verdict marker was None. [The traceback](runs/R-final-slice/bands.stderr) stops in the next argument construction, outside p06's exception handler, with `TypeError: EquivalenceBands.__init__() got an unexpected keyword argument 'minimum_draws'`. The [driver](probes/R/final_slice.py#L60-L84) never reached the remaining default calls, the other custom calls, reassignment, any n = 400 call, the double mutation or the error tally. One record out of 15 planned, no completion marker.

**Exact derivation at the pin.** Paths below are under `src/cleverly/validation/`.

1. `_readings.py:42,301–351,364–371` fixes the minimum at 400. The frozen dataclass has only bias, SE ratio and coverage fields. The historical values 10 and 2 for `minimum_draws` are equally inadmissible, including with loose bands. Dropping the keyword allows the loose triple (50, (0.01, 100), (0, 1)), which differs from the calibrated triple.
2. `refute.py:917,7538–7550,4629–4631,4696–4706,4722–4766,4775–4837` sends simulated, dummy and plasmode outcomes through the same test. There are at most ten records from ten seeds at either frame size. Failures, inconsistent families or undefined readings leave the initial no-verdict state. Otherwise only licensed readings satisfying **both** the count and default-band gates enter `licensed_inside`. Ten is below 400. The list stays empty and the short-run branch gives L1 with no verdict. Loose bands independently fail the equality test even at a sufficient count.
3. `_reassignment_test.py:364–424` independently requires calibrated bands and enough usable draws. At ten every reading has a withholding reason. No reading can carry a verdict. The fallback rung depends on license eligibility.
4. The n = 400 setup repeats the retired keyword, so even skipping the failed p06 loop would stop before the mutation. With a valid loose triple instead, the planned mutation sets the count threshold to ten and forces the band check true. **Conditional on ten usable, varying draws** on the point fit, the bias reading then suffices to reach L2. Its exact registry row covers point designs (`_interpretation.py:286,431–453,2930–2945,3067–3079`), and `refute.py:4600–4612,4772–4797` always keeps bias when readings exist. A verdict would equal the conjunction of the licensed inside flags. The actual n = 400 refits and that conjunction are unknown.

[Prior targeted evidence](runs/R/focused.tsv#L37-L38) consists of two passed simulated-outcome cases only. The ordinary ten-draw test checks L1 and the 400-draw explanation. The loose-band test lowers the minimum to ten and forces intervals inside, leaving the nondefault-band check active (`tests/unit/test_generated_outcome_refutation.py:981–1013,1043–1062,1074–1083`). Neither executed the proposed double bypass. No claim about operating characteristics or a completed historical replay follows.

### X176 and X178 · Controls

* **Gamma.** The singleton 1.5 was licensed L2. The mixed 1.5, 3, 6 grid gave L2, L0, L0 with a warning naming 3 and 6 and a descriptive interval crossing at 6. The singleton 6 gave L0 and a general warning. The boundary pair gave L2 then L0. Table flags and readings agree throughout. Copying the first flag would incorrectly license 3 and 6 on the mixed grid and 1.500001 on the boundary grid.
* **Tipping.** With `arm_gamma={1:-1,0:1}`, the risk and odds ratios went from 1.297221 and 1.609268 to 0.996346 and 0.993316 between γ = 0 and 1. Default, explicit null 1 and named facade searches agreed for each point (0.98482499 and 0.98482563) and CI (0.61513235 and 0.61470332). Both point crossings are within the solver's `xtol=1e-4` of the ATE zero 0.98482411 (`sensitivity/missingness.py:1679`). Explicit zero gave None in all four ratio searches. No combined report or implicit single-estimand facade was captured.
* **Cache.** Altering positions 100–899 gave two cache keys per input type. Means were 0.02447748 and 3.98986964 for both types. Mutating one Series in place returned the same pair then the first value again. A representation-only key yielded one distinct value. The displayed refuted SD was NaN throughout the paired outputs. The comparison uses means.
* **Units.** All 32 comparisons on 26 fits matched the maximum absolute stored component times outcome span to printed precision and passed the stated threshold. Counts were 3 for p01, 6 each for p02 and its two fixed-bound variants, 9 for DR-TMLE including mechanism and reduction, and 2 for p13. Omitting span reversed the verdict at multipliers 1e−6 and 1e−5 in all three p02 series and at 1e−5 in p13. For example, 5.1072e−11 becomes 7.1566e−15 against 1.3571e−11. Both validation and assessment passed at 1e−5 and 1 with worst ratio 0.000527. The component check reads repeat one. The one-step support condition remained experimental independently of the score verdict. The [earlier large-outcome unsolved check](runs/R/tail.tsv#L32-L35) is separate.

### X182 · Which conditions actually changed

* **Treatment bounds, p12.** Of 16 fits, only the cross-fitted T02.binary at (0.025, 0.975) read supported. Auto and (0.01, 0.99) had no truncation condition but stayed experimental for sparse arms, about 16 effective rows against 20 cross-fitted and 19 against 160 in sample. The in-sample T01.binary at (0.025, 0.975) named both truncation and sparse arms. Both schemes named truncation at symmetric lower limits 0.05, 0.1, 0.2, 0.3 and at (0.01, 0.95). The last also had sparse arms in both schemes, as did 0.05 in sample. The stacked `unmeasured_truncation` qualifier at 0.025 concerns the [few-cluster floor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/inference.md#L971-L977). T02's own measured pair is allowed (`_support_rows.py:9133–9167`). The auto and 0.01 controls discriminate by reason only. The empirical design share outside (0.2, 0.8) was 0.488. No coverage conclusion follows.
* **Missingness bounds, p15.** All eight estimates stayed experimental on T25 or T26.binary. At 0.01 only the sparse-arm reason appeared (10/160 in sample and 11/20 cross-fitted). At 0.010001, 0.1 and 0.3 both schemes stated the missingness condition. Only cross-fitted 0.3 had that reason alone. Thus the reason comparison works while the label comparison does not.
* **Short walks, q03.** Every row retained G46.tmle.binary_k3. The default solved all six nodes and supported low, high and the contrast (0.619982, 0.706950, 0.086969). At step bounds 1e−4 and 5e−5 all three were experimental (0.591666, 0.704291, 0.112625 and 0.591441, 0.704297, 0.112856). Both walks passed low 1–2 and high 1. Low 3 and high 2–3 reached 20 iterations, failed the diagnostic and emitted convergence warnings. At 1e−4 the reason named only low 3 and high 3. High 2's relative score 0.00083686 cleared the label's 0.001 tolerance despite nonconvergence. At 5e−5 it rose to 0.001043744 and all three were named. This is the [documented distinction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/longitudinal-tmle.md#L294-L306). All three fits also printed a sparse-influence warning.
* **Cluster sizes.** In the reconstructed GLM fits the two original largest-to-mean ratios 100.25 and 5 and the ten-cluster variant at 4 lost their rows on dependence. The two ten-cluster departures also had about 9 and 19 effective arm rows against 160. Equal tens at J = 10 matched T11.in_sample but remained experimental (44/160). These calls do not isolate the T11 limit of 3.34. At J = 200 equal tens supported T10.unweighted, while one 30 among 199 tens gave an explicit size mismatch, 2.97 against 2.05 by rows and weight. The [stderr warning](runs/R-final-slice/clusters.stderr) reports 16.7% outside [0.2325, 0.7675] without a case ID. Separate [targeted passes](runs/R/focused.tsv#L22-L26) include an isolated in-sample comparison using one 40 among 29 fives with sparse-arm labeling disabled (`tests/unit/test_cluster_limits.py:203–224`). The equal-size mutation recorded there was cross-fitted only.
* **Score assessment.** At J = 200 with the size flag omitted and 799 with it false, both direct readings cited count alone. At 200 with the flag true they cited both conditions. At 800 with the flag false both supported the clustered study and with it true both cited size alone. The driver explicitly supplied False at 800, the default in `effect_curves.py:1415`. The two external-score fits went from supported with 800 fives to experimental for size alone after moving one row (a six and a four). This verifies propagation through the public fit.

## Findings

### R-129: A marginal-bounds summary gives the same gamma to licensed and descriptive rows

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SENS
- **Component:** Marginal sensitivity limits and their summary
- **Location:** [src/cleverly/validation/_interpretation.py:1136–1143](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/validation/_interpretation.py#L1136-L1143), `src/cleverly/sensitivity/_summaries.py:1123–1132,1158–1167`

**What is wrong.** At γ = 1.500001 the reading reports “strength 1.5 (above 1.5)”. The two printed rows for γ = 1.5 and 1.500001 are identical, both labelled 1.5. Only the latter is descriptive. The warning names 1.500001 correctly, but neither displayed row has that identifier.

**Why it is wrong.** The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/sensitivity.md#L412-L418) says the summary marks intervals above the measured 1.5 as descriptive. The comparison retains a relative tolerance of 1e−9. The reason formats `{fit.strength:.4g}`, the table `{row.gamma:g}` and the warning `{value:.10g}`.

**Reproduction.** Run the assignment above, task `gamma`. The [driver](probes/R/final_slice.py#L86-L101) uses X176 p06 up to its grid loop (seed 0, n = 8,000, 20 covariates, five folds). With that `res`,

```python
b = res.sensitivity.marginal_bounds(gamma=(1.5, 1.500001))
for row in b.rows:
    print(row.gamma, row.limit_licensed, row.limit_reading.sentence)
print(b.to_frame().to_string(), b.summary())
```

[Observed](runs/R-final-slice/gamma.jsonl#L99-L123) L2/True then L0/False with distinct values in the frame. Both summary rows show `1.5  0.681  1.326  [0.635, 1.372]`. Expected readable, distinct grid keys that match the warning. The separated 1.5, 3, 6 grid identifies the descriptive rows correctly.

**Impact.** A reader of the printed report cannot map its warning to the interval by the displayed gamma. This affects the interpretation of which row has evidence. The license decision and numerical frame are correct.

**Suggested fix.** Use consistent, distinguishing precision in the reason, grid, breakdown and warning. Mark descriptive rows directly.

**Related.** [X176-F1][176a] fixed the decision. [EFA-044][044] concerns a different formatter in dose-response support.

### R-130: The missingness reason prints a floor of 0.01 above 0.01

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Point TMLE nuisance floor
- **Location:** [src/cleverly/_support.py:4045–4055](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L4045-L4055)

**What is wrong.** For a valid floor of 0.010001 the reason says “nuisance_bound=0.01, above the floor 0.01 every study ran.” It then recommends 0.01 or lower.

**Why it is wrong.** [Point-treatment TMLE, Variations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/point-treatment-tmle.md#L840-L850) distinguishes 0.01 from a higher floor. The implementation compares against 0.01 times (1 + 1e−9) but displays the input as `{floor:.4g}`.

**Reproduction.** Run the assignment above, task `missing`. The [driver](probes/R/final_slice.py#L178-L182) extends [p15](../library-audit-2026-12-06/evidence/X182/probes/p15_nuisance_bound_label.py) (seed 0, n = 2,000). With that frame and imports,

```python
glm = LogisticRegression(C=np.inf, max_iter=1000)
for cf in (False, True):
    m = TMLE(outcome_learner=glm, treatment_learner=glm,
             missingness_learner=glm, nuisance_bound=0.010001,
             cross_fit=cf, random_state=0, estimands=("ate",))
    print(m.fit(frame, outcome="Y", treatment="A", delta="D")
          .single().estimates["ate"].support.reason)
```

[Both splits](runs/R-final-slice/missing.jsonl#L17-L20) print the same contradictory comparison. Expected 0.010001 above 0.01. The actual 0.01 control excludes this condition and 0.1 and 0.3 display distinctly.

**Related derivation for treatment bounds.** All eight recorded settings were distinguishable. Separately, for the T02.binary comparison at n = 4,000, a pair (0.025001, 0.975) fails the lower-end test against both the studied (0.025, 0.975) and the automatic lower limit 5/(√4000 log 4000) < 0.01. `_support.py:3581–3593,3643–3659` uses four significant digits for both pairs. Thus the reason would call (0.025, 0.975) narrower than (0.025, 0.975). This follows from the formatter and comparison alone (`_support_rows.py:9133–9167`, `utils/bounds.py:140–166,169–179`). This extra pair was never run.

**Impact.** Users cannot see what to change from the displayed floor. The missingness condition was correctly applied, and an independent sparse-arm condition also affected both boundary fits. No incorrect support label or numerical defect is demonstrated.

**Suggested fix.** Increase precision whenever the displayed inputs would conceal a failed comparison, including either endpoint of a treatment bound.

**Related.** [X182-F7][182b], [X182-F5][182a] and [EFA-044][044]. The latter concerns `estimators/dose_response.py`, which these reasons do not use.

[173]: ../library-audit-2026-12-06/findings/X173-F1.md
[176a]: ../library-audit-2026-12-06/findings/X176-F1.md
[176b]: ../library-audit-2026-12-06/findings/X176-F3.md
[178a]: ../library-audit-2026-12-06/findings/X178-F1.md
[178b]: ../library-audit-2026-12-06/findings/X178-F3.md
[182a]: ../library-audit-2026-12-06/findings/X182-F5.md
[182b]: ../library-audit-2026-12-06/findings/X182-F7.md
[182c]: ../library-audit-2026-12-06/findings/X182-F10.md
[182d]: ../library-audit-2026-12-06/findings/X182-F13.md
[182e]: ../library-audit-2026-12-06/findings/X182-F18.md
[044]: ../external-follow-up-audit-findings.md#efa-044-rounding-makes-a-dose-support-floor-appear-smaller-than-itself
