# External follow-up audit findings

- Auditor: Codex (GPT-6), C auxiliary reporting checks
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this replay. The worker imported 0.2.11 from the pinned source.
- Machine: [Debian 12 x86_64](runs/wave-auxiliary.txt), eight vCPUs, 31 GiB reported, Python 3.13.18, NumPy 2.5.4, SciPy 1.18.1, pandas 3.1.1, scikit-learn 1.9.1, matplotlib 3.11.2, Agg backend and one thread per native library.
- Time spent: [seven seconds](runs/C/auxiliary.time) for the GCP probe, plus shared source review and adjudication.

## Summary

The [replay](runs/C/auxiliary.jsonl) confirms both predictions from the [source review](reviews/auxiliary.md). One figure attributes all three longitudinal reference estimators to TMLE. The adaptive IPTW adjustment report describes the one-step estimate using the model for the targeted form. The observed discrepancies concern method identification and interpretation. Neither comparison establishes an error in the numerical estimates or interval coverage.

| id | severity | confidence | lens | area | title |
| --- | --- | --- | --- | --- | --- |
| C-102 | S3 | confirmed | seam | PLOT | A forest plot labels three longitudinal reference estimators as TMLE |
| C-103 | S3 | confirmed | seam | RESULT | The adaptive IPTW adjustment summary assigns the final propensity to the one-step estimate |

The [brief](briefs/C-auxiliary.md) and [probe](probes/C/auxiliary.py) ran at plans revision
`fe5f6d034ebe9c42f833c966f98e786886b1ca2c`. Checkpoint `254b72fa06d` contains the
environment. Checkpoint `60c97ec343c` contains the eight JSON records, [status 0](runs/C/auxiliary.status),
[empty stderr](runs/C/auxiliary.stderr) and timing. Both captured Python warning lists are empty.
The summaries also have their own printed cautions, described below.

From `external-review/external-follow-up-audit/` with the pinned library installed, the command for both findings is
`python -u -B -I probes/C/auxiliary.py fe5f6d034ebe9c42f833c966f98e786886b1ca2c`.
The examples below trim that replay to its public calls. These are fixed-input comparisons. The 20 forward draws belong to the g-formula fit.

## Findings

### C-102: A forest plot labels three longitudinal reference estimators as TMLE

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** PLOT
- **Component:** `cleverly.plotting.forest` with several longitudinal results and default labels
- **Location:** `src/cleverly/plotting/_forest.py:79–82,110–115,327–331,553` and `src/cleverly/_summary/vocabulary.py:215–234` (`METHOD_SHORT_NAMES.get(fitted_method, METHOD_SHORT_NAMES["tmle"])`). Compare the longitudinal names at `src/cleverly/_summary/vocabulary.py:3359–3370` and their use in `src/cleverly/longitudinal/_summary.py:125–127,1353–1359`.

**What is wrong.** Comparing sequential g-computation, sequential IPW and the parametric g-formula yields nine labels reading “TMLE” across two panels. No TMLE was fitted. The three identical contrast labels conceal which method produced which effect.

**Why it is wrong.** The [forest docstring, lines 202–222](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/plotting/_forest.py#L202-L222) accepts longitudinal results and promises each method's short name for multiple items. The [longitudinal guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/longitudinal-estimators.md#L101-L109) explicitly recommends comparing the reference estimators with a targeted fit. The fit sets the correct identity at `src/cleverly/longitudinal/estimator.py:8128–8139,13089,13327,13610`. The plotting lookup omits these identities and substitutes TMLE.

**Reproduction.**

```python
import matplotlib.pyplot as plt
from cleverly.datasets import make_longitudinal
from cleverly.learners import GLM
from cleverly.longitudinal import SequentialGComputation, SequentialIPW, ParametricGFormula
from cleverly.plotting import forest

frame, _ = make_longitudinal(n=300, seed=0)
roles = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"],
             time_varying=[[], ["L2"]], censoring=["C1", "C2"])
base = dict(regimens={"always": 1, "never": 0}, reference="never", random_state=0)
fits = [model.fit(frame, **roles) for model in (
    SequentialGComputation(**base, outcome_learner=GLM()),
    SequentialIPW(**base, treatment_learner=GLM()),
    ParametricGFormula(**base, covariate_types={"L2": "normal"}, n_draws=20))]
print([fit.fitted_method for fit in fits])
for labels in (None, ["G", "I", "P"]):
    fig = forest(*fits, labels=labels)
    print([[t.get_text() for t in ax.get_yticklabels()] for ax in fig.axes])
    plt.close(fig)
```

[Records 2–5](runs/C/auxiliary.jsonl) give the summary names, estimates and y-axis tick text. The contrast is always minus never. Each fit contributes that contrast and two plan means.

| Fitted method | Contrast | Expected prefix from summary | Actual prefix on all three rows | Explicit label control |
| --- | ---: | --- | --- | --- |
| `gcomp` | 0.3161611184 | g-computation | TMLE | G |
| `ipw` | 0.3117333970 | IPW | TMLE | I |
| `parametric_gformula` | 0.3124426538 | parametric g-formula | TMLE | P |

All three contrast ticks were `TMLE: ate_regimen[always vs never]`. The six plan-mean ticks used the same false prefix. Changing only `labels=` restored the expected G, I and P on all nine rows. All nine source estimates carry `experimental` support and `influence_curve` inference.

**Impact.** A figure can present three distinct estimates as repeated results of a targeted method and obscure their different model assumptions. The source summaries retain their method names. Explicit labels work for the tested figure.

**Suggested fix.** Use the longitudinal summary's short names for longitudinal results and preserve an unknown method's identity when no short name exists.

**Related.** None with this cause. X180-F1–F7 cover other plotting defects. EFA-021 concerns the experimental band note on a dose plot.

---

### C-103: The adaptive IPTW adjustment summary assigns the final propensity to the one-step estimate

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** RESULT
- **Component:** `result.extra["adaptive_iptw"].summary(detail="full")` for `form="one_step"`
- **Location:** `src/cleverly/estimators/_method_summary.py:908–926,940–951` (“the adjusted estimate uses the treatment model after the last round”). Compare the main result at lines 873–876 and `src/cleverly/estimators/iptw.py:750–763,782–793,1997–2013,2122–2127`.

**What is wrong.** The weight-adjustment record says the one-step estimate uses the final treatment model. Its heading names the one-step form and its adjusted column selects the one-step values. Its Settings sentence describes the targeted form.

**Why it is wrong.** The [adaptive IPTW reference, steps 2 and 5](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/adaptive-iptw.md#L80-L96) distinguishes the initial-model correction from the weighted mean after targeting. The one-step branch explicitly selects `solved.mechanism_initial, solved.regression_initial`. Both forms are computed and stored, so the recorded rounds are legitimate. The unconditional sentence uses the wrong model to explain the selected number.

**Reproduction.**

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression, LinearRegression
from cleverly.estimators import AdaptiveIPTW

rng = np.random.default_rng(0)
w = rng.normal(size=600)
a = rng.binomial(1, 1/(1+np.exp(-.8*w)))
y = rng.binomial(1, 1/(1+np.exp(-(.5*a+.7*w))))
frame = pd.DataFrame(dict(W=w, A=a, Y=y))
for form in ("targeted", "one_step"):
    result = AdaptiveIPTW(form=form, treatment_learner=LogisticRegression(),
        reduced_outcome_learner=LinearRegression(), estimands=["ey1", "ey0", "ate"],
        cross_fit=False, simultaneous=False, random_state=0
    ).fit(frame, outcome="Y", treatment="A", covariates=["W"]).single()
    record = result.extra["adaptive_iptw"]
    print(form, [result[k].psi for k in ("ey0", "ey1", "ate")])
    print(record.one_step, record.targeted)
    print(result.summary(detail="full"), record.summary(detail="full"))
```

[Records 6–8](runs/C/auxiliary.jsonl) show seven rounds to tolerance in both fits. Both adjustment records contain identical pairs of candidate arm means. Each result selects its own pair at full precision. The values below are rounded for display.

| Form | Arm 0 | Arm 1 | ATE | Expected mechanism | Settings says |
| --- | ---: | ---: | ---: | --- | --- |
| targeted | 0.5418966816 | 0.5954831916 | 0.0535865100 | final | final |
| one_step | 0.5417568473 | 0.5954462169 | 0.0536893696 | initial | final |

The adjusted arm means round to 0.542 and 0.595 in both printed adjustment summaries. The unrounded records distinguish the two forms. The full main result correctly distinguishes a weighted mean at the adjusted model from a one-step correction. The targeted point estimates read `supported` and the one-step estimates read `experimental`. Both report `estimated_mechanism_plugin`, withhold confidence intervals and p-values, mark the plug-in spread as diagnostic and direct users to TMLE or DR-TMLE for inference.

**Impact.** A reader following the adjustment report would use the wrong propensity to reconstruct or describe the one-step estimate. The numerical selection and the interval warning agree with the declared form in this comparison.

**Suggested fix.** Select the Settings explanation by `fit.form`, naming the initial treatment model and reduced regression for one-step and the last tilted model for targeted.

**Related.** None with this cause. X154-F4 and X154-F8 concern fit counts and run time. X166-F2 concerns the methods named by g-formula configuration refusals.

---

## Coverage

The [prior source audit](reviews/auxiliary.md) and [consolidated findings](../external-follow-up-audit-findings.md) through EFA-061 were checked for overlap. Neither defect duplicates C-101, which concerns nested learner weight routing. No stable EFA IDs are assigned here.

This adjudication uses the saved worker output. No fits were rerun. It covers automatic and explicit text labels for these three longitudinal results and two forms of estimated-mechanism adaptive IPTW. It does not establish accuracy of plotted coordinates, interval calibration, behavior with known probabilities or the labels on other estimators.

## Areas that look sound

The broader concern that the main summaries imply equivalent TMLE inference was not borne out for these fits. The g-computation and IPW summaries state which models must be correct and discuss LTMLE and SDR. The parametric g-formula summary states its own model requirements and simulation uncertainty. Its [guide](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/user-guide/longitudinal-estimators.md#L422-L437) explains when to consider LTMLE. The adaptive IPTW result warns about the estimated mechanism on both forms, including the supported point estimates. Those cautions do not repair the figure labels or the adjustment record.
