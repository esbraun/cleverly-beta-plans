# D public support limits

Provisional adjudication for the coordinator. [Release record](runs/wave-support-limits.txt) at library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, plans `cb41947c335fc311348d5b2fd6b2b15d1fa0ce4d`. [Brief](briefs/D-limits.md), [independent source challenge](reviews/D-limits-challenge.md), [study and historical comparisons](D-residual-results.md#six-rows-retain-earlier-measurements).

**The six disputed rows propagate earlier readings on all 18 returned estimates.** Twelve have supported influence-curve inference, two support the point only and four are experimental. The four other estimates are the D13 control. The subject results below are archived measurements. No Monte Carlo study or local rerun was performed in this review.

## Shared reproduction and all seven responses

From the audit root the released command was `bash briefs/short.sh support-limits "$REV"`, with REV set to the plans revision above. [The dispatcher](briefs/short.sh#L242-L246) ran `python -u -B -I probes/D/limits.py "$root"` under timeout with the pinned checkout as root. [Status](runs/evidence/limits.status) and [timing](runs/evidence/limits.time) report exit 0, 17.22 s and 282,956 KiB maximum RSS. Stderr was empty. The [JSON records](runs/evidence/limits.jsonl) contain captured warnings. A single row match would set the probe's phase to matched. I inspected the full arrays against the [seven calls](probes/D/limits.py), including the estimate names, row, reason, label, evidence, limits and inference fields. No estimate was absent, duplicated, unexpected or assigned elsewhere. No call recorded an exception.

The [fixture](probes/D/limits.py#L14-L68) used n=2,000 and seed 1, binary outcomes and estimator random state 0. It varied treatment arity, baseline strata, missingness, reduced regression or C-TMLE strategy. This excerpt uses the probe's helpers.

~~~python
data = frame(2000, seed=1, arms=3, delta=True, known=True)
r = dr(3, mar=True).fit(data, outcome="Y", treatment="A", covariates=["W1","W2"],
                         delta="Delta", treatment_probabilities={0.0:"p0",1.0:"p1",2.0:"p2"}).single()
for name, e in r.estimates.items():
    print(name, e.support.row, e.support.label, e.support.evidence, e.support.limits,
          e.inference, e.supplies_inference)
~~~

For clarity, **contrasts** below means the ordered pair `ate[1.0 vs 0.0]`, `ate[2.0 vs 0.0]`. **Means** means `ey[0.0]`, `ey[1.0]`, `ey[2.0]`. **Stratified** means `ate`, `ate[V=0]`, `ate[V=1]`, `ate[V=2]`. The label, evidence and limits in each line apply to every named estimate in that line. Counts include the qualitative notes.

| Line and exact matched key | Estimates in order | Label and evidence | Limits and inference |
|---|---|---|---|
| [1 D01](runs/evidence/limits.jsonl#L1) | `ate` | supported, `canonical-drtmle` | 6 limits, 3 earlier readings. Influence curve supplied. |
| [2 D02](runs/evidence/limits.jsonl#L2) | Contrasts then means | supported, `canonical-multi-arm-drtmle` | 7 limits, 3 earlier readings. Influence curve supplied. |
| [3 D03](runs/evidence/limits.jsonl#L3) | Stratified | experimental, empty evidence array | 10 limits including the earlier treated-mean and five obsolete property readings. Influence curve supplied. |
| [4 D09](runs/evidence/limits.jsonl#L4) | Contrasts then means | supported, `multi-arm-mar-drtmle` | 2 limits, the old failure statement and its numbers. Influence curve supplied. |
| [5 C02.greedy](runs/evidence/limits.jsonl#L5) | Contrasts | supported points, `canonical-multi-arm-ctmle-selector` | 2 limits, explicit withholding plus old rung. `working_mechanism_plugin`, supplied false. |
| [6 C10.in_sample](runs/evidence/limits.jsonl#L6) | `ate` | supported, `ctmle-derivative` | 1 limit from the earlier declared pair. Influence curve supplied. |
| [7 D13](runs/evidence/limits.jsonl#L7) | Stratified | supported, `stratified-drtmle-foldwise` and `drtmle-foldwise` | 2 limits, correct 0.9106 treated-mean SE ratio and marginal ladder. Influence curve supplied. |

All supported `influence_curve` results cite their own row and the learner rate condition. The two C02 reasons cite only the covered configuration. All four D03 reasons report the largest score at 69.5 times its threshold and warn that the interval may be wrong. That fit used pooled reduction. D13 omitted the override on the same data with the same learners. Only C10 recorded warnings, a `Pandas4Warning` for `float_precision` when reading the declared penalty pair and a `UserWarning` about the derivative strategy's L1 fits taking precedence over the treatment learner. The latter mentions the `lambdas=None` option generically. This call passed `derivative.declared_pair()`.

The fits test public metadata only. They do not replay the study laws, validate interval coverage, establish labeling at other settings, or show what a summary renders. A row note may discuss a different measured target from the estimate carrying it. In particular neither the D03 nor D13 call requested the treated mean.

## Findings

### D-023: Pooled DR-TMLE limits quote superseded uncertainty measurements for cells that still fail

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** DR-TMLE with pooled reduced regressions, D01, D02 and D03
- **Location:** [`src/cleverly/_support_rows.py:2923–2947`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2923-L2947), for example “coverage 0.8864 to 0.9385”. The same figures appear in `tests/studies/evidence/support_dispositions.py:271–319,432–499`.

**What is wrong.** Eleven live property decisions use earlier readings. The decision to retain a limitation stands, but some numbers and even the reason for missing calibration have changed.

**Why it is wrong.** [The register](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2889-L2892) calls these the measured numbers of red cells. [The output guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L228-L240) directs users to the attached limits. [The decision test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_support_dispositions.py#L420-L468) requires agreement of text with the row. The same obsolete value in both places satisfies that check.

**Reproduction.** Use lines 1–3 of the shared probe, in particular `inspect_fit("D01", dr)`. Compare the returned limits with the same subject cell before and after regeneration. In the pinned library checkout,

~~~bash
git show eaa39cf35a^:tests/canonical/drtmle/properties.csv | sed -n '11p;16,17p'
git show HEAD:tests/canonical/drtmle/properties.csv | sed -n '11p;16,17p'
~~~

| Canonical property lines and regeneration | Observed attached values, also in regeneration parent | Expected current values |
|---|---|---|
| [D01 lines 11, 16, 17](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle/properties.csv#L11-L17), `eaa39cf35a` | Treatment-correct rung coverage bounds 0.8864–0.9385. Outcome-only and treatment-only correct SE ratios 0.9888, 0.9671. | 0.8921–0.9428 and 0.9901, 0.9730. Rung coverage still misses the lower floor and both bias checks still fail. |
| [D02 lines 17, 20, 22](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/multi_arm_drtmle/properties.csv#L17-L22), `212cd1ea33` | Treatment-correct ratio 0.9998. Calibration coverage 0.9300–0.9597 and ratio 0.9258–1.0123. n=500 ratio 0.9888. | 1.0022, 0.9321–0.9614, 0.9281–1.0148 and 1.0021. The separate n=4,000 outcome-correct bounds 0.8988–0.9542 and bias 0.000900 still match line 6. |
| [D03 lines 5, 9, 13, 17, 27](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_stratified/properties.csv#L5-L27), `150060010d` | Treatment-correct SE ratios for marginal and V=0, 1, 2 ATE are 0.9902, 0.9505, 0.9364, 1.0627. V=2 calibration coverage 0.9069–0.9380, ratio 0.9294–1.0112 and reported efficiency 1.0296–1.0653. | 0.9963, 0.9630, 0.9504, 1.0977. Calibration now gives 0.9372–0.9626, 0.9592–1.0438 and 1.0626–1.0999. Empirical efficiency still reaches 1.1237 above 1.10. The SE-ratio interval now clears 0.93. |

D02's property target is medium vs high. D03's independent paired V=2 ATE warning remains current and underpowered. The D03 fit was experimental and retained the limits through [the matched experimental path](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support.py#L3495-L3511).

**Impact.** Users get the wrong size of the misses and may diagnose a small-stratum SE-ratio failure that no longer occurs. This does not overturn those property verdicts.

**Suggested fix.** Derive current figures from each versioned positive cell and verify the displayed values against it as well as checking agreement between strings.

**Related.** [X151-F5](../library-audit-2026-12-06/findings/X151-F5.md) addresses sparse-arm coverage. The newer readings followed the X151 F1+F5 regenerations. EFA-052 covers a different mapping to D10. D-024 below deals only with decisions removed entirely.

---

### D-024: Four support rows retain warnings for cells that now pass

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** D03, D09, C02.greedy and C10.in_sample
- **Location:** [`src/cleverly/_support_rows.py:2219`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2219) says “The F4 calibration-draw cell is red.” See also lines 2123, 2919–2922, 2937 and 2949–2954.

**What is wrong.** These rows still carry quantitative limits after the exact decisions that justified them were removed. Two also assert a failed result or failure count that no longer holds.

**Why it is wrong.** Commit `fbfb6c158d` removed the four obsolete decisions from `tests/studies/evidence/support_dispositions.py`. The [row builder](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L3457-L3464) still appends `*MEASURED_LIMITS.get(row.id, ())`. The [test](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/unit/test_support_dispositions.py#L420-L468) checks all live decisions for missing text but has no reverse comparison of each red-cell note with a live decision. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L236-L240) tells users these limits describe the study.

**Reproduction.** Use lines 3–6 of the shared probe. The D09 excerpt returns the quoted red-cell message on both contrasts and all three means. At the pin inspect the decisions and the D09 change with

~~~bash
git show fbfb6c158d -- tests/studies/evidence/support_dispositions.py
git show 46be711f33^:tests/canonical/drtmle_mar_multi_arm/properties.csv | sed -n '12p'
git show HEAD:tests/canonical/drtmle_mar_multi_arm/properties.csv | sed -n '12p'
~~~

| Matched key and archived cell | Observed note | Expected interpretation |
|---|---|---|
| D03, [treated mean in V=2](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_stratified/summary.csv#L10-L19), `150060010d` | Two red truth cells, coverage 0.9000, SE ratio 0.9388 | Python passes at 0.9400 and 0.9692. R still fails at 0.8925 and 0.9205. Only one of 18 truth tests fails. The experimental fit reason concerns its own score equations. |
| D09, [low vs high MAR calibration](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/drtmle_mar_multi_arm/properties.csv#L12), `46be711f33` | Failure with coverage 0.9287–0.9537, ratio 0.9294–1.0000 and reported efficiency 0.9980–1.0008 | Pass at 0.9305–0.9552, 0.9334–1.0043 and 1.0023–1.0051. Empirical efficiency 0.9994–1.0751 is unchanged. The [selected contrast](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/multi_arm_mar_drtmle_properties.py#L95-L97) does not measure every returned target. |
| C02.greedy, [n=500 rung](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/multi_arm_ctmle_selector/properties.csv#L7), `87d158a13e` | Coverage bounds 0.8965–0.9627, plus the appropriate withholding notice | Pass at 0.9118–0.9720. This is the [five-fold discrete selector](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/multi_arm_ctmle_selector_properties.py#L93-L110). It should not be presented as a current measurement of the in-sample greedy fit. Preserve point-only status. |
| C10.in_sample, [declared penalty pair](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/ctmle_derivative/summary.csv#L3-L6), `d04a8f6ef9` | Coverage 0.9263 and ratio 0.9318, the earlier Python reading of 741/800 | Python passes at 743/800 and 0.9365. R covers 742/800 with ratio 0.9318. The [method page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/ctmle-derivative.md#L65-L84) correctly dates the earlier result and says the support note prints the row's numbers. |

**Impact.** These limits tell users of current fits that passing cases remain problematic. The evidence demonstrates propagation through `estimate.support.limits`. It does not warrant expanding the supported envelope, reinstating withheld intervals or overriding a score warning.

**Suggested fix.** Remove retired numerical and qualitative claims together, preserve any explicitly dated history separately and require a current decision for each attached measured-failure entry.

**Related.** EFA-028, EFA-029, EFA-052 and EFA-060 concern different row or target assignments. C02's stale figure and inappropriate selector association involve the same retired entry and are counted once here. The five still-failing D03 properties belong to D-023 alone.

---

### D-025: Five method pages give earlier readings as current results

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Method evidence for pooled, stratified and randomized DR-TMLE and selector C-TMLE
- **Location:** `docs/technical-reference/method-evidence/`, pages and headings below. For example, [the randomized missing-outcome page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md#L98-L99) says “One positive cell is red.”

**What is wrong.** The explanatory paragraphs disagree with the measured tables, sometimes reversing a pass. The passages describe the registered cells in the present tense. Historical comparisons are useful when they identify the earlier run.

**Why it is wrong.** [The evidence writer](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/document.py#L1716-L1748) updates generated blocks and measured values. The contradictory text sits outside those blocks. The subject results below agree with the pinned canonical files. The old measurements are reproducible in the parent revisions listed in [the source review](D-residual-results.md#six-rows-retain-earlier-measurements).

**Reproduction.** From the library root at the pin, compare the named headings and the corresponding CSV lines. For example,

~~~bash
git show HEAD:docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md | sed -n '78p;98,99p'
git show HEAD:tests/canonical/drtmle_mar_multi_arm/properties.csv | sed -n '1p;12p'
~~~

| Page and heading | Observed narrative | Expected from the current table |
|---|---|---|
| [Canonical DR-TMLE, What a red double-robustness cell means here](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-dr-tmle.md#L341-L345) | 0.9150 coverage at n=1,500 and lower end 0.8864 | [Line 155](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/canonical-dr-tmle.md#L155) and `drtmle/properties.csv` line 11 give 0.9200 and 0.8921. The 800-draw verdict still fails. The later 6,000-draw diagnostic is separate. |
| [Multi-arm DR-TMLE, Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/multi-arm-dr-tmle.md#L198-L203) | Calibration SE-ratio lower end 0.9258. Three misses described as smaller than the last printed digit. | [Lines 67, 81, 83](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/multi-arm-dr-tmle.md#L67-L83) give 0.9281 against 0.93 and coverage bounds 0.8988 and 0.8965 against 0.90. All three gaps exceed 0.0001. |
| [Stratified DR-TMLE, Repeated-sampling properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle.md#L107-L134) | Seven reds including two treated-mean truth failures at V=2 and a V=2 ATE SE-ratio miss. | [Lines 50–51](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle.md#L50-L51) and [102](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle.md#L102) give one R truth failure, four robustness failures and one calibration failure on empirical efficiency. Python covers 0.9400. The separate paired ATE remains underpowered. |
| [Randomized multi-arm missing-outcome DR-TMLE, Repeated-sampling properties](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md#L98-L105) | Low vs high calibration fails at 0.9294. | [Line 78](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/randomized-multi-arm-missing-outcome-dr-tmle.md#L78) gives lower endpoint 0.9334 and a pass on 2,400 draws. |
| [Selector-based multi-arm C-TMLE, Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/selector-based-multi-arm-c-tmle.md#L151-L163) | Both the n=500 rung and the null-size check are red. | [Lines 69 and 77](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/selector-based-multi-arm-c-tmle.md#L69-L77) give lower coverage bound 0.9118 and rejection rate 0.0575 respectively. Both pass on 400 draws each. Calibration and selector-necessity failures remain. |

The [derivative page, Accuracy against known truth](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/ctmle-derivative.md#L65-L84) explicitly separates earlier MOVER performance from the later 743/800 result. Its history is correct. The problem there is the current limit returned by the package, covered separately. The RM18 fresh-draw diagnostics likewise answer their own declared questions. No new Monte Carlo estimates enter these comparisons.

**Impact.** A reader using the interpretation to decide whether a check failed gets different answers depending on the section, including the wrong implementation or failing criterion.

**Suggested fix.** Reference the keyed current verdict and measured values in each interpretation, label any earlier version explicitly and test the statements when regenerating the studies.

**Related.** [EFA-053](../external-follow-up-audit-findings.md#efa-053-the-dr-tmle-results-table-disagrees-with-the-measurements-it-cites) concerns the separate one-inconsistent-nuisance study. EFA-058 concerns case-control sampling. Correcting the attached support metadata would leave these paragraphs unchanged.

---

### D-026: The foldwise DR-TMLE guide points to a retired pilot note on the pooled row

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Stratified DR-TMLE, pooled and foldwise reduced regressions
- **Location:** [`docs/technical-reference/method-evidence/dr-tmle-foldwise.md`, Limitations, line 267](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/dr-tmle-foldwise.md#L267) says “Support row `D03` states this limit”. [`tests/studies/drtmle_foldwise_properties.py:69–73`](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/drtmle_foldwise_properties.py#L69-L73) repeats the pointer.

**What is wrong.** The reference promises to locate the 200-draw sizing pilot on D03. That row now cites the subsequent study. Neither current row prints the pilot.

**Why it is wrong.** [The pilot constants](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/drtmle_foldwise_properties.py#L330-L339) give marginal and V=1 foldwise biases 0.2905 and 0.3035 SD at n=2,000. Commit `05417fd71d` explicitly replaced this D03 line with the registered study reading. [D03](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2114-L2129) covers pooled reduction and discusses the later default. [D13](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/_support_rows.py#L2299-L2324) covers the foldwise default with its own registered ladder.

**Reproduction.** Compare responses 3 and 7 in the shared probe and inspect the change with

~~~bash
git show 05417fd71d -- src/cleverly/_support_rows.py
~~~

**Observed and expected.** Both notes discuss the later 0.40, 0.27 and 0.20 SD marginal readings. The expected destination for the pilot is `STRATIFIED_TC_PILOT`. For current evidence the [stratified foldwise page](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/stratified-dr-tmle-foldwise.md#L3-L13) identifies D13. Simply substituting D13 would still misidentify the pilot.

**Impact.** Readers tracing the sizing decision can mistake the subsequent registered results for the earlier pilot or look under the wrong reduction.

**Suggested fix.** Point directly to the pilot constants and identify D13 separately for the default's registered study.

**Related.** The old pointer predates the X151 regeneration. The pilot and the present D03/D13 routing agree with their own sources.
