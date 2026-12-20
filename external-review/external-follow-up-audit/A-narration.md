# Workstream A · Published output, settings and returns

20 December 2026 · Codex GPT-6 · library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e` · PyPI 0.2.11 · [original environments](A.md). Read-only comparison of the archived transcripts and pinned code. No local estimator, test or data processing run. Source paths below refer to that library pin. [A-1's continuation](A-continuation.md) predates the [later coverage inventory](../external-follow-up-audit-findings.md#coverage).

## Paired readings

Both [source](runs/A/source.jsonl) and [wheel](runs/A/wheel.jsonl) identify the import root at line 2. Use line 5 for README and line 9 for quickstart. Q1–Q7 below are one-based entries in the latter's `outputs`. Each installation used Python 3.13.18 on Windows and one numerical thread. [pages.py](probes/A/pages.py) lines 70–74 compare notebook text only and save at most 6,000 characters per block for these two pages. README stops midway through the E-value sentence. Q5 contains the full assessment. No conclusion about another Markdown page's printed text follows from its empty `moves`.

| Published location | Both archived installations | Reading |
| --- | --- | --- |
| README.md:61–122, docs/getting-started/quickstart.md:62–70,89–124 | Line 5 and Q1 give 2,000 rows, three conditions marked no and overlap partly. Both list tmle, adaptive_iptw, collaborative_tmle, drtmle and riesz_tmle. The note names q_bounds or cross_fit=False for the first, third and fourth. | Matches counts, roles and the warning. See A-102 below for where the warning appears. |
| Quickstart:126–143 | Q2 prints raw 1.62 and truth 1.50 on the million-row comparison. | Printed difference .12, or 8% of 1.50. This is one seeded draw. |
| README:102–116, quickstart:5–6,159–201,265,278–280, docs/user-guide/reading-output.md:109–128 | Line 5 and Q3 show treated share .506, no out-of-fold predictions, limits [.01471, .9853], SE .046 and p < .0001. Q4 gives ate 1.512865 [1.422224, 1.603532], supported. Line 5 gives the tuple (1.4222240022413184, 1.6035318140544506). | Printed 1.513 and 1.42–1.60 match their precision. Upper endpoint 1.604 vs 1.603 remains EFA-013. Side lengths differ by about .000026, consistent with <.0001. The status is a display observation only. EFA-001 and EFA-054 limit its interpretation. |
| Quickstart:203–234,253–257,272–273 | Q5 shows no attention, equations solved passed, 0.0% capped, equal-strength robustness .514, E-values 3.52 and 3.34. | Matches printed values. EFA-004 covers the unequal-strength error. Also see docs/user-guide/assessment.md:130–135 and sensitivity.md:99–103 versus the trade-off explanation at sensitivity.md:206–216. The printed pass is for the numerical equation, not validation of either learner. |
| Quickstart:240–251,272–273 | Q6 shows 1.513 with and 1.775 without discharge_risk, proxy strengths .870 and .020, shift .276, range [1.237, 1.788] and one-sided limits [1.160, 1.865]. | The last two pairs serve different purposes. The printed proxy is consistent with (1.919−1.026)/1.026 using rounded inputs. The observed fraction of the reduced residual variance removed is about .465. Keep EFA-005's distinction. The three-decimal display alone cannot certify how the unrounded 1.775 rounds to hundredths. |
| Quickstart:310–336 | Q7 shows PlannedFits(fits=20, candidate fits=360, exact) then 10 folds and .217 [.173, .260]. | About 22 percentage points matches. Only the omitted-learner plan is printed here. The explicit-learner comparison of 20 vs 360 candidates is a separate [catalog record](runs/A/catalog.txt) lines 28–29. |

### Recorded boundary

The [signature scan](reviews/signatures.md) establishes import and direct-call binding. [catalog.py](probes/A/catalog.py) checks five ordinary setting groups on source ([lines 31–35](runs/A/catalog.txt)). Its check for a missing setting compares keys, and it does not inspect the method-specific table. The method guide [source](runs/A-1/source/13.json) and [wheel](runs/A-1/wheel/13.json) lines 35–62 each list 15 blocks, three missing optional torch errors and no retained text. The later [source](runs/evidence/optional-source.jsonl) and [wheel](runs/evidence/optional-wheel.jsonl) supplements separately address those optional blocks. This review does not treat setup fixtures as executed quickstart data.

- Instance calls in Q1–Q5 exercise assignment, explicit summary, estimate, subscript, ci indexing, frame slicing and assess. Compare `src/cleverly/study.py:7293–7294,8678–8700,8851–8865,9263–9282`, `estimators/base.py:808,1361,1497–1506,2019` and `inference/influence.py:2552–2568` under the same package. Concrete Python types were not printed in those transcripts.
- Against `docs/user-guide/settings.md:173–264`, the 37 method option defaults in the seven tables agree on source with `src/cleverly/methods.py:2382–2395,2556–2564,2703–2704,2912–2915,2156–2157,3663,3746–3750`. Lines 270–278 of the guide agree with trial folds 5 and three baseline constructors disabled for cross-fitting (methods.py:2911,3483), plus hazard, simultaneous=False and DR max_iter=200 on the longitudinal branches (2438–2441,2481,2599–2605). Constructor inspection is separate from checking all dispatch paths. Exact-time override values in lines 279–281 remain outside this check.
- `docs/user-guide/methods-learners.md:73–79,113–126,215–242` distinguish withheld greedy and estimated-mechanism adaptive intervals from the derivative strategy. See `estimators/_method_summary.py:656–677` for the ordered pair table, `inference/influence.py:2518–2538,2552–2602` for typed refusal vs retained diagnostic fields and `estimators/base.py:1497–1506` for the export schema. [Earlier C results](C-auxiliary-results.md) cover a different direct, in-sample adaptive fit. They cannot show how default cross-fitted study dispatch prints.
- Quickstart:268 quotes **94.81% for a symmetric normal interval**. The linked `docs/technical-reference/method-evidence/canonical-point-treatment-tmle.md:27–29,58,132–133` gives .9494 on the bounded continuous ATE. `tests/canonical/tmle3/performance-tests.csv:13` gives .949375 or 1,519/1,600. The stored endpoint indicator (`tests/studies/point_study_helpers.py:158–177`) may differ from a symmetric reconstruction. A 1,517/1,600 symmetric count would reconcile the prose. Do not infer an error from the table alone, or use the binary ey1 or par cells that also round to .9481. No inference or new study is needed for the recount.

## Findings

### A-101: The introductory assessment omits a deferred learner check

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Assessment walkthrough
- **Location:** [Run every check at once](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/assessment.md#L32-L41), `docs/user-guide/assessment.md:32–39,70–98,120–124,181–182`, `src/cleverly/assessment.py:1268–1320,3537–3540`.

**What is wrong.** The documented quickstart report says “Not run: 8” and its next steps omit the learner check. Both real headers give nine.

**Why it is wrong.** The point learner capability has `requires_arguments=("checks",)`. This argument is missing even with the slower flags at lines 159–169. The latter text's count of three skipped rows is therefore also suspect. Its full report was not retained, so only the default discrepancy is counted here.

**Reproduction.** Read Q5 without a refit from the audit directory with `python -B -` and the following input.

```python
import json, pathlib
for install in ("source", "wheel"):
    line = pathlib.Path(f"runs/A/{install}.jsonl").read_text().splitlines()[8]
    report = json.loads(line)["outputs"][4]
    print([s for s in report.splitlines() if "Not run:" in s or s.startswith("learners ")])
```

Both saved reports say 8 run, 9 skipped, and “learners … needs an explicit checks argument”. A second witness is the additional suggested call to `result.diagnostics.learners()` with checks. No change to the zero attention count.

**Impact.** A reader using the example as a checklist can miss a discretionary set of learner checks. The live summary correctly prompts the reader.

**Suggested fix.** Refresh the two reports and their count descriptions, naming the explicit learner choice.

**Related.** None. EFA-006 concerns latency.

---

### A-102: The reading guide places the settings indicator in the wrong table

- **Severity:** S4
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** Identified question
- **Location:** [The causal question](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/reading-output.md#L72-L90), `src/cleverly/study.py:7293–7294,8702–8708`, `src/cleverly/_summary/_setup.py:687–706,865–870,890–905,973–983`.

**What is wrong.** The page says identifying a question prints a summary and describes a “yes, see note” entry. Assignment returns the effect. Its summary lists the fitting method names and the note without the fits column.

**Why it is wrong.** For a nonempty set of fitting methods the summary calls `methods_table(fitting or records, fits=not fitting)`. Full detail adds sections and keeps the same choice. The separate availability report requests the fits column. See `_summary/vocabulary.py:2857`.

**Reproduction.** Use Q1 from the paired records above, replacing `["outputs"][4]` with `["outputs"][0]` and printing that string. The methods table has “method” and “name” only. Note 3 supplies the needed options. Quickstart:116–117 explicitly calls `print(effect.summary())`.

**Impact.** A reader looking for the indicator can miss where to find the actual condition. The condition itself is present.

**Suggested fix.** Show the explicit print and point readers to `effect.available_methods().summary()` for the fits column.

**Related.** X150-F7. The earlier missing note is fixed.

---

### A-103: The methods overview gives the wrong default for pooled trials

- **Severity:** S4
- **Confidence:** confirmed by source
- **Lens:** seam
- **Area:** DOCS
- **Component:** Estimation dispatch
- **Location:** [Methods, learners, and cross-fitting](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/methods-learners.md#L3-L5), lines 3–4 and 326–335, `docs/user-guide/trial-with-external-data.md:83–84`, `src/cleverly/study.py:7345–7347,8804–8806,8974–8976,9170–9182`.

**What is wrong.** The guide calls `"tmle"` the “default for every design”. The guide's trial section correctly identifies `"atmle"` as the only method for that design.

**Why it is wrong.** Omission resolves through `"atmle" if self.functional.axis == "trial" else "tmle"`. Passing the advertised default explicitly changes a valid request into a refusal.

**Reproduction.** Source derivation above. The [draft](probes/A/narration.py) compares the following calls on one newly identified trial effect. No paired result claimed yet.

```python
for kw in ({}, {"method": "atmle"}, {"method": "tmle"}):
    print(effect.planned_fits(random_state=72113031, **kw))
```

**Impact.** A user spelling out the advertised default gets stopped. The trial-specific page supplies the right advice.

**Suggested fix.** Qualify the opening sentence with the pooled trial exception.

**Related.** None. EFA-015 concerns enrollment.

---

## Pending selective checks

1. **Likely S3, generic targeting in Riesz.** [Settings](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/settings.md#L7-L24) lines 3–24 and 168–171, plus methods-learners.md:11–13,24,355–366 promise interchangeable groups and keywords. The settings table omits representer and the distinct RieszTargeting. `src/cleverly/methods.py:956–970,3958–3963,4070–4084,4119–4172` show the difference. On an ordinary binary ATE, `effect.planned_fits(method=RieszTMLEMethod(targeting=Targeting(max_iter=23)))` appears to reach `method.targeting.submodel` in `riesz/adapters.py:474` through `study.py:8937,8978–8981` without a type guard. Expect raw AttributeError. Compare native group and flat keyword controls before promoting. Recommend documenting the exception and rejecting the wrong class by name. Distinct from X147-F7's alpha naming and EFA-007's evidence status.
2. **X148-F1 incomplete, S4 return annotation drift.** At `src/cleverly/study.py:7320–7338,7359–7365` the direct study route includes ContinuousSurvivalResult and delegates. The identified-effect overload and implementation omit this class at 8780–8799, though 8859–8860 and 9513–9524 return it. The Returns text at 8810–8815 also drops MediationResult despite 8857–8858. Compare `docs/api/results-assessment.md:53–66`. Align the delegated annotations and docstrings. No claim that the result lacks a promised operation. Keep the earlier ID visible.
3. **Residuals.** The arm ESS, uncapped exact count, score SD, and raw benchmark last digit at quickstart:219–220,247,267,280 cannot be reconstructed solely from this transcript. Other methods' unretained Markdown text, the full assessment's skip count, exact-time overrides, and rich notebook layout remain unverified. The separately assigned capabilities matrix and Twins are outside this pass.

[Selective brief](briefs/A-narration.md) and [probe](probes/A/narration.py) are drafts for review, with no deployment or measured results. The source-only recount requires pinned inputs. Fresh dual-install checks are warranted for the Riesz exception, method-specific dispatch, withheld vs ordinary fields, actual return classes and derivative printed counts. They use new data, so they cannot retrospectively certify unretained numeric output. No A-1 page, quickstart sample or registered study should be repeated for this work.
