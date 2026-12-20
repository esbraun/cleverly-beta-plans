# External follow-up audit findings

- Auditor: OpenAI Codex (GPT-6), B3
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in B3 (wheel walkthrough belongs to A)
- Machine: shared Windows 11 build 26300, 10 physical / 16 logical cores, 31.7 GiB RAM. Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, SciPy 1.18.1, Matplotlib 3.11.2. BLAS, OMP, MKL and n_jobs set to one.
- Time spent: about 0.25 hours for this continuation. Workstreams run: B3 only.

## Summary

The two guide links for external controls give conflicting accounts of the trial studies. The lead recorded that discrepancy as [B3-201](B3.md#b3-201-the-trial-guide-links-to-conflicting-accounts-of-selective-enrollment) (EFA-015). The additional checks below identify which run supplies the numbers and which control values need updating. A separate discrepancy affects an analyst trying to reproduce the selective-enrollment analysis. The evidence page and manifest describe a different outcome ensemble from the one the study constructed. This comparison establishes what the study configured, without estimating how much a different learner would change coverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| B3-101 | S3 | confirmed | seam | STUDY | The selective-enrollment record names the wrong outcome weighting method |

## Confidence scorecard

| family or tool | high-stakes ready? | validity | seams | scale envelope reached? | decisive findings |
| --- | --- | --- | --- | --- | --- |
| Adaptive trial TMLE | with stated caveats | Experimental projection, no independent coverage claim | The published recipe does not reproduce the recorded configuration | Outside this continuation | B3-001, B3-201, B3-101 |

## Findings

### B3-101: The selective-enrollment record names the wrong outcome weighting method

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** STUDY
- **Component:** Adaptive TMLE, S6 flexible outcome regression in both forms
- **Location:** [What was tested](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-selective.md#L26), “the outcome uses NNLS”. `tests/studies/adaptive_tmle_selective.py:101–106` and `tests/canonical/adaptive_tmle_selective/manifest.json:40` both say “NNLS for the outcome”. The constructor in `tests/studies/_atmle_laws.py:801–806` reads `SuperLearner(library("regression"), task="regression", random_state=seed)`.

**What is wrong.** The estimator used the automatic regression setting. It selects constrained least squares (`cc_ls`), which enforces the sum of the weights during fitting. The advertised `nnls` fits nonnegative weights first and rescales them afterward. The library distinguishes them explicitly at `src/cleverly/learners/super_learner.py:22–36,289,604–620`.

**Why it is wrong.** The [fixture replay note](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/adaptive_tmle_selective/README.md#L30-L39) anticipates this objection and says the committed run predates the change in default. That explanation no longer fits the available artifacts. The [run log](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/adaptive_tmle_selective/run.log#L1-L4) and manifest lines 9, 94–98 identify a clean rerun at `65a9ed7fe5c720d8af54b15e8d00fc79b4af69de`. The study modules there match the recorded hashes. Both cells use `learners="flexible"` (selective study lines 52–53, 130). The driver passes those learners through `tests/studies/adaptive_tmle_trial.py:261–263,283–297` and `tests/studies/_atmle_laws.py:121,364–387,801–806,906` for a Gaussian outcome. The [rerun’s own constructor](https://github.com/esbraun/cleverly-tmle/blob/65a9ed7fe5c720d8af54b15e8d00fc79b4af69de/tests/studies/_atmle_laws.py#L801-L806) omits the meta-learner option. The [rerun’s combiner](https://github.com/esbraun/cleverly-tmle/blob/65a9ed7fe5c720d8af54b15e8d00fc79b4af69de/src/cleverly/learners/super_learner.py#L595-L611) already selects `cc_ls` for regression with the line-289 default.

**Reproduction.** From plans, run `python -B external-review/external-follow-up-audit/probes/B3/check_s6_weights_101.py ../efa-src` with the source repository history available. The short witness below runs from the pinned library root with the audit environment. It supplies a fixed prediction matrix to the actual study learner without fitting any study cell.

```python
import numpy as np
from tests.studies import _atmle_laws as laws
m = laws.flexible_learners(laws.selective_law(), seed=19)["outcome"]
z, y = np.eye(3), np.array([.8, .5, .2])
risk = np.mean((z - y[:, None])**2, axis=0)
for method in (m.meta_learner, "cc_ls", "nnls"):
    m.set_params(meta_learner=method)
    print(method, m._combine(z, y, np.ones(3), risk, m.task))
```

Observed automatic and explicit `cc_ls` weights of (0.633333, 0.333333, 0.033333). Expected the documented `nnls` weights, which the deliberate switch produced as (0.533333, 0.333333, 0.133333). This distinguishes the named solvers even though both yield weights summing to one.

**Impact.** An analyst following the [trial guide’s learner advice](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/trial-with-external-data.md#L94-L104) could assign S6's evidence to the wrong regression recipe. The result remains experimental. The check establishes a configuration mismatch only, with no claim of an erroneous numeric estimate or of any change in the bias exception.

**Suggested fix.** Correct the published recipe and replay note, preserve the historical manifest with a linked correction and check future manifest descriptions against the resolved learner settings.

**Related.** X148-F11 triggered the rerun for fold centering. Its finding concerned degrees of freedom. B3-201 concerns the study status and figures. Neither addresses the choice of outcome solver. X154-F2 and F3 concern the working-model lasso, a different optimization.

---

## Scale-envelope table

No new timing cells. Both checks read existing evidence and the second evaluates a three-row example.

## Support-label scope table

No new support row. The method retains `working_model_projection` under the experimental label, as described in `docs/technical-reference/adaptive-tmle.md:560–575`.

## Journey reports

### Additional evidence for B3-201 / EFA-015

Keep the existing ID. The original diagnostic finding remains B3-001 / EFA-008. The [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/trial-with-external-data.md#L13-L18) first sends readers to Study A. Its [Limitations](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-trial.md#L219) say S6 “has no result yet”. The same guide at lines 99–104 links to [the completed study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-selective.md#L51-L65). A careful reader should keep the projection caveat and distinguish the S6 bias exception from its coverage result. S6 evaluates a pooled target, with both external arms possible at `tests/studies/_atmle_laws.py:375–387`. Its results do not directly measure the journey's trial-only target with external controls alone.

Run `python -B external-review/external-follow-up-audit/probes/B3/check_trial_record_101.py ../efa-src` from plans. It reads Git objects at the audit pin, avoiding local newline conversions. Both studies’ performance, control and replication files match their respective manifests. From the library root the additional checks reduce to

```python
import csv, json, random
from pathlib import Path
random.seed(19)
for study in ("trial", "selective"):
    d = Path("tests/canonical/adaptive_tmle_" + study)
    print(json.loads((d / "manifest.json").read_text())["generated_with"]["subject"]["cleverly_commit"])
    with (d / "performance-tests.csv").open() as f:
        r = list(csv.DictReader(f))
    if study == "trial":
        x = sorted((float(t["coverage"]), t["scenario"]) for t in r if t["reported"] == "False")
        print(len(x), x[0], x[-1])
        with (d / "controls.csv").open() as f:
            print([(t["control"], t["value"]) for t in csv.DictReader(f) if t["statistic"] == "coverage"])
    else:
        print([(t["scenario"], t["coverage"], t["bias_ci_upper"], t["bias_margin"]) for t in r])
```

Both `run.log:3` and `manifest.json:9` under each study identify `65a9ed7f`. The [Study A introduction](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-trial.md#L16-L18) and [technical text](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/adaptive-tmle.md#L648-L656) still attribute the displayed numbers to `c6f9e51c`. The [fixture README title](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/adaptive_tmle_trial/README.md#L1) calls Study A “not yet run”. The [control summary](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/adaptive-tmle-trial.md#L85-L87) disagrees with [the actual rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/adaptive_tmle_trial/controls.csv#L6-L10) and its own measured values at lines 169–173.

| Study A comparison | Observed prose | Expected from current artifacts |
| --- | --- | --- |
| 16 gated scenarios, 2,800 replications each | 0.931–0.953 | 0.9325 (`a3_pi`) to 0.9550 (`a5`), performance-tests.csv lines 8 and 10 |
| K2 projection and effect | 0.948 and 0.0146 | 0.9536 and 0.0175 |
| K3 targeted and omitted update | 0.931 and 0.529 | 0.9325 and 0.5311 |
| K5 pooled fit against trial target | 0.0221 | 0.0225 |

Including the reporting-only binary stress row would instead give a minimum of 0.8836. It cannot explain the discrepancy. All 16 primary gates still pass. The [S6 rows](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/adaptive_tmle_selective/performance-tests.csv#L2-L3) show 2,400 replications per form and coverage 0.94375 (CV) and 0.94333 (pooled). Only CV exceeds the bias margin, with upper 99% endpoint 0.03657 versus 0.03557. [The named exception](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/studies/evidence/red_cells.py#L184-L201) identifies that row and the rerun's replication hash. Update the run attribution, linked README title and controls along with B3-201's two passages. Prefer one data source for each repeated figure.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X148-F11 | No numerical retest here. Lines 11–19 concern fold-centered degrees of freedom and regeneration of both studies. | Stale descriptions after regeneration, with no evidence here of a centering regression | B3-201 / EFA-015 and B3-101 |
| X154-F1 through F8 | Separate issues covering cost, threads, plots, classifier misuse, refusals and IPTW | No duplicate evidence-record finding | — |

The November deep-review brief at `external-review/codex-deep-review.md:237` already acknowledges the bias exception. A search of the earlier findings and triage found no report of these metadata and transcription discrepancies. The November scaling assessment at line 144 and December scaling review X141 address the working dictionary.

## Coverage

| workstream | covered in depth | skimmed | not covered (and why) |
| --- | --- | --- | --- |
| B3 continuation | Linked evidence, artifact provenance, trial controls and S6 learner configuration | Previous trial audit and known limits | No new study, additional estimator fits or reruns. The lead covered the live journey in B3.md. |

## Areas that look sound

The measured tables agree with the committed figures checked above. This is a deterministic comparison of published numbers, with no new Monte Carlo estimates or inference about statistical performance.

## Open questions

The size of any difference in S6 results under explicit NNLS remains unknown. Resolving the documentation discrepancy does not require a new study.
