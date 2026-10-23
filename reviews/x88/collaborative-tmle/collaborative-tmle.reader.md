# Reader's view of collaborative-tmle.ipynb

[cell title: text]

# Collaborative TMLE: when staffing strongly predicts who gets the offer

## At a glance

Would offering a navigation program to every eligible patient leaving hospital raise the share who
make a successful transition home? Nobody randomized the offer, and more patients got it
on days with more navigators on staff. The team cannot rule out that staffing also affects success,
so the analysis adjusts for it.

Both methods, versions of targeted maximum likelihood estimation (TMLE), combine a model of success
with a model of who got the offer, weighting each patient by how unlikely their option was. Staffing makes some offers nearly certain or nearly impossible, which gives standard TMLE a
few very large weights. Collaborative TMLE predicts the offer from the predicted chance of success
instead, so staffing barely moves its weights. It estimates that offering navigation to everyone
would raise the success rate by 0.148, about 15 percentage points, with a 95% confidence interval
of 0.093 to 0.204. Standard TMLE gives 0.163 (0.095 to 0.231), and the simple difference between
the groups, 0.183, overstates the effect. The data are simulated, and the true effect is 0.119.

The main caveat: collaborative TMLE needs its success model to be right, while standard TMLE needs
only one of its two models right to stay on target. Both answers are causal only if the recorded characteristics
capture everything that drove both the offer and success, which the data cannot check. A missed common cause as tied to success as patient readiness, and a little more to the
offer, could pull the low end of the standard estimate's worst-case range to zero.

[cell plan: text]

## The question

The program gives a patient a bedside plan and two navigator calls in the 30 days after discharge,
and success is a 30-day transition score of at least 0.7 of the maximum. The sponsor asks how much
the share of successful transitions would change if every eligible patient got the offer, compared
with no one. This is the average treatment effect (ATE), here a difference in success rates.

Three characteristics are recorded before the offer. Navigators offered more often to patients rated
ready to manage care at home (`baseline_readiness`), who also succeed more, so readiness is a
confounder: it affects both offer and outcome. The number of follow-up tasks (`coordination_need`)
affects success and how much the offer helps, but not the offer. More navigators on staff
(`navigator_staffing`) meant more offers, and low staffing can mean a rushed discharge, so a path
from staffing to success (dotted) cannot be ruled out.

```text
 baseline_readiness ──────────────────────┐
        │                                 │
        ▼                                 ▼
 transition_navigation ────────► transition_success ◄─── coordination_need
        ▲                                 ▲
        │                                 ┆
 navigator_staffing ┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┘
```

Adjusting for staffing is valid either way: without the dotted path it only costs precision, and
with it, dropping staffing would bias the estimate.
The key assumption is what the graph leaves out: no unrecorded factor drove both offer and success.

[cell setup-heading: text]

## The data

Every fit sets its seed, so a rerun prints the same numbers.

[cell setup: code]

```python
import numpy as np
import pandas as pd
from numpy.polynomial.hermite_e import hermegauss
from scipy.special import expit
from sklearn.linear_model import LogisticRegression

import cleverly

pd.set_option("display.width", 130)
pd.set_option("display.max_columns", 20)
print(f"cleverly {cleverly.__version__}")
```

[cell setup: output]

```text
cleverly 0.1.5
```

[cell setup-reading: text]

Another version of `cleverly` can print slightly different numbers.

[cell data-heading: text]

`draw_discharges` simulates 1,500 discharges, and `arm_mean` computes the true success rates. In
the simulation staffing changes only the offer, which the analysis does not know.

[DETAILS, collapsed until the reader opens it: Details: the equations of the simulated data]
With $W_1$ readiness, $W_2$ need, and $W_3$ staffing, all independent standard normal:

```text
P(offer = 1 | W)          = expit(0.5 W1 + 1.6 W3)
P(success = 1 | offer, W) = expit( 0.3 + 0.8 W1 + 0.8 W2)   if offer = 1
                            expit(-0.3 + 0.8 W1 - 0.8 W2)   if offer = 0
```

`arm_mean` integrates each arm's success probability over $W$. Within an arm the linear index is
normal, so a one-dimensional Gauss-Hermite rule gives the mean exactly to the printed precision.
[END OF DETAILS]

[cell data: code]

```python
def draw_discharges(n, seed):
    """Draw n discharges from the simulated program."""
    rng = np.random.default_rng(seed)
    readiness, need, staffing = rng.standard_normal((n, 3)).T
    offer_probability = expit(0.5 * readiness + 1.6 * staffing)
    offer = (rng.random(n) > 1.0 - offer_probability).astype(float)
    success_probability = np.where(
        offer == 1.0,
        expit(0.3 + 0.8 * readiness + 0.8 * need),
        expit(-0.3 + 0.8 * readiness - 0.8 * need),
    )
    success = (rng.random(n) < success_probability).astype(float)
    return pd.DataFrame(
        {
            "transition_success": success,
            "transition_navigation": offer,
            "baseline_readiness": readiness,
            "coordination_need": need,
            "navigator_staffing": staffing,
        }
    )


def arm_mean(intercept, slopes):
    """E[expit(intercept + slopes . W)] for standard-normal W, by Gauss-Hermite quadrature."""
    nodes, weights = hermegauss(80)
    scale = float(np.linalg.norm(slopes))
    return float(weights @ expit(intercept + scale * nodes) / weights.sum())


# With your own data, load your data frame here, such as frame = pd.read_csv(...).
# Real data have no `truth`, so drop every line that uses it.
frame = draw_discharges(n=1_500, seed=44)
truth = {"ey0": arm_mean(-0.3, (0.8, -0.8)), "ey1": arm_mean(0.3, (0.8, 0.8))}
truth["ate"] = truth["ey1"] - truth["ey0"]
print(f"rows and columns: {frame.shape}")
print(list(frame.columns))
print(frame.head().round(3).to_string())
print()
print("true values of the simulated data:")
for key in ("ey0", "ey1", "ate"):
    print(f"  {key}: {truth[key]:.4f}")
```

[cell data-reading: text]

Each row is one discharge: success and the offer (each 1 or 0), and the three characteristics on a
standardized scale. The true success rate would be 0.4407 with no offers (`ey0`) and 0.5593 with
offers for all (`ey1`), so the true effect is 0.1186 (`ate`).

[cell association-heading: text]

## Why a simple comparison misleads

`covariates` lists the characteristics to adjust for.

[cell association: code]

```python
covariates = ["baseline_readiness", "coordination_need", "navigator_staffing"]
by_arm = frame.groupby("transition_navigation")[["transition_success", *covariates]].mean()
print(by_arm.round(3))
print()
print(f"share offered navigation: {frame['transition_navigation'].mean():.3f}")
unadjusted = by_arm.loc[1.0, "transition_success"] - by_arm.loc[0.0, "transition_success"]
print(f"unadjusted difference in success: {unadjusted:.4f}")
print(f"population ATE:                   {truth['ate']:.4f}")
```

[cell association: output]

```text
                       transition_success  baseline_readiness  coordination_need  navigator_staffing
transition_navigation                                                                               
0.0                                 0.407              -0.171              0.007              -0.484
1.0                                 0.590               0.217             -0.022               0.502

share offered navigation: 0.510
unadjusted difference in success: 0.1827
population ATE:                   0.1186
```

[cell association-reading: text]

Offered patients succeed 0.1827 more often, while the true effect is 0.1186. They were also readier
(mean readiness 0.217 against -0.171), and ready patients succeed more anyway, so the raw difference
mixes the offer's effect with readiness. Staffing, which drives the offer harder, differs even more
(0.502 against -0.484). Need is about the same in both groups.

[cell protocol-heading: text]

## Set up the analysis

First, describe the study (`StudyProtocol`). This optional step does not change the estimate: it
records what the estimate means, and the ID on the output's first line ties each result to it. We
change three fields of the program's shared description, `navigation_protocol()`.

[cell protocol: code]

```python
from dataclasses import replace

from cleverly.datasets import navigation_protocol

# For your own study, build cleverly.StudyProtocol(...) with the same ten fields, in the order the
# output prints them:
#   target_population, eligibility: who the answer is about, and the entry rules;
#   time_zero, horizon: when follow-up starts, and when the outcome is measured;
#   treatment_strategies, treatment_versions: the options compared, and their variants;
#   outcome: the measured result;
#   intercurrent_event_handling: how events such as death before the horizon count;
#   interference_unit: the unit whose treatment can affect only its own outcome;
#   assumption_rationale: why the design makes the causal assumptions believable.
program = navigation_protocol()
protocol = replace(
    program,
    outcome="Successful transition: a 30-day transition score of at least 0.7 of the maximum",
    intercurrent_event_handling=(
        "Use the success indicator regardless of readmission",
        program.intercurrent_event_handling[1],
        "The protocol counts death before day 30 as an unsuccessful transition "
        "(composite strategy)",
    ),
    assumption_rationale=(
        "Readiness, coordination need, and discharge-day navigator staffing are recorded "
        "before the offer and cover the measured common causes of the offer and success",
        "Staffing may affect success through discharge quality, so the adjustment set keeps it",
        *program.assumption_rationale[1:],
    ),
)
print("\n".join(protocol.summary_lines()))
```

[cell protocol-reading: text]

The changed fields are the outcome, how events before day 30 count (a death counts as
unsuccessful), and the reasons for the assumptions, which say why staffing stays in. The treatment is the offer,
whether or not the patient completed the calls.

[cell identify-heading: text]

Next, name the outcome, the treatment, and the characteristics to adjust for (`PointTreatment`),
and the quantity to estimate (`ATE(reference=0)`). `study.identify(...)` then lists what must be
true for the answer to be causal. Both methods below use this one setup.

[cell identify: code]

```python
from cleverly import ATE, CausalStudy, PointTreatment

# For your own data, change the outcome and treatment names and the `covariates` list.
study = CausalStudy(
    frame,
    design=PointTreatment(
        outcome="transition_success",
        treatment="transition_navigation",
        adjustment=tuple(covariates),
    ),
    protocol=protocol,
)
effect = study.identify(ATE(reference=0))
print(effect.summary(protocol="fingerprint"))
```

[cell identify-reading: text]

The formula predicts each patient's chance of success with and without the offer and averages the
difference: `Y^a` is the outcome under option a, and `E_W` averages over patients. `required nuisances` names its two helper
models. "Consistency" (an offer means the same for everyone) and "no interference" (no patient's
offer changes another's success) rest on judgment. "No
unmeasured confounding" cannot be checked. "Positivity", called overlap on this page, means every kind of
patient had a real chance of either option; the data can partly check it.

[cell tmle-heading: text]

## Estimate with standard TMLE

Targeted maximum likelihood estimation (TMLE) fits an outcome model, which predicts success from the
offer and the characteristics, and a treatment model, which predicts each patient's probability of
the offer. A correction step weights each patient by one over their predicted probability of the
option they got, to remove the outcome model's leftover bias, so a probability near 0 or 1 means a
large weight.

Both models are logistic regressions in the form of the simulated data, and
`ParametricOutcome(features="arm_interactions")` gives each option its own coefficients.

[cell tmle: code]

```python
from cleverly import CrossFitting, ModelSpec, Runtime, TMLEMethod
from cleverly.learners import ParametricOutcome

# For your own data, choose an outcome model you trust; collaborative TMLE below reuses it.
outcome_model = ParametricOutcome(features="arm_interactions")
# Small models can be fitted and used on the same rows. With flexible learners, use
# CrossFitting(n_folds=5): each row's predictions then come from models trained without it.
in_sample = CrossFitting(enabled=False)
runtime = Runtime(random_state=44, n_jobs=1)

tmle_method = TMLEMethod(
    models=ModelSpec(
        outcome_learner=outcome_model,
        # C=np.inf turns off scikit-learn's default penalty.
        treatment_learner=LogisticRegression(C=np.inf, max_iter=1000),
    ),
    cross_fitting=in_sample,
    runtime=runtime,
)
tmle = effect.estimate(method=tmle_method)
print(tmle.summary(protocol="fingerprint"))
```

[cell tmle-reading: text]

The bottom table gives the estimate (`psi`), 0.163, with a 95% interval of 0.095 to 0.231. The line `propensity
truncated to [0.01765, 0.9823]` is a cap on the predicted offer probabilities (the propensities),
so that no single weight grows without limit. The other lines record settings and the data's version. ATT and ATC are effects among offered and
non-offered patients, which this page does not use.

[cell collaborative-heading: text]

## Estimate with collaborative TMLE

Collaborative TMLE changes only the treatment model. For each option, it predicts the offer from the predicted chance of success under that option (`strategy="oat"`, for
outcome-adaptive, with `oat_design="per_arm"`, one model per option). When the outcome model is
right, that prediction carries everything in the characteristics that matters for success.
Staffing barely changes predicted success, so it barely moves these probabilities.

The price is that the outcome model must be right. `cleverly` reports an interval for collaborative
TMLE only with the pair `ParametricOutcome` and `ParametricMechanism`; with other learners it
returns an estimate alone.

[cell collaborative: code]

```python
from cleverly import CollaborativeTMLEMethod
from cleverly.learners import ParametricMechanism

# Keep this pair of models to get an interval. Each option's treatment model is a cubic logistic
# curve in the predicted chance of success; strategy and oat_design select this method.
collaborative_method = CollaborativeTMLEMethod(
    models=ModelSpec(
        outcome_learner=outcome_model,
        treatment_learner=ParametricMechanism(degree=3),
    ),
    cross_fitting=in_sample,
    runtime=runtime,
    strategy="oat",
    oat_design="per_arm",
)
collaborative = effect.estimate(method=collaborative_method)

point = collaborative["ate"]
print(f"collaborative TMLE estimate: {point.psi:.4f}")
print(f"standard error:              {point.std_error:.4f}")
print(f"95% CI:                      ({point.ci[0]:.4f}, {point.ci[1]:.4f})")
print(f"standard TMLE estimate:      {tmle['ate'].psi:.4f}")
print(f"gap between the two:         {abs(point.psi - tmle['ate'].psi):.4f}")
print(f"population ATE:              {truth['ate']:.4f}")
```

[cell collaborative-reading: text]

Collaborative TMLE estimates 0.148 (95% interval 0.093 to 0.204), narrower than standard TMLE's, and both intervals contain the true 0.119. The estimates differ by 0.015. With a right
outcome model both aim at the same number, so a large gap warns of a wrong one; then prefer
standard TMLE with flexible models. In a simulation we ran with data like these and the right
models, the gap stayed below 0.038 on 95% of draws. That cut-off holds only for this design, and a
small gap does not prove the outcome model right.

[cell failure-heading: text]

## What staffing does to each treatment model

The effective sample size share is how many equally weighted patients a weighted group is worth,
over its real size; near 1 means even weights.

[cell failure-mode: code]

```python
def weights_report(result):
    support = result.diagnostics.support()
    # tail_mass[0.1] counts the probabilities below 0.1 and above 1 - 0.1 = 0.9.
    return {
        "predicted offer probability below 0.1": support.tail_mass[0.1]["below"],
        "predicted offer probability above 0.9": support.tail_mass[0.1]["above"],
        "share at the cap": support.truncated["fraction"],
        "effective sample size share, offered": support.effective_sample_size["treated"]["ratio"],
        "effective sample size share, not offered": support.effective_sample_size["control"][
            "ratio"
        ],
        "largest weight": support.clever_covariate_max["mean"],
    }


fits = {"standard TMLE": tmle, "collaborative TMLE": collaborative}
print(pd.DataFrame({name: weights_report(fit) for name, fit in fits.items()}).round(4))
print()
se_ratio = collaborative["ate"].std_error / tmle["ate"].std_error
print(f"standard error ratio, collaborative over standard TMLE: {se_ratio:.3f}")
```

[cell failure-reading: text]

Standard TMLE's treatment model sees staffing, so about 14% of patients get a predicted offer
probability below 0.1 or above 0.9, the largest weight is 29.8, and the weighted offered group is
worth only 0.45 of its size. Collaborative TMLE keeps every probability within 0.1 to 0.9 and nearly
full group sizes. Its standard error is 0.815 times standard TMLE's.

[DETAILS, collapsed until the reader opens it: Details: why staffing still affects the collaborative interval]
The outcome model gives staffing a coefficient near zero, but that coefficient is estimated, and
staffing predicts the offer, so its sampling noise moves the collaborative treatment model. The
interval is built from the stacked estimating equations of the outcome model, the per-arm
mechanisms, and the arm means, which carry that term. The section
[Parametric per-arm intervals](../technical-reference/collaborative-tmle.md#parametric-per-arm-intervals)
states the construction and its conditions. "largest weight" is the largest absolute value of the
weight in the correction step (`clever_covariate_max`).
[END OF DETAILS]

[cell assessment-heading: text]

## Check the fit

Each fitted model's AUC says how well it separates the two classes: 0.5 is a coin flip and 1 is
perfect.

[cell assessment: code]

```python
assessment = collaborative.assess()
attention = tuple(item.name for item in assessment.attention)
print("checks that need attention:", attention or "none")
nuisance = assessment.report("nuisance_models")
standard = tmle.diagnostics.nuisance_models()["propensity"]
auc = {
    "outcome model (success)": nuisance["outcome"].metrics["auc"],
    "collaborative treatment model, no-offer option": nuisance["propensity[0]"].metrics["auc"],
    "collaborative treatment model, offer option": nuisance["propensity[1]"].metrics["auc"],
    "standard TMLE treatment model": standard.metrics["auc"],
}
print()
print("AUC of each fitted model:")
for label, value in auc.items():
    print(f"  {label + ':':48s} {value:.2f}")
```

[cell assessment-reading: text]

The automatic checks on the collaborative fit flag nothing, though the overlap check grades only
how many probabilities hit the cap; the weights table above says more. No check tests whether the
outcome model has the right form. The collaborative treatment models separate offered from other
patients poorly (AUC 0.52 and 0.58), as intended, since they never see staffing. Standard TMLE's treatment model sees it and reaches 0.81.

[cell refutation-heading: text]

## Try to break the result

These checks change the data in a known way and refit each method 20 times:

- `placebo` shuffles the offer, so the estimate should be about zero;
- `random_common_cause` adds a column of noise, so the estimate should barely move;
- `subset` refits on random 70% samples, so their spread should match the standard error's
  prediction for that size.

None can detect a missing confounder.

[cell refutation: code]

```python
from cleverly.validation import refute

refutations = {
    name: refute(fit, estimand="ate", n_replicates=20, random_state=44)
    for name, fit in fits.items()
}
columns = ["test", "original", "refuted_mean", "refuted_sd", "expectation", "verdict"]
tables = []
for name, refutation in refutations.items():
    table = refutation.to_frame()[columns]
    table.insert(0, "fit", name)
    tables.append(table)
print(pd.concat(tables).round(4).to_string(index=False))
print()
for name, refutation in refutations.items():
    (noise,) = (test for test in refutation.tests if test.name == "random_common_cause")
    print(f"{name}, noise column, shift in standard errors: {noise.statistic:.4f}")
```

[cell refutation-reading: text]

Both methods behave as expected: shuffled offers average about zero, noise moves each estimate by
0.013 standard errors or less, and the 70% refits spread about as predicted (`refuted_sd` against
`scatter`). The `verdict` column reads `descriptive`: `cleverly` gives a pass or fail only when a
simulation study backs the check for this kind of fit, and none covers either fit, so you judge the
numbers.

[DETAILS, collapsed until the reader opens it: Details: the placebo's standard errors, and a check these data cannot run]
The placebo refits' reported standard errors run 11% and 12% short of the spread of their
20 estimates. A simulation we ran for this page,
`reviews/notebook-review/probes/collaborative-tmle-refuters/probe.log`, repeats the placebo with 400
refits and puts both ratios at about 1.01, so the shortfall is noise from few refits.

A negative-control outcome, a recorded measure the offer cannot affect, would allow one more check,
but these data have none.
[END OF DETAILS]

[cell sensitivity-heading: text]

## What if a confounder is missing?

A sensitivity analysis asks how strong a missing confounder would have to be to change the
conclusion ([guide](../user-guide/results-assessment.md#sensitivity-analysis)). It has two
strengths, each a share from 0 to 1. On the success side (`cf_y`), it is the share of the remaining
variation in success that the confounder explains. On the weight side (`cf_d`), it is the share of
the weights' overall size (their mean square, `nu^2`) that only the confounder adds: a confounder
that strongly predicts the offer makes the weights larger.

The robustness value is the equal strength on both sides that would pull the estimate to zero.
The code measures each recorded characteristic's strengths (`benchmark`), bounds the estimate for a
confounder that strong (`omitted_confounding`), and searches for the strength that pulls the lower
limit to zero. `cleverly` computes this bound only for standard TMLE, since the collaborative fit
has no model of the offer given all three characteristics.

[cell sensitivity: code]

```python
sensitivity = tmle.sensitivity
elements = sensitivity.elements(estimand="ate")
robustness = sensitivity.robustness_value()
print(f"robustness value:                  {robustness['rv']:.3f}")
print(f"robustness value at the 95% limit: {robustness['rva']:.3f}")
print(f"nu^2, an input to the bound:       {elements.nu2:.3f}")

# For your own data, benchmark against every recorded confounder.
records = {name: sensitivity.benchmark(covariates=(name,)) for name in covariates}
for name, record in records.items():
    bound = sensitivity.omitted_confounding(benchmark=record)
    print()
    print(f"a confounder as strong as {name}:")
    print(f"  success-side strength, cf_y  {record.cf_y:.4f}")
    print(f"  weight-side strength, cf_d   {record.cf_d:.4f}")
    print(f"  largest shift                {bound.bias:.4f}")
    print(f"  one-sided 95% limits         [{bound.ci_lower:.4f}, {bound.ci_upper:.4f}]")


def tipping(strengths):
    """The strength s at which the lower limit reaches zero, by bisection."""
    low, high = 0.0, 0.999
    for _ in range(40):
        middle = (low + high) / 2
        cf_y, cf_d = strengths(middle)
        if sensitivity.omitted_confounding(cf_y=cf_y, cf_d=cf_d).ci_lower > 0:
            low = middle
        else:
            high = middle
    return (low + high) / 2


# For your own data, use your strongest confounder of the outcome and your strongest predictor of
# the treatment here.
readiness, staffing = records["baseline_readiness"], records["navigator_staffing"]
# The benchmark's weight-side value is the relative rise in nu^2 from adding the characteristic,
# which the bound reads as a share. Its actual share of nu^2 is gain / (1 + gain). On your own
# data, convert any large weight-side value this way; for a small one, the two nearly agree.
staffing_share = staffing.cf_d / (1 + staffing.cf_d)
at_share = sensitivity.omitted_confounding(cf_y=staffing.cf_y, cf_d=staffing_share)
tipping_cf_d = tipping(lambda strength: (readiness.cf_y, strength))
tipping_cf_y = tipping(lambda strength: (strength, staffing_share))
print(f"staffing at its actual share of nu^2 ({staffing_share:.2f}):")
print(f"  one-sided 95% lower limit    {at_share.ci_lower:.4f}")
print("strength that pulls the lower limit to zero:")
print(f"  weight side, at readiness's success-side strength: {tipping_cf_d:.4f}")
print(f"  success side, at staffing's share of nu^2:         {tipping_cf_y:.4f}")
```

[cell sensitivity-reading: text]

The robustness value is 0.122 (0.080 for the lower limit): a confounder with both strengths below
that cannot erase the effect, though a weak link on one side can be offset by a strong one on the
other. One as strong as readiness, the strongest recorded confounder of success, shifts the estimate
by at most 0.092 and leaves the one-sided 95% lower limit at 0.013. At readiness's success-side
strength, a weight-side strength of 0.058 (1.3 times readiness's 0.045 as the benchmark reads it)
pulls it to zero.

Staffing's row reads its weight-side gain of 0.93 as a share, giving a lower limit of -0.203. At its actual share,
0.48, the limit is 0.028, but a confounder that tied to the offer would need a success-side strength
of only 0.0074 to reach zero. The fit slightly underestimates `nu^2`, so the bound is a little
narrow. The margin covers only the standard estimate; it is a rough guide for the collaborative
one, which sits closer to zero. Only the program staff can judge whether a hidden factor that strong is
plausible.

[DETAILS, collapsed until the reader opens it: Details: what the strengths mean, and how the benchmark reads them]
`cf_y` is the share of the outcome variation, left after the offer and the recorded
characteristics, that a missing confounder explains. `cf_d` is the share of the second moment of
the Riesz representer (for the ATE, the inverse-propensity weight) that only the missing confounder
adds. The bound assumes `rho = 1`, the worst alignment of the two effects. `benchmark()` reports
gain statistics that Chernozhukov et al. (arXiv:2112.13398v6, Appendix E.5, Remark 8) use as
proxies for these strengths, and `omitted_confounding(benchmark=record)` reads them as shares. For
a small gain, such as readiness's, the two nearly agree. Staffing's weight-side gain, 0.9338, is the
relative rise in $\nu^2$ when it joins the other two characteristics, so reading it as a share is
pessimistic there. The one-sided limits are the lower end of a one-sided 95% interval
below and the upper end of one above.

The fit estimates $\nu^2$ at 8.042. A probe of the simulated population
(`reviews/notebook-review/probes/collaborative-tmle-oat/truth.log`) puts it at about 10.14 for the
three characteristics, 9.14 with the propensities capped as in the fit, and 4.12 without staffing.
The fitted value lies below the population's, so the bound reads slightly narrow. The
[omitted-variable bounds](../technical-reference/validation-methods.md#omitted-variable-bounds-robustness-value-benchmark-and-contours)
section defines each quantity.
[END OF DETAILS]

[cell interpret: text]

## What we can and can't conclude

For the sponsor: offering navigation to every eligible adult going home from a participating
hospital would raise the share of successful transitions by about 15 percentage points (95% interval
9 to 20 points). The interval covers sampling variation only. It assumes, without the data being able to
confirm it, a right outcome model, recorded characteristics that capture every common cause of
the offer and success, an offer that means the same for everyone, and no patient's offer changing
another's. The missing-confounder bound leaves a thin margin.

The analysis treats patients as independent, but everyone discharged on one day shares that day's
staffing, so standard errors should be grouped by day, which may widen the interval. These data
have no day column. Standard TMLE can group them (`PointTreatment(cluster=...)`, see the
[grouped-patients example](cross-fitting.ipynb)); collaborative TMLE refuses a grouped design.

[cell method-evidence: text]

## Go deeper

### How we know the method works

A simulation study, [outcome-adaptive per-arm C-TMLE (parametric)](../technical-reference/method-evidence/outcome-adaptive-per-arm-c-tmle-parametric.md),
checks collaborative TMLE's bias and interval coverage on the same simulated data as this page, at
the same size and with the same models. It also checks that an interval which leaves out the noise
of the outcome model's coefficients covers the truth too rarely. Standard TMLE is checked on other
simulated data in [canonical point-treatment TMLE](../technical-reference/method-evidence/canonical-point-treatment-tmle.md).
With flexible learners, no theory yet gives collaborative TMLE's interval its right width, so
`cleverly` reports an estimate alone. The
[technical entry](../technical-reference/collaborative-tmle.md#validation-issues-special-to-this-method)
lists the method's evidence and limits.

A simulation we ran for this page (`reviews/notebook-review/probes/collaborative-tmle-oat/`)
repeats both fits on 2,000 draws of these data, with a third estimate: g-computation, the outcome
model's own average prediction with no correction step.

| over 2,000 draws | standard TMLE | collaborative TMLE | g-computation |
| --- | --- | --- | --- |
| mean error of the estimate | +0.0006 | +0.0006 | +0.0006 |
| standard deviation of the estimate | 0.0358 | 0.0297 | 0.0297 |
| mean standard error over that standard deviation | 0.93 | 0.98 | no interval |
| draws whose interval contains the truth | 1,857 (93%) | 1,881 (94%) | no interval |
| mean share of probabilities outside 0.1 to 0.9 | 0.193 | 0.0002 | no treatment model |

All three are on target: each mean error lies within twice the simulation's own noise, about
0.0016. Collaborative TMLE varies less, and its standard error was below standard TMLE's on 1,963
of the 2,000 draws. Standard TMLE's interval covered the truth less often than 95%: its standard error
averaged 0.93 of its spread, a known effect of extreme weights. The gap between the two estimates had a
median of 0.0134. G-computation varies as little as collaborative TMLE, and inside a correct
parametric outcome model it is at least as efficient, but `cleverly` gives it no interval.
Collaborative TMLE matches its spread with an interval that a simulation study checks, which is
why this page reports it.

The other collaborative TMLE strategies, which choose a treatment model step by step (`greedy` and
the selector strategies), report an estimate without an interval. The
[technical entry](../technical-reference/collaborative-tmle.md#variations) lists each strategy.

[cell generated-intro: text]

### Test the method on an outcome with a known effect

The placebo knows that the answer is zero. A stronger test keeps the real patients and offers,
replaces success with a simulated outcome whose true effect we know, and checks whether each method
recovers it. `BernoulliAdjustmentOutcome` draws a 0-or-1 outcome with a success rate of 0.45
without the offer, a pull of strength 0.3 from the characteristics, and an effect of 0.12 on the
rate scale (`link="identity"`), so the true effect is 0.12. Each method refits 400 times, the number
of refits a pass or fail needs.

[cell generated: code]

```python
from cleverly.validation import BernoulliAdjustmentOutcome

# For your own data, set intercept to a plausible rate without the treatment, and effect to an
# effect size you care about, both on the rate scale.
generated_law = BernoulliAdjustmentOutcome(
    intercept=0.45, effect=0.12, adjustment_scale=0.3, link="identity"
)
generated = {
    name: refute(
        fit,
        estimand="ate",
        tests=("simulated_outcome",),
        simulated_outcome=generated_law,
        n_replicates=400,
        random_state=44,
    )
    for name, fit in fits.items()
}
for name, report in generated.items():
    (test,) = report.tests
    print(
        f"{name}: {test.n_replicates} draws, level {test.rung}, verdict {test.verdict}: "
        f"true value {test.declared_effect:.2f}, mean estimate {test.mean:.4f}"
    )
    for reading in test.readings:
        print(
            f"  {reading.name:9s} {reading.estimate:.4f} in ({reading.lower:.4f}, "
            f"{reading.upper:.4f}), band {reading.band}"
        )
```

[cell generated-reading: text]

Both methods pass: `level L2` means a simulation study backs a pass or fail at this number of
refits. Their 400 refits average 0.1219, against the true 0.12. The `bias` line is in
units of the spread of the refit estimates, so 0.0547 means the mean sits about a twentieth of a
spread above the truth, well inside the band of -0.2 to 0.2. The ratio of the reported standard
error to the actual spread (`se_ratio`, 0.9735 and 1.023) and the share of intervals that contain
the truth (`coverage`, 0.94 and 0.95) are also inside their bands. This shows that each method
recovers a known effect on these patients, with intervals of the right size, for an outcome drawn
from this simulated model.

[cell evalue-intro: text]

### How strong would a confounder be on a risk-ratio scale?

The E-value asks how strongly a missing confounder would need to be linked to both the offer and
success, as a risk ratio, to explain the effect away. Epidemiology papers often report it. The code
converts each fit's two success rates into a risk ratio without refitting.

[cell evalue: code]

```python
for name, fit in fits.items():
    value = fit.sensitivity.evalue()
    low, high = value.risk_ratio_ci
    print(f"{name}: risk ratio {value.risk_ratio:.3f} ({low:.3f}, {high:.3f})")
    print(f"  E-value {value.point:.2f}, at the interval limit {value.limit:.2f}")
    if value.limit_reading is not None:
        print(f"  limit: {value.limit_reading.sentence}")
```

[cell evalue-reading: text]

Standard TMLE puts the risk ratio at 1.397, with an E-value of 2.14 (1.74 for the interval limit
nearest no effect); collaborative TMLE's are close. A confounder whose links to both the offer and
success stay below 2.14, as risk ratios of equal strength, cannot explain the standard estimate away,
and a weaker link to one can be offset by a stronger link to the other. The E-value is not a bound
on the bias, and the page does not translate the recorded characteristics into risk ratios, so it
cannot say whether 2.14 is large here. The note under collaborative TMLE says no simulation study
covers its interval limit, so read it as descriptive.

[cell stress-intro: text]

### Mislabel offers and outcomes on purpose

This stress test shows how much each estimate would move if some offers or outcomes were recorded
wrongly. It adds a simulated hidden variable and lets it flip some recorded offers (the treatment
strength) and some recorded outcomes (the outcome strength), then refits on a 4-by-4 grid of
strengths. `displacement` is the refit estimate minus the original. The function is named for
confounding, but with an offer given to about half the patients it can only mislabel, as the
reading below explains.

[cell stress: code]

```python
from cleverly.sensitivity import ConfounderStrengthGrid

grid = ConfounderStrengthGrid(treatment=(0.0, 0.1, 0.2, 0.4), outcome=(0.0, 0.1, 0.2, 0.4))
surfaces = {
    name: fit.sensitivity.simulated_confounding(
        grid=grid, benchmark_covariates=tuple(covariates), random_state=44
    )
    for name, fit in fits.items()
}
for name, surface in surfaces.items():
    cells = surface.to_frame()
    movement = cells.pivot(
        index="treatment_strength", columns="outcome_strength", values="displacement"
    )
    association = cells.groupby("treatment_strength")["induced_treatment_association"].first()
    print(f"{name}: displacement, treatment strength down, outcome strength across")
    print(movement.round(4).to_string())
    print("association of the hidden variable with the offer, by treatment strength:")
    print(association.round(4).to_string())
    print()
calibration = surfaces["standard TMLE"].calibration_frame()
print("strength of each recorded characteristic (share of predicted classes that change):")
print(calibration[["covariate", "role", "strength"]].round(4).to_string(index=False))
```

[cell stress-reading: text]

The hidden variable's association with the offer stays between -0.0071 and 0.0122 in every cell,
about the noise of a correlation at 1,500 patients: flipping offers in one tail of a nearly balanced
offer creates almost no association (the
[technical reference](../technical-reference/validation-methods.md#simulated-common-cause-stress-surface)
gives the formula). So each cell moves the estimate by mislabeling offers, outcomes, or both.

The two fits move together. Flipping outcomes alone at the largest strength moves the standard
estimate by more than its whole size (-0.1665), while flipping both on the same rows (the diagonal)
moves each by less than 0.035, because the contrast survives. The last table reports each recorded
characteristic's strength as the share of predicted classes that change when it is dropped, a scale
that does not match the grid's. For how strong a missing confounder would need to be, read the
bound in "What if a confounder is missing?".

[cell where-next: text]

## Where to go next

If the outcome model is the part you trust least, use standard TMLE with flexible models, as in
[one treatment, one outcome](point-treatment-tmle.ipynb). With a strong predictor of the offer, that
route costs precision, and on these data standard TMLE with the logistic models also covered the
truth less often than promised. If you expect one of the two models to be wrong whatever you choose,
DR-TMLE, a variant that keeps the interval valid in some such cases, may help; its
[case table](../technical-reference/dr-tmle/theorem.md#the-conditioning-terms-are-linear-in-one-error)
lists them.
The [examples index](index.md#the-program) lists every example.
