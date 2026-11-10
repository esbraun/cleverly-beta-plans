# Codex deep review findings

- Reviewer: Codex, GPT-6 Astra lead, four initial area reviewers and four fresh follow-up reviewers; Sol for setup and mechanical checks
- Date: 2026-11-10
- cleverly-tmle commit: c632a8b6a77dfc56e0c19688a66426b9711d07e2
- Time spent: initial review approximately 0.25 wall-clock hours; follow-up at least 0.20 hours from the first retained check at 20:02 UTC to final adjudication at 20:13 UTC (its actual start was not separately logged); parallel review
- Brief: external-review/codex-deep-review.md

## Summary

This report records a rapid parallel targeted review and a subsequent independent recheck, not completion of every deep-review question in the brief. All seven original findings survived the recheck; the intentional-NNLS documentation claim is downgraded to S4, and a new S4 support-provenance defect is added. The most serious defect remains the missingness sensitivity interval: its first-order standard error can be 2.24 times the reported MAR error. The follow-up adds discriminating controls for each finding and fresh public core fits with independently reconstructed nuisances, influence curves, variance, scaling and stopping rules. Five study families were traced through their principal stages, with representative independent truths and controls; additional independent arithmetic agrees with 90 primary and 167 scalar property cells. The checked core compositions survived, but full option coverage, the complete support-to-inference mapping, refuter calibration and every method's primary theory remain unaudited.

| id | severity | confidence | area | title |
| --- | --- | --- | --- | --- |
| CDR-001 | S1 | confirmed | SENS | Missingness-tilt confidence intervals reuse the wrong sampling variance away from MAR |
| CDR-002 | S2 | confirmed | LRN | Refitting a multiclass SuperLearner on a binary target silently predicts the previous fit |
| CDR-003 | S2 | confirmed | SURV | Full competing-risk cells erase the fitted cause proportions before targeting |
| CDR-004 | S2 | confirmed | API | Dose-response lookup returns a different declared pair when doses are relatively close |
| CDR-005 | S2 | confirmed | EST | Nonlinear MSM solver reports an inferior local minimum as the least-squares projection |
| CDR-006 | S3 | confirmed | PLOT | Missingness curves connect points in input order instead of sensitivity-parameter order |
| CDR-007 | S4 | confirmed | DOC | The unconditional Super Learner oracle guarantee does not hold for default regression stacking |
| CDR-008 | S4 | confirmed | SUPPORT | Transforming a repeated longitudinal contrast discards its support provenance |

## Findings

All reproduction code is included below. The commands record the review environment; with the brief's dependencies installed, save a code block to a script and run it with that environment's Python and the pinned checkout on `PYTHONPATH`.

### CDR-001: Missingness-tilt confidence intervals reuse the wrong sampling variance away from MAR

- **Severity:** S1
- **Confidence:** confirmed
- **Area:** SENS
- **Component:** missingness_tilt, tipping_gamma(use_ci=True), missingness sensitivity plot
- **Location:** `src/cleverly/sensitivity/missingness.py:52-57`, `src/cleverly/sensitivity/missingness.py:603-617`, `src/cleverly/_summary/vocabulary.py:4097-4101`, `src/cleverly/plotting/_sensitivity.py:477-485`

**What is wrong.** For an inferential fit's arm mean or linear contrast, every nonzero missingness tilt is given the MAR fit's unchanged standard error and ordinary confidence-interval column names. Summaries and figures expressly claim this measures sampling error at the fixed tilt. Holding gamma fixed does not preserve the estimator's sampling variance. These intervals are also followed by `tipping_gamma(use_ci=True)`.

**Why it is wrong.** An exact elementary submodel suffices. In one treatment arm with no prognostic covariates, write q=P(Y=1|Delta=1,A=a), pi=P(Delta=1|A=a), h=expit(logit(q)+gamma), and F=pi*q+(1-pi)*h. The shipped tilted estimator reduces to F(q_hat,pi_hat). Its derivatives are F_q=pi+(1-pi)*h*(1-h)/(q*(1-q)) and F_pi=q-h. The observed-binomial proportions have asymptotic variances q*(1-q)/(n_a*pi) and pi*(1-pi)/n_a, with zero covariance. Thus its first-order asymptotic variance is [F_q^2*q*(1-q)/pi + F_pi^2*pi*(1-pi)]/n_a. At gamma=0 this reduces to the MAR variance q*(1-q)/(n_a*pi); at nonzero gamma there is no general identity with that variance. This is the ordinary multivariate delta method (van der Vaart, *Asymptotic Statistics*, 1998, Chapter 3, [publisher chapter](https://www.cambridge.org/core/books/abs/asymptotic-statistics/delta-method/85F4D7D90259A601942FDB034A8DC703)); the displayed derivatives and variance are independently derived here for the exact law, not imported from another estimator. With q=.1, pi=.3 and gamma=2 the delta-method SE is 2.2448 times the reported SE even though gamma is fixed and every nuisance model is correct.

**Evidence.**

```python
# missingness.py:603-617
if target.keeps_interval:
    std_error = estimate.plugin_std_error
    low, high = wald_ci(
        psi, std_error, result.config.alpha_sig, df=estimate.reference_df
    )
    spread = {
        spread_name("std_err", status): std_error,
        spread_name("ci_lower", status): low,
        spread_name("ci_upper", status): high,
    }
# vocabulary.py:4097-4101
"tilt_interval": (
    "Where an interval is printed off a gamma of zero, it reuses the main analysis's "
    "standard error and treats gamma as known, so it describes sampling error at "
    "that gamma, not doubt about gamma."
),
```

**Reproduction.** Run `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/cleverly-tmle/src MPLCONFIGDIR=/tmp/cdr-matplotlib /tmp/cdr-venv/bin/python /tmp/cdr-probes/tilt_variance.py`. This is one deterministic n=10,000 fit, not a Monte Carlo study. The unused balanced binary covariate meets the data interface's nonconstant-column requirement and has zero coefficient in all fitted models.

```python
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import missingness_tilt
import matplotlib
matplotlib.use("Agg")
n_arm = 5000
a = np.repeat([0, 1], n_arm)
d = np.tile(np.r_[np.ones(1500), np.zeros(3500)], 2)
y = np.tile(np.r_[np.ones(150), np.zeros(1350), np.full(3500, np.nan)], 2)
f = pd.DataFrame({"A": a, "Delta": d, "Y": y, "W": np.tile([0, 1], n_arm)})
def lr():
    return LogisticRegression(C=np.inf, tol=1e-12, max_iter=2000)
r = TMLE(outcome_learner=lr(), treatment_learner=lr(), missingness_learner=lr(),
         cross_fit=False, estimands=("ey1",), simultaneous=False, random_state=0
         ).fit(f, outcome="Y", treatment="A", covariates=("W",), delta="Delta").single()
t = missingness_tilt(r, [0., 2.])
print(t.to_frame().to_string(index=False))
q, pi, gamma = .1, .3, 2.
h = expit(logit(q)+gamma)
fq = pi + (1-pi)*h*(1-h)/(q*(1-q))
fp = q-h
se = np.sqrt((fq*fq*q*(1-q)/pi + fp*fp*pi*(1-pi))/n_arm)
print(f"Exact delta-method SE at gamma=2: {se:.8f}")
print(f'MAR SE: {r["ey1"].std_error:.8f}; ratio correct/reported: {se/r["ey1"].std_error:.4f}')
fig = t.plot(estimand="ey1")
fig.savefig("/tmp/cdr-probes/tilt_variance.png", dpi=130, bbox_inches="tight")
```

Observed:

```text
 gamma estimand      psi  std_err  ci_lower  ci_upper  is_mar  gamma[0]  gamma[1]
   0.0      ey1 0.100000 0.007746  0.084817  0.115183    True       0.0       0.0
   2.0      ey1 0.345597 0.007746  0.330415  0.360780   False       2.0       2.0
Exact delta-method SE at gamma=2: 0.01738917
MAR SE: 0.00774635; ratio correct/reported: 2.2448
```

Expected: at gamma=2 the delta-method interval is approximately [0.311515, 0.379680], or inference should be withheld. The actual rendered PNG was inspected: its legend says "95% confidence interval" and its footer repeats the erroneous fixed-gamma sampling-error claim. The committed outputs of `docs/examples/plots.ipynb` (cell 36) and `docs/examples/survey-nonresponse.ipynb` (cell 27), using zero-based notebook cell indexes, display the same claim with off-MAR confidence intervals; both stored images were inspected.

The independent follow-up changed the nuisance learners to saturated trees and perturbed q and pi separately. The fitted points still equal the specified functional while the reported error remains unchanged across gamma; this checks that the derivation describes the actual fitted sweep. These are deterministic n=4,000 laws, not coverage simulations. Append the following code to the reproduction script above and run the same command:

```python
from sklearn.tree import DecisionTreeClassifier

def check_tilt(q, pi):
    rows = []
    for arm in [0, 1]:
        for w in [0, 1]:
            observed = round(1000*pi)
            cases = round(observed*q)
            rows += [(arm,w,1,1)]*cases
            rows += [(arm,w,1,0)]*(observed-cases)
            rows += [(arm,w,0,np.nan)]*(1000-observed)
    data = pd.DataFrame(rows, columns=['A','W','D','Y'])
    tree = lambda: DecisionTreeClassifier(random_state=0)
    fit = TMLE(outcome_learner=tree(), treatment_learner=tree(),
               missingness_learner=tree(), cross_fit=False, estimands=('ey1',),
               simultaneous=False, random_state=1).fit(
                   data, outcome='Y', treatment='A', covariates=['W'], delta='D').single()
    table = missingness_tilt(fit, [0,2]).to_frame()
    expected = pi*q+(1-pi)*expit(logit(q)+2)
    print(q, pi, 'point', round(float(table.iloc[-1].psi), 9),
          'functional', round(expected, 9),
          'unchanged SE', bool(table.std_err.iloc[0] == table.std_err.iloc[1]))
for q_control, pi_control in [(.1,.3),(.11,.3),(.1,.31)]:
    check_tilt(q_control, pi_control)
```

Additional observed output:

```text
0.1 0.3 point 0.345597142 functional 0.345597142 unchanged SE True
0.11 0.3 point 0.367131195 functional 0.367131195 unchanged SE True
0.1 0.31 point 0.342088612 functional 0.342088612 unchanged SE True
```

**Impact.** Supported missing-outcome analyses of arm means, ATE, ATT and ATC can present substantially anti-conservative sensitivity intervals and incorrect confidence-limit tipping points. The plot faithfully copies the bad interval, so presentation propagates the statistical defect rather than creating it.

**Suggested fix.** Derive and validate the tilted estimator's influence function, including the response-mechanism and outcome-regression derivatives; until then use diagnostic spread names at nonzero gamma for all targets, suppress confidence-interval drawings there, and refuse the corresponding confidence-limit tipping search.

**Related.** `docs/technical-reference/validation-methods.md:2533-2569` distinguishes diagnostic spreads for newer targets from confidence intervals for arm means/contrasts; `docs/roadmap.md:1340-1349` X57(d,f) covers different/newer targets. The reused-SE behavior is documented, but the documentation incorrectly asserts it describes fixed-gamma sampling uncertainty. This finding reports that false interpretation and an exact counterexample, not the already-recorded withholding of other targets' intervals.

---

### CDR-002: Refitting a multiclass SuperLearner on a binary target silently predicts the previous fit

- **Severity:** S2
- **Confidence:** confirmed
- **Area:** LRN
- **Component:** SuperLearner.fit / predict_proba
- **Location:** `src/cleverly/learners/super_learner.py:296-298`, `src/cleverly/learners/super_learner.py:340-357`, `src/cleverly/learners/super_learner.py:413-420`, `src/cleverly/learners/super_learner.py:493-496`, `src/cleverly/learners/super_learner.py:542-555`

**What is wrong.** A successful binary refit leaves `one_vs_rest_` and `classes_by_fit_` from an earlier multiclass fit. `is_multiclass` tests only whether that attribute exists, so `predict_proba` returns the old multiclass models' predictions, completely ignoring the new fitted binary models. The reported classes also remain the old classes.

**Why it is wrong.** `fit` documents that it returns the object fitted to its supplied data (lines 259 and 276–279), and `predict_proba` documents two columns for a binary target (lines 527–530). A successful second fit must replace the previous fitted state. No statistical theorem is needed: the returned probabilities are exactly those from the earlier dataset.

**Evidence.**

```python
# Multiclass fit stores a marker and models:
self.classes_by_fit_ = np.asarray(levels, dtype=float)
self.one_vs_rest_ = per_class
# Binary fit assigns coef_, fitted_learners_, etc., but never removes this marker.
@property
def is_multiclass(self) -> bool:
    return hasattr(self, "one_vs_rest_")
# Prediction follows the stale marker:
if self.is_multiclass:
    stacked = np.column_stack(
        [member.predict_proba(X)[:, 1] for member in self.one_vs_rest_]
    )
```

**Reproduction.** Command: `source /tmp/cdr-probes/env.sh && python /tmp/cdr-probes/core_sl_refit.py`. Python 3.13.5, n=90.

```python
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly import SuperLearner
rng = np.random.default_rng(42)
x = rng.normal(size=(90, 2))
y3 = np.tile([0., 1., 2.], 30)
y2 = (x[:, 0] > 0).astype(float)
sl = SuperLearner(library=[LogisticRegression()], task='classification', n_folds=3, random_state=1)
sl.fit(x, y3)
old = sl.predict_proba(x)
sl.fit(x, y2)
new = sl.predict_proba(x)
fresh = SuperLearner(library=[LogisticRegression()], task='classification', n_folds=3, random_state=1).fit(x, y2)
print('refit classes:', sl.classes_.tolist())
print('refit shape:', new.shape, 'fresh shape:', fresh.predict_proba(x).shape)
print('refit equals stale three-class probabilities:', np.array_equal(new, old))
print('fresh classes:', fresh.classes_.tolist())
```

Observed:

```text
refit classes: [0.0, 1.0, 2.0]
refit shape: (90, 3) fresh shape: (90, 2)
refit equals stale three-class probabilities: True
fresh classes: [0.0, 1.0]
```

Expected: the refit has classes `[0.0, 1.0]` and the same two-column predictions as `fresh`.

The follow-up checks adjacent refit transitions. Binary-to-binary and binary-to-multiclass refits agree with fresh fits, isolating the failure to leftover multiclass state on the reverse transition. Append the following code to the reproduction script above and run the same command:

```python
def new_sl():
    return SuperLearner(library=[LogisticRegression()], task='classification',
                        n_folds=3, random_state=1)
control = new_sl().fit(x, y2).fit(x, 1-y2)
print('binary-to-binary agrees fresh:', np.allclose(
    control.predict_proba(x), new_sl().fit(x, 1-y2).predict_proba(x)))
control.fit(x, y3)
print('binary-to-multiclass agrees fresh:', np.allclose(
    control.predict_proba(x), new_sl().fit(x, y3).predict_proba(x)))
```

Additional observed output:

```text
binary-to-binary agrees fresh: True
binary-to-multiclass agrees fresh: True
```

**Impact.** Direct users of the public `SuperLearner` who reuse a fitted object across classification problems receive predictions from an obsolete dataset without a warning. The standard TMLE nuisance-fitting path clones templates, so this probe does not establish corruption of ordinary fresh TMLE fits.

**Suggested fix.** Clear all fitted attributes at the start of a refit, or explicitly remove the mutually exclusive binary and multiclass state when changing branches; test both transitions.

**Related.** None. No matching known limit found in the technical-reference scope, hard-stop, natural-extension or evidence pages.

---

### CDR-003: Full competing-risk cells erase the fitted cause proportions before targeting

- **Severity:** S2
- **Confidence:** confirmed
- **Area:** SURV
- **Component:** LTMLE hazard survival model; HazardState.from_hazards
- **Location:** `src/cleverly/longitudinal/hazard.py:523-542`, `src/cleverly/longitudinal/hazard.py:478-489`, `src/cleverly/longitudinal/hazard.py:1959-1962`

**What is wrong.** When every follower at a node has one of several competing events, a correctly fitted hazard vector can sum to exactly one. Conversion to the targeting state divides every positive cause hazard by the zero no-event probability. Every logit becomes positive infinity and is then replaced by the same upper bound. The full-cell softmax therefore replaces unequal cause proportions by equal proportions. In the public one-step fit below, correct conditional hazards of 0.2 and 0.8 become 0.5 everywhere; targeting with a misspecified treatment mechanism converges to risks 0.32 and 0.68 although both true intervention risks are 0.5. The reported treatment effect is 0.36 although its truth is zero.

**Why it is wrong.** Holding the all-cause hazard at one constrains the sum of the cause probabilities, not their individual values. A full cell must preserve positive ratios lambda_j/lambda_l. An event-only softmax can use eta_j=log(lambda_j), up to a common additive constant; division by a zero reference category followed by clipping loses these ratios.

The probe is a one-node law, so no asymptotic or competing-risk theorem is needed to establish its truth: W is equiprobable; P(A=1|W=0)=0.2 and P(A=1|W=1)=0.8; P(cause=1|A,W)=0.2+0.6W. Thus E[lambda_1(1|a,W)]=0.5 for either a. With the correct conditional outcome mean, every within-(A,W) residual average is exactly zero even under the deliberately wrong constant propensity. A targeting initialization that retains that mean has zero score and preserves the correct plug-in. Resetting it creates an outcome error that was not present in the fitted learner. For the general double-robust principle, Moore and van der Laan (2009), *Increasing power in randomized trials with right censored outcomes through covariate adjustment*, Section 4.1.2 and equations (15)-(16), explicitly state that the influence-curve expectation is zero when the conditional survival/hazard is correct, or when both mechanisms are correct. This section was checked directly in the [PMC author manuscript](https://pmc.ncbi.nlm.nih.gov/articles/PMC2895464/); the particular two-cause one-node conclusion above follows by the displayed binary-indicator reduction, not by claiming that paper directly handles competing risks.

**Evidence.**

```python
# hazard.py:523-526, 537-542
lam = np.asarray(hazards, dtype=float)
none = 1.0 - lam.sum(axis=-1)
with np.errstate(divide="ignore", invalid="ignore"):
    eta = np.log(lam) - np.log(none)[..., None]
eta = np.clip(
    np.nan_to_num(eta, nan=bounds[0], posinf=bounds[1], neginf=bounds[0]), *bounds
)
if empty is not None:
    eta = np.where(np.asarray(empty, dtype=bool)[None], -np.inf, eta)
return cls(eta, full, node_bounds)
# hazard.py:485-489
held = np.asarray(self.full, dtype=bool)[None]
denominator = np.where(held, events, 1.0 + events)
none = np.where(held, 0.0, 1.0 / denominator)
hazards = expo / denominator[..., None]
```

**Reproduction.** This exact finite-law sample has 1,000 rows; the tree is saturated in the two binary inputs. No random simulation is needed. Command: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/cleverly-tmle/src /tmp/cdr-venv/bin/python /tmp/cdr-probes/hazard_full.py`.

```python
import numpy as np
import pandas as pd
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier
from cleverly.longitudinal import LTMLE, LongitudinalData
from cleverly.longitudinal.hazard import HazardState

rows=[]
for w,a,n in [(0,0,400),(0,1,100),(1,0,100),(1,1,400)]:
    m=int(n*(.2 if w==0 else .8))
    rows.extend([(w,a,1,1)]*m + [(w,a,1,2)]*(n-m))
frame=pd.DataFrame(rows,columns=['W','A','time','event'])
data=LongitudinalData.from_time_to_event(frame,time='time',event='event',treatment='A',baseline=['W'],grid=[1],causes={1:'one',2:'two'})
for targeting in ['iterative','one_step']:
    result=LTMLE({'a0':0,'a1':1},n_folds=1,survival_model='hazard',targeting=targeting,
        outcome_learner=DecisionTreeClassifier(random_state=0),treatment_learner=DummyClassifier(strategy='prior'),
        censoring_learner=DummyClassifier(strategy='prior'),step_size=.05).fit(data)
    initial=result.initial_hazards.hazards
    start=HazardState.from_hazards(initial,(-7.6,7.6),full=np.ones((1,2),dtype=bool))
    print(targeting, 'initial cause1 by W', initial[[0,500],0,:,0].tolist())
    print('start cause1 by W',start.hazards[[0,500],0,:,0].tolist())
    print('truth=0.5 for each cause/arm')
    for name,estimate in result.estimates.items():
        print(name,round(estimate.psi,8),estimate.inference)
    print('converged', [fit.hazard.converged for fit in result.fits.values()])

```

Observed output (parameter rows rounded by the probe):

```text
iterative initial cause1 by W [[0.2, 0.2], [0.8, 0.8]]
start cause1 by W [[0.5, 0.5], [0.5, 0.5]]
truth=0.5 for each cause/arm
cif_regimen[a0, one @ t=1] 0.5 constant_node_plugin
cif_regimen[a0, two @ t=1] 0.5 constant_node_plugin
cif_regimen[a1, one @ t=1] 0.5 constant_node_plugin
cif_regimen[a1, two @ t=1] 0.5 constant_node_plugin
ate_regimen[a1 vs a0, one @ t=1] 0.0 constant_node_plugin
ate_regimen[a1 vs a0, two @ t=1] 0.0 constant_node_plugin
converged [False, False, False, False]
one_step initial cause1 by W [[0.2, 0.2], [0.8, 0.8]]
start cause1 by W [[0.5, 0.5], [0.5, 0.5]]
truth=0.5 for each cause/arm
cif_regimen[a0, one @ t=1] 0.32 constant_node_plugin
cif_regimen[a0, two @ t=1] 0.68 constant_node_plugin
cif_regimen[a1, one @ t=1] 0.68 constant_node_plugin
cif_regimen[a1, two @ t=1] 0.32 constant_node_plugin
ate_regimen[a1 vs a0, one @ t=1] 0.36 constant_node_plugin
ate_regimen[a1 vs a0, two @ t=1] -0.36 constant_node_plugin
converged [True, True, True, True]
```

Expected: the initial state preserves the 0.2/0.8 conditional proportions; cause risks remain 0.5 in either arm and contrasts remain zero. The iterative fit issues a convergence warning (relative score 0.18); the one-step fit reports convergence. Both emit the existing `constant_node_plugin` DataWarning, which says inference is withheld and “the point estimate stands.” That warning does not diagnose the destroyed conditional cause distribution.

The follow-up uses the default step_size=.001 and compares a correct propensity with a ratio-preserving initialization control. The control monkeypatch exists only in the probe process, is restored in finally, and edits no library file. Restoring the original conditional cause proportions recovers truth even with the wrong propensity; the existing DataWarning remains explicitly disclosed. Append the following code to the reproduction script above and run the same command:

```python
import warnings
original = HazardState.from_hazards.__func__
def preserve_ratios(cls, hazards, bounds, empty=None, full=None, node_bounds=None):
    state = original(cls, hazards, bounds, empty, full, node_bounds)
    if full is None:
        return state
    with np.errstate(divide='ignore'):
        held = np.log(hazards)
    logits = np.where(np.asarray(full)[None,...,None], held, state.logits)
    return cls(logits, full, node_bounds)
try:
    for corrected, correct_g in [(False,False),(False,True),(True,False)]:
        HazardState.from_hazards = classmethod(preserve_ratios if corrected else original)
        mechanism = (DecisionTreeClassifier(random_state=0) if correct_g
                     else DummyClassifier(strategy='prior'))
        with warnings.catch_warnings(record=True) as caught:
            fit = LTMLE({'a0':0,'a1':1}, n_folds=1, survival_model='hazard',
                targeting='one_step', outcome_learner=DecisionTreeClassifier(random_state=0),
                treatment_learner=mechanism, censoring_learner=DummyClassifier(strategy='prior')
                ).fit(data)  # default step_size=.001
        risks = [fit[f'cif_regimen[{a}, one @ t=1]'].psi for a in ['a0','a1']]
        print('preserve ratios', corrected, 'correct g', correct_g,
              'risks', np.round(risks, 8).tolist(),
              'converged', all(f.hazard.converged for f in fit.fits.values()),
              'warning classes', sorted({type(w.message).__name__ for w in caught}))
finally:
    HazardState.from_hazards = classmethod(original)
```

Additional observed output:

```text
preserve ratios False correct g False risks [0.32, 0.68] converged True warning classes ['DataWarning']
preserve ratios False correct g True risks [0.5, 0.5] converged True warning classes ['DataWarning']
preserve ratios True correct g False risks [0.5, 0.5] converged True warning classes ['DataWarning']
```

**Impact.** Competing-risk hazard fits with a full node/arm cell, especially correctly estimated cause hazards and misspecified treatment/censoring mechanisms. The demonstrated converged one-step point estimates have material bias despite a correct initial outcome fit; the iterative path can fail to converge. This is narrower than ordinary non-boundary survival fits, and no claim is made that the deliberately withheld intervals should be shown.

**Suggested fix.** Give full cells a finite event-only logit representation preserving their cause ratios, respecting zero-cause holds, and test full cells with multiple unequal cause probabilities and a wrong propensity mechanism.

**Related.** `docs/technical-reference/longitudinal-tmle.md:1224-1242` explicitly supports full cells and describes the deliberate inference hold; it does not document loss of the cause proportions. The `tests/unit/test_hazard_full_cells.py` witness has only one cause, so it cannot expose this defect. The positivity condition in the hazard section asks for positive survival only before the target horizon; the one-node witness satisfies that requirement. No corresponding limitation was found in scope-and-refusals, hard-stop-review, natural-extension-verdicts, or evidence.

---

### CDR-004: Dose-response lookup returns a different declared pair when doses are relatively close

- **Severity:** S2
- **Confidence:** confirmed
- **Area:** API
- **Component:** DoseResponseResult.estimate
- **Location:** `src/cleverly/estimators/dose_response.py:163-166`, `src/cleverly/dose_response.py:247-277`

**What is wrong.** `estimate(h,a0)` returns the first declared pair approximately equal under NumPy's default `isclose` tolerances. Distinct, accepted doses or bandwidths can therefore retrieve the same estimate object. Relative tolerance makes this more than a last-bit issue: doses 100000 and 100000.5 are treated as matching, though a bandwidth of 0.4 resolves materially different curve values.

**Why it is wrong.** The public method promises the estimate at the declared pair. Declarations require distinct doses and reject only parameter-name collisions after formatting to ten significant digits; these two doses have distinct names and separate fitted estimates. Exact membership should take precedence over approximate matching. A result accessor must not replace a requested estimand by another one based on the origin or units of its dose axis. This is an API identity defect; no statistical theory claim is required.

**Evidence.**

```python
for cell in self.pair_support:
    same = np.isclose(cell.bandwidth, h) and np.isclose(cell.dose, a0)
    if same and cell.stratum == stratum:
        return self.estimates[cell.name]
```

**Reproduction.** Command: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/cleverly-tmle/src /tmp/cdr-venv/bin/python /tmp/cdr-probes/dose_lookup.py`. The seeded fit uses 1,000 rows and takes about five seconds.

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.dummy import DummyClassifier
from cleverly.dose_response import DoseResponse, pair_name
from cleverly.estimators.dose_response import DoseResponseTMLE
rng=np.random.default_rng(7)
a=np.linspace(99998.,100003.,1000)
frame=pd.DataFrame({'A':a,'W':rng.normal(size=a.size),'Y':a-100000.+rng.normal(scale=.1,size=a.size)})
curve=DoseResponse(doses=(100000.,100000.5),bandwidths=(.4,),support=(99999.,100002.))
result=DoseResponseTMLE(curve,outcome_learner=LinearRegression(),treatment_learner=DummyClassifier(strategy='prior'),n_folds=2,fluctuation='linear',q_bounds=(-5,5),n_replicates=100,random_state=7).fit(frame,outcome='Y',treatment='A',covariates=['W'])
for dose in curve.doses:
    direct=result[pair_name(.4,dose)].psi
    looked_up=result.estimate(.4,dose).psi
    print('dose',dose,'direct',round(direct,6),'estimate()',round(looked_up,6))
print('same object?',result.estimate(.4,100000.5) is result[pair_name(.4,100000.)])

```

Observed, with no warnings:

```text
dose 100000.0 direct -0.003638 estimate() -0.003638
dose 100000.5 direct 0.513082 estimate() -0.003638
same object? True
```

Expected: `estimate(.4,100000.5).psi` equals the direct second-pair value `0.513082`; the final identity check is False.

The follow-up holds the outcome, covariate, dose spacing and bandwidth fixed while shifting only the dose coordinate origin. Fitted values agree to numerical precision; only numeric retrieval changes. Append the following code to the reproduction script above and run the same command:

```python
rng = np.random.default_rng(7)
base = np.linspace(-2.,3.,1000)
w = rng.normal(size=base.size)
y = base+rng.normal(scale=.1,size=base.size)
for origin in [0.,100000.]:
    data = pd.DataFrame({'A':base+origin,'W':w,'Y':y})
    declaration = DoseResponse(doses=(origin,origin+.5), bandwidths=(.4,),
                               support=(origin-1,origin+2))
    fit = DoseResponseTMLE(declaration, outcome_learner=LinearRegression(),
        treatment_learner=DummyClassifier(strategy='prior'), n_folds=2,
        fluctuation='linear', q_bounds=(-5,5), n_replicates=100, random_state=7
        ).fit(data,outcome='Y',treatment='A',covariates=['W'])
    print('origin', origin,
          'direct', [round(fit[pair_name(.4,d)].psi,9) for d in declaration.doses],
          'lookup', [round(fit.estimate(.4,d).psi,9) for d in declaration.doses])
```

Additional observed output:

```text
origin 0.0 direct [-0.003638037, 0.513082102] lookup [-0.003638037, 0.513082102]
origin 100000.0 direct [-0.003638037, 0.513082102] lookup [-0.003638037, -0.003638037]
```

**Impact.** Users retrieving declared pairs by numeric arguments receive the wrong point estimate, standard error, interval, and metadata. Direct dictionary lookup and the fitted estimator values are correct in this reproduction. The same issue affects sufficiently close bandwidths and any doses within the default tolerance; it can also accept an undeclared pair as though declared.

**Suggested fix.** Resolve exact declared pair keys first and require an unambiguous match if approximate lookup is retained at all.

**Related.** No known limit identified; separate from the kernel-smoothed estimand and its quadrature approximation.

---

### CDR-005: Nonlinear MSM solver reports an inferior local minimum as the least-squares projection

- **Severity:** S2
- **Confidence:** confirmed
- **Area:** EST
- **Component:** solve_projection; TMLE with a logit-link MSM
- **Location:** `src/cleverly/msm.py:9-24`, `src/cleverly/msm.py:1291-1309`, `src/cleverly/inference/influence.py:2586-2592`

**What is wrong.** The nonlinear projection solver initializes coefficients at zero and accepts convergence solely from the estimating-equation residual. It never compares the least-squares objective across distinct stationary points. In the exact eight-arm law below, a public logit MSM fit reports coefficients `[-0.83001974, 0.11355275]` with convergence and influence-curve inference, even though an explicit competing vector `[-3.8, 2.1]` has strictly smaller loss. The reported coefficient therefore is not the declared projection.

**Why it is wrong.** The module defines the target as

`beta0 = argmin_beta E[sum_a h(a,V) {E[Y(a)|V] - m(a,V;beta)}^2]`

and calls it the “best m-shaped summary” (`msm.py:9-24`); `docs/technical-reference/msm-projections.md:7-11` likewise promises the best approximation whether the working model fits or not. With a nonlinear mean such as expit(beta0+beta1*x), this objective need not be convex. A zero score, even at a strict local minimum with positive-definite Hessian, does not imply that the objective is globally minimized. Here all eight arm risks are known exactly and the model has no modifier, so its objective (up to the irrelevant factor eight) is simply `mean((q-expit(phi@beta))**2)`. At the returned beta it is `0.05335884431065423`; at the stated finite competitor it is `0.04413908911320811`. This strict inequality directly disproves the advertised argmin property without relying on an optimizer's claimed global convergence or on a statistical approximation. It is unnecessary to identify the global minimizer to establish that the reported point is not one. The source-defined target, rather than an external convergence theorem, is the contract used in this finding.

**Evidence.**

```python
# msm.py:1291-1309 (trimmed)
beta = np.zeros(phi.shape[2])
u, jacobian, relative = _projection_state(phi, h, q, w, mass, spec, beta)
while n_iter < max_iter and relative > tol:
    step = _newton_step(jacobian, u)
    length = 1.0
    while True:
        candidate = beta + length * step
        trial = _projection_state(phi, h, q, w, mass, spec, candidate)
        if trial[2] <= relative or length <= _MIN_STEP:
            break
        length *= 0.5
    # ... accept according to relative score, not the projection objective ...
return ProjectionFit(
    beta, jacobian, converged=bool(relative <= tol), n_iter=n_iter, score=float(relative)
)
```

**Reproduction.** Command: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/cleverly-tmle/src /tmp/cdr-venv/bin/python /tmp/cdr-probes/msm_local.py`. This is a deterministic finite-law sample of 1,600 rows with 100 observations in each of sixteen (arm,W) cells. The binary risks are exact cell proportions. The outcome tree is saturated, and the treatment probabilities are all exactly 1/8. Runtime was about five seconds.

```python
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.tree import DecisionTreeClassifier
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.msm import MSM,solve_projection
x=np.array([-3.,-1.4,.5,.6,1.,1.1,1.7,2.5])
q=np.array([.45,.37,.09,.15,.07,.16,.44,.80])
phi=np.column_stack([np.ones(8),x])
sol=solve_projection(phi[None,:,:],np.ones((1,8)),q[None,:],np.ones(1),link='logit')
other=np.array([-3.8,2.1])
loss=lambda b:float(np.mean((q-expit(phi@b))**2))
print('solver',sol.beta,sol.converged,sol.score,'loss',loss(sol.beta),'candidate loss',loss(other))
rows=[]
for a,p in enumerate(q):
    for w in [0,1]:
        rows.extend([(a,w,1)]*int(round(100*p))+[(a,w,0)]*int(round(100*(1-p))))
frame=pd.DataFrame(rows,columns=['A','W','Y'])
model=MSM(design=lambda a,w:np.column_stack([np.ones(len(w)),np.full(len(w),x[int(a)])]),terms=('intercept','dose'),design_kind='known',link='logit')
r=TMLE(msm=model,cross_fit=False,outcome_learner=DecisionTreeClassifier(random_state=0),treatment_learner=DummyClassifier(strategy='prior')).fit(frame,outcome='Y',treatment='A',covariates=['W']).single()
b=np.array([r['msm[intercept]'].psi,r['msm[dose]'].psi])
print('public',b,'loss',loss(b),'candidate loss',loss(other))
print(r.fluctuations['msm'].projection)
print([(k,v.inference) for k,v in r.estimates.items()])

```

Observed with no warnings:

```text
solver [-0.83001974  0.11355275] True 6.565409771732819e-13 loss 0.05335884431065423 candidate loss 0.04413908911320811
public [-0.83001974  0.11355275] loss 0.05335884431065423 candidate loss 0.04413908911320811
ProjectionFluctuation(beta=array([-0.83001974,  0.11355275]), trace=((1, 8.383560046513767e-17, 4.550045279232099e-17),), converged=True, failure=None, folds=())
[('msm[intercept]', 'influence_curve'), ('msm[dose]', 'influence_curve')]
```

Expected: the declared projection must have loss no greater than the explicit candidate's `0.04413908911320811`; otherwise the library must refuse or explicitly identify a different local-root target. Correct nuisance estimates and vanishing targeting scores do not repair an incorrect projection solve.

The follow-up independently differentiates the scalar loss and perturbs every risk by plus/minus .001. The returned Hessian is positive definite, so checking local curvature alone cannot repair selection of this root. The strict loss gap persists under these interior perturbations; none of this asserts a globally certified optimizer or measured coverage. Append the following code to the reproduction script above and run the same command:

```python
m = expit(phi@sol.beta)
slope = m*(1-m)
diagonal = slope**2 + (m-q)*slope*(1-2*m)
hessian = 2*phi.T@(diagonal[:,None]*phi)/len(q)
print('local Hessian eigenvalues:', np.round(np.linalg.eigvalsh(hessian),8).tolist())
for perturbation in [-.001,0.,.001]:
    shifted = q+perturbation
    check = solve_projection(phi[None,:,:], np.ones((1,8)), shifted[None,:],
                             np.ones(1), link='logit')
    gap = np.mean((shifted-expit(phi@check.beta))**2)-np.mean((shifted-expit(phi@other))**2)
    print('risk perturbation', perturbation, 'converged',check.converged,
          'loss gap to fixed competitor',round(float(gap),8))
```

Additional observed output:

```text
local Hessian eigenvalues: [0.05147776, 0.20321049]
risk perturbation -0.001 converged True loss gap to fixed competitor 0.00941568
risk perturbation 0.0 converged True loss gap to fixed competitor 0.00921976
risk perturbation 0.001 converged True loss gap to fixed competitor 0.00902176
```

**Impact.** Nonlinear MSM projections of misspecified working models. The demonstrated case uses the shipped logit link, no missingness, no clustering, no propensity truncation problem, and a full-rank fixed design. Both point coefficients and inference concern the wrong solution relative to the promised argmin target. The shared solver also serves longitudinal projections, but no separate longitudinal public reproduction was run. Identity-link projections are unaffected, and this finding does not claim every nonlinear projection has multiple minima.

**Suggested fix.** Distinguish score convergence from minimization of the declared objective. Objective-based search and multiple starts can expose this failure, but do not certify a global minimum for arbitrary nonlinear models. Impose sufficient restrictions or use a justified minimization strategy with explicit limits; refuse or explicitly change the target contract where the advertised projection cannot be established. Include a nonsaturated response with a strictly better competing coefficient vector in validation.

**Related.** No local-root, global-minimum, or unique-root restriction was found in the method page, scope-and-refusals, hard-stop-review, natural-extension-verdicts, or a search of the source/docs. The generic full-rank design check does not make a nonlinear least-squares objective convex. The projection Hessian correctly includes the curvature term; this defect concerns which root the solver selects.

---

### CDR-006: Missingness curves connect points in input order instead of sensitivity-parameter order

- **Severity:** S3
- **Confidence:** confirmed
- **Area:** PLOT
- **Component:** MissingnessTilt.plot / plotting.sensitivity
- **Location:** `src/cleverly/plotting/_sensitivity.py:75-90`, `src/cleverly/plotting/_sensitivity.py:429-451`, `src/cleverly/sensitivity/missingness.py:580-584`

**What is wrong.** A valid unordered gamma grid is drawn as a backtracking polyline. The plot joins the first value directly to a farther gamma and then returns to an intermediate gamma, so it can display two different interpolated estimates at the same x coordinate.

**Why it is wrong.** A sensitivity curve is a single-valued function of gamma. Guide-line segments must join adjacent gamma values. The public computation accepts a sequence and preserves its order; neither the data object nor the plotting routine sorts it. This is a plotting/data-order defect and requires no statistical theory claim.

**Evidence.**

```python
# missingness.py:580-584
grid = tuple(DEFAULT_GAMMA_GRID if gamma is None else (float(g) for g in gamma))
rows: list[dict[str, Any]] = []
for value in grid:
    for target in targets:
        ...
# plotting/_sensitivity.py:438-451
gamma = [float(value) for value in pick("gamma")]
psi = [float(value) for value in pick("psi")]
...
_points(axis, gamma, psi, lower, upper, level)
# plotting/_sensitivity.py:85
ax.plot(x, psi, color=color, linewidth=1.0, alpha=0.6, gid="cleverly-guide", zorder=2)
```

**Reproduction.** A minimal public data-object probe isolates plotting from nuisance fitting. The same input order is produced by `missingness_tilt(result, gamma=[0., 2., 1.])`. Run `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/workspace/cleverly-tmle/src MPLCONFIGDIR=/tmp/cdr-matplotlib /tmp/cdr-venv/bin/python /tmp/cdr-probes/unsorted_tilt.py`:

```python
import matplotlib
matplotlib.use("Agg")
from cleverly.sensitivity import MissingnessTilt

tilt = MissingnessTilt.build(
    {"gamma": [0., 2., 1.], "estimand": ["ate"] * 3,
     "is_mar": [True, False, False], "psi": [0.1, 0.4, 0.2],
     "ci_lower": [0.05, 0.35, 0.15], "ci_upper": [0.15, 0.45, 0.25]},
    backend="pandas", outcome="Y", n_missing=100, n=500, arm_gamma=None,
    level=.95, statuses=(("ate", "influence_curve"),),
    scales=(("ate", "difference"),),
)
fig = tilt.plot(estimand="ate")
line = next(a for a in fig.axes[0].lines if a.get_gid() == "cleverly-guide")
print("Guide x:", list(line.get_xdata()))
print("Guide y:", list(line.get_ydata()))
fig.savefig("/tmp/cdr-probes/unsorted_tilt.png", dpi=130, bbox_inches="tight")
```

Observed:

```text
Guide x: [np.float64(0.0), np.float64(2.0), np.float64(1.0)]
Guide y: [np.float64(0.1), np.float64(0.4), np.float64(0.2)]
```

Expected ordered vertices: x=[0,1,2], y=[.1,.2,.4]. The rendered image was inspected: the outgoing segment at gamma=1 lies at .25 while the plotted estimate there is .2, and the returning segment overlaps the same gamma region.

The follow-up reaches the plot through a new fitted 800-row missing-outcome analysis, without manually constructing the result object. Increasing and decreasing grids give the same geometric curve; the nonmonotone grid alone backtracks. Point estimates and their individual error bars remain correctly paired. Append the following code to the reproduction script above and run the same command:

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.sensitivity import missingness_tilt
rows = []
for arm in [0,1]:
    for w in [0,1]:
        rows += [(arm,w,1,1.)]*10 + [(arm,w,1,0.)]*90 + [(arm,w,0,np.nan)]*100
frame = pd.DataFrame(rows,columns=['A','W','D','Y'])
lr = lambda: LogisticRegression(C=np.inf,tol=1e-12,max_iter=500)
fit = TMLE(cross_fit=False,outcome_learner=lr(),treatment_learner=lr(),
    missingness_learner=lr(),estimands=('ey1',),simultaneous=False).fit(
        frame,outcome='Y',treatment='A',covariates=['W'],delta='D').single()
for grid in [[0.,2.,1.],[0.,1.,2.],[2.,1.,0.]]:
    figure = missingness_tilt(fit,grid).plot(estimand='ey1')
    guide = next(a for a in figure.axes[0].lines if a.get_gid()=='cleverly-guide')
    print('grid',grid,'guide x',guide.get_xdata().tolist(),
          'guide y',np.round(guide.get_ydata(),8).tolist())
```

Additional observed output:

```text
grid [0.0, 2.0, 1.0] guide x [0.0, 2.0, 1.0] guide y [0.1, 0.27542653, 0.16598466]
grid [0.0, 1.0, 2.0] guide x [0.0, 1.0, 2.0] guide y [0.1, 0.16598466, 0.27542653]
grid [2.0, 1.0, 0.0] guide x [2.0, 1.0, 0.0] guide y [0.27542653, 0.16598466, 0.1]
```

**Impact.** Users supplying a nonmonotone sensitivity grid receive a misleading curve shape even though the points themselves are correct. The ordinary default grid is sorted and is unaffected.

**Suggested fix.** Sort the selected rows by gamma before deriving every plotted array, retaining the pairing of estimates and interval endpoints.

**Related.** None. The stored `plots.ipynb` uses an ordered grid, so its displayed curve does not exhibit this defect.

---

### CDR-007: The unconditional Super Learner oracle guarantee does not hold for default regression stacking

- **Severity:** S4
- **Confidence:** confirmed
- **Area:** DOC
- **Component:** SuperLearner module documentation / regression meta-learner
- **Location:** `src/cleverly/learners/super_learner.py:3-8`, `src/cleverly/learners/super_learner.py:175-177`, `src/cleverly/learners/super_learner.py:475-484`, `src/cleverly/learners/super_learner.py:617-627`

**What is wrong.** The module promises that its ensemble is asymptotically at least as good as the best candidate. The default regression meta-learner fits nonnegative least squares without a sum-to-one constraint and then normalizes the weights. This normalization need not minimize squared error on the simplex and can select a uniformly much worse candidate, with a gap that persists as sample size grows. The implementation accurately describes its R-compatible normalized-NNLS algorithm; this finding concerns the unqualified guarantee, not the choice to implement that heuristic.

**Why it is wrong.** Consider the bounded law P(X=1)=P(X=2)=1/2, Y=X, with fixed candidates f1(X)=2X and f2(X)=X+0.1*I(X=2). The unique nonnegative least-squares solution is (0.5,0), with zero loss. Normalizing gives (1,0), so the ensemble has population MSE 2.5 versus 0.005 for f2. The same solution holds on any sample containing both support points; the probability of that event tends to one. This is a population counterexample, not a finite-sample failure of an asymptotic theorem.

The primary reference is van der Laan, Polley and Hubbard (2007), *Super Learner*, Working Paper 222, Section 3, Theorem 2, pp. 7–9, and Section 2.1. Its coefficient alpha_n explicitly minimizes cross-validated squared loss over the coefficient set; the theorem assumes bounded outcomes/predictors and a polynomial-size grid, with the following discussion extending to a bounded Euclidean coefficient set under Lipschitz continuity. The comparison to individual candidates requires that the combination class include them. Normalizing the minimizer without that constraint is not the required constrained minimization. The theorem and definitions were checked in the [primary-paper full-text mirror](https://www.academia.edu/84151603/Super_Learner); [author/institutional record](https://biostats.bepress.com/ucbbiostat/paper222/), DOI [10.2202/1544-6115.1309](https://doi.org/10.2202/1544-6115.1309). The institutional PDF itself returned HTTP 403.

**Evidence.**

```python
# Default regression method
if method == "auto":
    method = "nnloglik" if task == "classification" else "nnls"
# The optimizer omits the sum-to-one constraint, then changes the answer:
coefficients, _ = optimize.nnls(z * root[:, None], y * root)
total = coefficients.sum()
return np.asarray(coefficients / total, dtype=float)
```

**Reproduction.** Command: `source /tmp/cdr-probes/env.sh && python /tmp/cdr-probes/core_sl_nnls.py`. Python 3.13.5, n=100. Fixed predictions mean every OOF prediction is exactly the corresponding population function.

```python
import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin
from cleverly import SuperLearner

class Fixed(RegressorMixin, BaseEstimator):
    def __init__(self, scale=1., bump=0.):
        self.scale = scale
        self.bump = bump
    def fit(self, X, y, sample_weight=None):
        return self
    def predict(self, X):
        return self.scale * X[:, 0] + self.bump * (X[:, 0] == 2.)

x = np.tile([[1.], [2.]], (50, 1))
y = x[:, 0]
sl = SuperLearner(library=[('twice', Fixed(2., 0.)), ('near', Fixed(1., .1))],
                  task='regression', n_folds=5, random_state=1).fit(x, y)
print('weights:', sl.coef_.round(6).tolist())
print('candidate CV risks:', sl.cv_risk_.round(6).tolist())
print('ensemble CV risk:', round(sl.diagnostics_.ensemble_cv_risk, 6))
print('ensemble MSE:', round(float(np.mean((sl.predict(x) - y)**2)), 6))
```

Observed:

```text
weights: [1.0, 0.0]
candidate CV risks: [2.5, 0.005]
ensemble CV risk: 2.5
ensemble MSE: 2.5
```

Expected under the stated guarantee: asymptotic population risk no greater than 0.005. On this law the simplex risk minimum is f2 itself, with weights (0,1). Repeating the support does not change the population or fitted solution.

The follow-up uses a bounded noisy law: X is .2 or .4, and Y=X plus independent noise taking -.01 or .01. Both candidate functions and Y lie in [0,1], so clipping cannot explain the result. The population NNLS coefficients are (.5,0), then normalize to (1,0); risks are .1001 versus .0003 for the near candidate. The discrete learner is a control. Repeated sizes illustrate the same population argument rather than establishing an asymptotic result by simulation. Append the following code to the reproduction script above and run the same command:

```python
class BoundedFixed(RegressorMixin, BaseEstimator):
    def __init__(self,scale=1.,bump=0.):
        self.scale=scale
        self.bump=bump
    def fit(self,X,y,sample_weight=None):
        return self
    def predict(self,X):
        return self.scale*X[:,0]+self.bump*(X[:,0]==.4)
for n in [100,1000]:
    xx=np.tile([[.2],[.2],[.4],[.4]],(n//4,1))
    yy=xx[:,0]+np.tile([-.01,.01,-.01,.01],n//4)
    for method in ['auto','discrete']:
        fit=SuperLearner(library=[('twice',BoundedFixed(2.,0.)),
            ('near',BoundedFixed(1.,.02))],task='regression',meta_learner=method,
            clip=(0.,1.),n_folds=5,random_state=3).fit(xx,yy)
        print(n,method,'weights',np.round(fit.coef_,6).tolist(),
              'candidate risks',np.round(fit.cv_risk_,6).tolist(),
              'ensemble risk',round(fit.diagnostics_.ensemble_cv_risk,6))
```

Additional observed output:

```text
100 auto weights [1.0, 0.0] candidate risks [0.1001, 0.0003] ensemble risk 0.1001
100 discrete weights [0.0, 1.0] candidate risks [0.1001, 0.0003] ensemble risk 0.0003
1000 auto weights [1.0, 0.0] candidate risks [0.1001, 0.0003] ensemble risk 0.1001
1000 discrete weights [0.0, 1.0] candidate risks [0.1001, 0.0003] ensemble risk 0.0003
```

**Impact.** Users can incorrectly rely on the stated protection against an inferior nuisance learner when using the default regression ensemble. This establishes a false module-docstring guarantee, not a mistaken implementation of the documented normalized-NNLS algorithm or a wrong TMLE estimate/interval. The follow-up therefore classifies it S4 under the brief's misleading-docstring example. Qualifying the statement is a complete remedy; replacing the intentional algorithm is a separate design choice.

**Suggested fix.** Qualify the oracle statement to the CV-risk-minimizing procedures and explicitly state that normalized NNLS is a heuristic without this unconditional guarantee. If the guarantee is intended for the default, solve squared error with both nonnegativity and sum-to-one constraints, with a tested fallback.

**Related.** CDR-002 is separate fitted-state handling. No exception to the module's guarantee was found in its class documentation or the relevant learner/point-treatment documentation.

---

### CDR-008: Transforming a repeated longitudinal contrast discards its support provenance

- **Severity:** S4
- **Confidence:** confirmed
- **Area:** SUPPORT
- **Component:** transform_estimate; repeated LongitudinalResult.contrast
- **Location:** `src/cleverly/inference/results.py:345-358`, `src/cleverly/inference/results.py:427-447`, `src/cleverly/inference/influence.py:1305-1318`, `src/cleverly/_support.py:113-116`

**What is wrong.** The repeated-contrast transform path reconstructs each estimate without carrying its support record. It replaces the specific experimental-support explanation with “This estimate was built outside a classified fit,” even though the estimate came from a classified public fit. The false reason appears in the result and its serialized dictionary. Both the ordinary and transformed outputs in the witness remain experimental.

**Why it is wrong.** A transformation of the inference scale does not erase where the estimate came from. The ordinary `smooth_contrast` path explicitly combines support before attaching a transform (`src/cleverly/inference/results.py:265-270`), but the repeated path calls `transform_estimate`, whose `make_estimate` call omits `support=` and therefore takes `UNCLASSIFIED`. The identity transform proves this loss does not require any change in the estimand or inference. The built-in logit transform reproduces it too, so it is not a general refusal to trust user-supplied transforms. This is a provenance/reporting defect, not a claim that the unvalidated configuration should be labelled supported.

**Evidence.**

```python
# results.py:345-358 (selected arguments)
mapped = make_estimate(
    estimate.name,
    estimate.psi,
    slope * estimate.influence_curve,
    # n, cluster, scale, alpha, log_psi and covariance_rule are passed
    inference=estimate.inference,
    reference_df=estimate.reference_df,
    # support=estimate.support is omitted
)
return replace(mapped, transform=transform)
# influence.py:1318 and _support.py:114-116
support: Support = UNCLASSIFIED
UNCLASSIFIED = Support("experimental", "This estimate was built outside a classified fit.")
```

**Reproduction.** Run `source /tmp/cdr-probes/env.sh && python /tmp/cdr-recheck/core_transform_support_standalone.py`. This seeded n=600 public fit uses no test helpers and produced no warnings.

```python
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.inference import Transform
from cleverly.longitudinal import LTMLE

rng = np.random.default_rng(463)
n = 600
w = rng.binomial(1, .5, n)
a = rng.binomial(1, expit(-.2 + .4*w))
y = rng.binomial(1, expit(-.8 + .5*w + .7*a))
frame = pd.DataFrame({'W':w, 'A':a, 'Y':y})
result = LTMLE(
    {'never':0, 'always':1}, reference='never',
    outcome_learner=LogisticRegression(max_iter=1000),
    pseudo_learner=LinearRegression(),
    treatment_learner=LogisticRegression(max_iter=1000),
    n_folds=3, repeats=3, random_state=12, simultaneous=False,
).fit(frame, outcome='Y', treatment=['A'], baseline=['W'])
names = ['ey_regimen[always]', 'ey_regimen[never]']
mean = lambda p: (p[0] + p[1]) / 2
plain = result.contrast(mean, names, scale='level')
identity = Transform('identity', lambda x:x, lambda x:x, lambda x:1.)
mapped = result.contrast(mean, names, scale='level', transform=identity)
logit = result.contrast(mean, names, scale='level', transform=Transform.logit())
print('source:', result[names[0]].support.reason)
print('plain:', plain.support.reason)
print('identity:', mapped.support.reason)
print('built-in logit:', logit.support.reason)
print('serialized identity reason:', mapped.to_dict()['support_reason'])
np.testing.assert_equal((plain.psi,plain.variance,plain.ci), (mapped.psi,mapped.variance,mapped.ci))
print('identity point/variance/CI unchanged:', plain.psi, plain.variance, plain.ci)
```

Observed:

```text
source: No registered study covers this configuration. Nearest row: G06 (clustered-few-cluster-tmle), differing on splitting, dependence.
plain: No registered study covers this configuration. Nearest row: G06 (clustered-few-cluster-tmle), differing on splitting, dependence.
identity: This estimate was built outside a classified fit.
built-in logit: This estimate was built outside a classified fit.
serialized identity reason: This estimate was built outside a classified fit.
identity point/variance/CI unchanged: 0.460770362609334 0.00042088978697886936 (0.4205605281812983, 0.5009801970373697)
```

Expected: preserve the plain contrast's support provenance, or give an accurate transformation-specific restriction. The identity point, variance and confidence interval must remain unchanged; they already do.

**Impact.** Users of transformed contrasts on repeated longitudinal fits receive a wrong support explanation and lose provenance. This witness establishes no incorrect numerical estimate, interval, inference status or promotion to supported status. That limited impact is why the finding is S4.

**Suggested fix.** Carry the input support record when rebuilding the transformed estimate, consistent with the ordinary contrast path. If a transformation requires a different classification, preserve its origin and state the actual restriction. Check support reason/evidence alongside numerical equality in repeated-transform tests.

**Related.** None. This was found during the follow-up; it is separate from the MSM projection and missingness-inference findings.

---

## Coverage

| area | files or components reviewed in depth | skimmed | not reviewed |
| --- | --- | --- | --- |
| Estimators | Core arm/conditional/natural-course targets and clever covariates; selected `inference/influence.py`, full `delta.py` and `cluster.py`; score criteria and iterative targeting; nuisance `cross_fit_predictions`/`cross_fit_companion`; full `SuperLearner`; outcome-adaptive C-TMLE fold-specific design; selected DR correction/reduction paths; dose-response moments/quadrature/targeting/EIF and accessor; EP debiasing/final-stage/CV; IPSI mechanism terms/fold recursion; selected sequential pseudo-outcomes/weights/EIF, hazard state/conversion/targeting, and MSM projection/Jacobian | TMLE fit/preflight/scale/fold/estimate orchestration; crossfit fold origin/group policy and nuisance routing; selector C-TMLE selection/status paths; DR pooled/foldwise dispatch; longitudinal weights and MSM orchestration | Exhaustive estimator-option compositions; full SDR, separable and specialized intervention implementations; all nested third-party learner group routing; complete longitudinal estimator orchestration; independent proof of every estimator's asymptotic conditions |
| Validation and studies | Principal-stage traces for `tests/canonical/tmle3`, `tests/canonical/ltmle`, `tests/canonical/ltmle_survival`, `tests/canonical/ep_cate`, `tests/canonical/dose_response`: declarations, representative independently calculated truths, controls, property rules and committed artifacts; selected shared evidence inference/schema/performance/property rules and `test_method_evidence.py` recomputation | Support/inference registries, failure policies, score diagnostics; selected exact-law hazard and marginal-sensitivity test logic | Other registered study families; every inference-support row; complete failure-accounting optimizer; full refuter implementation; regeneration of any study |
| Sensitivity | Ordinary E-value formulas/conversions; OVB residual scale, DR Riesz norm, bias multiplier, ordinary score/benchmark/limit/robustness algebra; binary/continuous DVDS contributions and split isolation; missingness functional/interval/tipping routes; balance weighted moments/standardizers | Positivity/truncation routing; simulated-confounding latent/perturbation/calibration/refit paths; specialized E-value targets; OVB mechanism-stack/second-order routing | Exhaustive longitudinal/survival/separable/natural-effect/density/missing-treatment compositions; all plug-in mechanism derivatives; independent derivation and coverage calibration of every extension |
| Plots | Inference-status gate; forest ratio/difference scales and nulls; sensitivity point/curve flow; major policy/dose/longitudinal interval-versus-band distinctions; all 24 stored PNG outputs in 11 example notebooks; both new sensitivity probe figures | Weight/cumulative-cap distinctions; diagnostic/targeting/overlap/confounding/zipper implementations; palette-validation report and function tables | Full plotting option/backend matrix; notebook regeneration; quantitative accessibility remeasurement; every plotting module line by line |

The review used Python 3.13.5 and cleverly 0.2.1 from the pinned source. All seven original finding probes were rerun independently by the lead adjudicator; the new CDR-008 probe was also independently rerun. Three scoped existing-test runs produced **103 selected pre-existing test items passed**, with **5 explicit nonapplicable skips** and **41 deselected tests**: 72 core checks, 20 evidence checks, and 11 marginal-sensitivity checks. No full suite or registered study was run, and the library was not edited.

The initial 0.25-hour pass should be read as a rapid targeted review with deep checks on selected paths. Four fresh follow-up reviewers challenged the finding interpretations, coverage claims and core compositions. An additional mechanical recheck extracted every original published reproduction block from the report: all seven ran and matched their recorded stdout exactly. The same three existing-test selections again gave 72 passes, 20 passes/5 nonapplicable skips, and 11 passes/41 deselections. These repeats are not added as new coverage, and 103 test items are not 103 independent public estimator configurations or statistical validations.

The follow-up controls printed within each finding were separately executed, including a ratio-preserving hazard initialization, shifted dose coordinates, a bounded noisy NNLS law, and actual fitted unordered-grid plots. The original warnings and limitations remain stated. No Monte Carlo coverage experiment was performed. CDR-007's lower severity reflects the intentional documented algorithm and the narrow false-docstring claim; CDR-008 adds only a wrong support reason.

The public TMLE path received a deeper, still selected composition check in the follow-up. Fresh probes used explicit linear/logistic nuisances, n=424 with 61 unequal clusters, and n=613 for a three-arm MAR fit with active treatment and response truncation. They independently rebuilt Q/g/pi from training complements and observed-outcome masks, reconstructed each arm's full weighted EIF, summed curves within clusters, checked ATE/log-ratio derivatives and intervals, and refitted under Y'=-7+13Y with correspondingly transformed declared support. Perturbing only fold 0's outcomes left its initial nuisance predictions unchanged; this checks learner isolation, not invariance of intentionally validation-targeted predictions. A separate eight-cluster fit retained its t_6 reference under nonlinear and decreasing transforms. Deliberate one-iteration targeting failure produced a ConvergenceWarning and the documented experimental status.

These probes traced `estimators/tmle.py` public fitting, scaler, nuisance/targeting orchestration and estimate assembly; `_nuisance.py` masking, companion fitting and mechanism bounds; `fluctuation/submodel.py`, `iterative.py` and `_score.py`; original-unit EIF conversion; cluster variance; and transformed contrasts. Independently reconstructed scores and `scaled_var` thresholds agreed, including the weighted score-only D4 convention. Aggressive componentwise truncation was checked as implemented, not claimed to preserve causal coverage. The cross-fitted iid continuous MAR example was supported; the weighted/clustered and few-cluster examples were recorded as experimental. These are a handful of deliberate compositions with algebraic checks, not an exhaustive option grid or a fresh theory/coverage study.

The follow-up also independently checked committed-artifact arithmetic using NumPy/Pandas/SciPy without importing cleverly or its study verdict helpers:

| artifact check | TMLE | longitudinal | survival | EP | dose response | total |
| --- | --- | --- | --- | --- | --- | --- |
| primary performance cells: bias/coverage endpoints and displayed verdict conjunction | 34 | 10 | 16 | 3 | 27 | 90 |
| raw scalar property cells: Student and exact-binomial endpoints, replication uniqueness/counts | 10 | 28 | 48 | 72 | 9 | 167 |

All these reconstructed values agreed. The primary SE gate used the published bootstrap endpoints; those intervals were not independently regenerated. EP oracle and derived growth/rate cells without ordinary scalar endpoints are outside the 167. Six calibration-control pairs preserved estimates while multiplying SEs by 0.70, or preserved SEs while adding nonzero separately seeded noise. Such controls establish the instrument's response to those perturbations; they do not prove sensitivity to every possible production EIF error. The five selected artifact directories had no failure files, so the general worst-case missing-replication optimizer remains unaudited.

Exact binomial calculations illustrate the coverage gate's power: at a true coverage of .95, the probability of clearing the .90 floor with a 99% Clopper-Pearson lower endpoint is .84898 at 400 replications, .99774 at 800, and .99998 at 1,200. Thus 99% confidence is not a 99% pass probability. No familywise simultaneous guarantee was established. A conjunction of predeclared tolerance claims has an intersection-union structure, so absence of a generic Bonferroni adjustment alone is not a demonstrated defect; separate alternative passing routes need their own analysis.

The original shared-code recomputation catches artifact drift and verdict corruption, but can share an erroneous formula with publication. The independent 90/167 arithmetic checks reduce that common-code risk only for the endpoints and clauses they reconstruct. Neither effort reran estimators or external comparators, independently audited every truth, proved seed independence, or exercised every mutation/failure route. The support registry mapping, full refuter calibration, nested third-party learner routing, comprehensive sparse-fold/missingness/weight compositions and every method's primary-source conditions remain open coverage gaps. Primary-source access and version limitations stated below remain unchanged.

The 72 core checks ran the following from the library root with `PYTHONDONTWRITEBYTECODE=1` and the source on `PYTHONPATH`:

```bash
python -m pytest -q -p no:cacheprovider \
 tests/unit/test_influence_gateaux.py \
 tests/unit/test_crossfit_leakage.py \
 tests/unit/test_weighted_estimand.py::TestTheWeightedFitIsTheWeightedParameter \
 tests/unit/test_influence_gateaux_drtmle.py::TestTheCorrectedCurveIsTheGateauxDerivative
# 72 passed in 0.51s
```

For each of `canonical-tmle`, `canonical-ltmle`, `canonical-ltmle-survival`, `ep-cate`, and `dose-response`, the evidence run selected these node names from `tests/unit/test_method_evidence.py`: `TestArtifacts::test_published_summaries_are_recomputed_from_the_replication_rows`; `TestPublishedVerdicts::test_the_bias_and_coverage_intervals_are_the_rows_own`; `TestPublishedVerdicts::test_every_verdict_is_the_consequence_of_its_recorded_endpoints`; `TestPublishedVerdicts::test_paper_property_verdicts_are_recomputed_from_the_replication_rows`; and `TestPublishedVerdicts::test_no_property_row_publishes_another_row_s_verdict`. Result: **20 passed, 5 skipped in 25.26s**. Only the last test skipped, because these five studies declare no cross-fitting-overfitting cells. These checks recompute existing artifacts; they do not compare freshly rerun estimators with those artifacts.

```bash
python -m pytest -q -p no:cacheprovider tests/unit/test_marginal_sensitivity.py \
 -k 'dual_at_the_tau_quantile or weak_duality_any_quantile or binary_closed_form or tail_regression_trains'
# 11 passed, 41 deselected in 0.34s
```

Stored PNGs inspected visually were all under `docs/examples/`: ten from `plots.ipynb`, two from `point-treatment-tmle.ipynb`, three from `twins-causal-inference.ipynb`, two from `conditional-effects.ipynb`, and one each from `survey-nonresponse.ipynb`, `weekly-outcomes.ipynb`, `dose-response.ipynb`, `discharge-to-readmission.ipynb`, `collaborative-tmle.ipynb`, `cross-fitting.ipynb`, and `msm-projections.ipynb`. The stored missingness plots repeat CDR-001's fixed-gamma sampling-error claim. No notebook was rerun.

Primary-source checks were selective. Ordinary E-value formulas were compared with Mathur et al. (2018), *Website and R Package for Computing E-Values*, and indexed Table 2 of VanderWeele and Ding (2017); the latter PDF was not fully retrievable. OVB core formulas were checked against Chernozhukov et al., arXiv:2112.13398v5, Corollary 2/Equation (10) and Appendix F Equations (22)–(23), covering formulas common to that and the repository's newer cited version. DVDS was compared with the authors' simplified reference implementation, balance with Austin (2009), Section 3.2, Equations (1)–(2), and simulated-confounding primitives with the pinned DoWhy implementation. Author/reference implementation comparison is not an independent theorem proof. The finding-specific primary sources and direct derivations appear above.

## Areas that look sound

- **Core EIF and inference.** The executed finite-law derivatives agree with the exercised means, ATE/ATT/ATC, natural-course, PAR/PAF and RR/OR curves, including weighted-law perturbations and a wrong-clever-weight control. ATT/ATC retain the random conditioning-population term. Log risk-ratio and log odds-ratio gradients use the correct denominators and intervals invert the stated inference scale. Cluster variance sums row contributions within clusters and applies `J * sample_variance(cluster_sums) / n**2`, reducing to the iid rule for singleton clusters.
- **Nuisance isolation and corrections.** Inspected nuisance loops fit on training complements and reuse those models for held-out/companion predictions; the executed cluster-leakage tests passed. Outcome-adaptive C-TMLE constructs each fold's propensity design from one training-only outcome model. The inspected complete-data DR correction is `D* - D_g - D_Q`; exact-law derivative tests pass at their stated saturated one-wrong limits. These checks do not prove adaptive-nuisance rate conditions or all compositions.
- **Selected specialized algebra.** Dose-response equivalent-kernel moments reproduce constants and linear functions, and observed/quadrature predictions share the targeted fluctuation. IPSI's binary and categorical mechanism terms agree with direct differentiation. EP debiasing/final-stage equations and inner nuisance refits were consistent with their stated construction; EP curve intervals are not claimed. Inspected sequential survival pseudo-outcomes retain absorbing events and all-cause survival. The MSM Hessian includes the necessary link-curvature term; CDR-005 concerns selecting the wrong root, not that derivative.
- **Sensitivity and plot components.** Ordinary E-values invert protective ratios and return one for a confidence interval crossing the null. Inspected OVB paths use the DR Riesz norm, reject nonpositive norm estimates, and retain `cf_d/(1-cf_d)` and the source's benchmark directions. Selected DVDS independent LP/dual and split-isolation checks pass; its gamma-one AIPW convention is documented. Common plotting gates respect withheld inference; inspected forest/CATE outputs explain omissions, and policy/dose/weekly/MSM figures distinguish pointwise intervals from simultaneous bands. These statements exclude the two reported sensitivity-plot defects and do not certify every registry decision.

The following five-study review traced each family from declaration and law through representative truths, selected active controls and verdict machinery. It did not independently rederive every scenario, truth, comparator or property row. Independent numerical checks generated no new fitted study replications; the largest new integration grid was 8,000 points.

- **Ordinary point-treatment TMLE (`tests/canonical/tmle3`).** `tests/studies/canonical_tmle.py:156-187` integrates arm means, ATT/ATC with the correct treatment-population weights, observed mean, PAR/PAF, marginal RR and marginal OR. The continuous sampler at lines 143-153 uses Beta draws with exactly its declared mean rather than clipping Gaussian outcomes. Independently integrating the binary logistic-normal law with 80 Hermite nodes gave risks 0.376428386123 and 0.562652611068 and ATE 0.186224224945. The committed Sobol truths differ by 9.86e-8, -1.63e-7, and -2.62e-7 respectively; RR/OR discrepancies are 8.24e-7/2.31e-6, negligible against study margins. The double-robustness law's contrast is analytically `2 + .7 W1 - .5 I(W2 > 0)`, hence ATE 1.75; the committed truth is 1.749999472878. `canonical_properties.py:107-142` bounds the treatment logit while preserving that contrast; its deterministic nonconstant-contrast witness guards against an accidentally correct main-effects learner. The both-wrong control is clearly active: bias -0.292615, 99% interval [-0.301726, -0.283503], versus margin 0.030587. All 12 property rows pass their declared instruments, including one control. No independent efficiency-bound claim is made by its historically named `root_n_and_efficiency` family.

- **End-of-study longitudinal TMLE (`tests/canonical/ltmle`).** The declaration fits oracle treatment/censoring mechanisms in the canonical comparison and separately evaluates learned, saturated, or deliberately wrong nuisances on the finite law. `tests/discrete_law_longitudinal.py:388-435` forms the intervention g-formula by conditioning on uncensoring; its dynamic arms are separately represented as cell indices and dataframe callables. Independent enumeration of the declared conditional probabilities gives means 0.46875 (never), 0.625 (always), and 0.4375 (treat-if-L2), exactly the declared values and raw property contrast truths 0.15625 and -0.03125. `ltmle_properties.py:109-154` constructs a confounded null with a real L2 effect; both contrasted marginal means agree without collapsing the longitudinal history. Active controls include dynamic both-wrong bias interval [0.014639, 0.018833] outside margin 0.007039 and static both-wrong [-0.028818, -0.020129] outside 0.014584. The untargeted controls fail their own bias margins. Their least paired displacement is 0.390938 SD, exceeding 0.25. The shared necessity rule at `property_verdicts.py:1246-1270` correctly takes the minimum over parameters rather than letting one large displacement mask an inert control. The dynamic noise control's empirical-efficiency interval [1.350224, 1.451328] exceeds 1.10; its shrunken-SE interval [0.668853, 0.718582] is below 0.93. All 32 property rows, including 11 controls, satisfy their declared instruments.

- **Survival-curve longitudinal TMLE (`tests/canonical/ltmle_survival`).** The primary truth at `canonical_ltmle_survival.py:190-232` uses `h1 + (1-h1) h2`; dynamic integration splits at L2=0 so a quadrature panel never crosses the treatment discontinuity. The discrete property law respects the same absorbing-event recursion. Independent enumeration gives horizon-two risks 0.78125 (never), 0.7578125 (always), and 0.71875 (continue-if-L2), exactly matching its truths. `ltmle_survival_properties.py:242-290` distinguishes the untargeted survival recursion from the deliberately wrong survivor-only terminal analysis. The latter has bias -0.147649, interval [-0.152272, -0.143027] versus margin 0.015517, and displacement 3.683951 SD. Thus this control does not vanish at the law. The dynamic horizon-two noise control has efficiency interval [1.415445, 1.470690]; its shrunken-SE ratio interval is [0.663608, 0.689361]. Of 54 property rows, 53 satisfy their rules and the all-reported simultaneous-band row fails. `docs/technical-reference/method-evidence/ordinary-survival-curve-longitudinal-tmle.md:175-185` explicitly publishes coverage 0.9214 with interval [0.9140, 0.9283], the `reporting` policy, and owner `band-finite-sample`. This is a known finite-sample limit, not a falsely green verdict.

- **EP CATE (`tests/canonical/ep_cate`).** `tests/studies/ep_cate.py:271-361` uses the same covariate law for training and fixed ISE points, an explicit conditional contrast, and symmetric truncated noise whose conditional mean is zero. The independent oracle pseudo-outcome at lines 450-458 is `tau(W) + [A/g - (1-A)/(1-g)] (Y-mu(A,W))`. The scheduled-curve gate concerns paired log ISE against the oracle learner; it does not claim pointwise intervals. Fixed projection truth comes from the uniform-covariate law in `conditional_projection.py:287-374`. An independent 20^3 Legendre calculation with analytic Gram diag(1,1/3,1/3) yields coefficients 0.071478080328, 0.110075717260, and 0.085486696377, within 6e-15 of committed truths. The two misspecified T-learner controls have one-sided log-ISE-ratio lower bounds 2.894463 and 3.038473, well above log(3)=1.098612. `ep_cate_properties.py:87-106` forms those ratios from the same replicate's oracle and fitted-learner errors, and applies separate positive/control directions. Its 143 rows include diagnostic quantities; they must not be called 143 inferential claims. There are 19 positive rows and two active controls. `ep.py:563-655` labels CV-selected sizes and unsupported compositions experimental and states that the curve has no interval.

- **Smoothed dose response (`tests/canonical/dose_response`).** The sampler and curve law in `dose_response_law.py:1-181` target a kernel-smoothed curve on [0,5], not an unsmoothed point-dose mean. Independent calculation of Epanechnikov moments `mu_j=integral u^j K(u) du` and local-linear weight `K(u)(mu_2-mu_1 u)/(mu_0 mu_2-mu_1^2)` confirms an interior and two boundary truths: (h,a)=(1,2.5): 0.585339520852; (.5,.25): 0.258084127468; (1.5,4.75): 0.369157620049. Each agrees within 7e-16 with committed truths without importing the implementation's kernel. The both-wrong control bias interval [0.037933, 0.040463] lies far outside its 0.003464 margin. The separately gated targeting gains are 3.338014 and 2.651548, both above 1.5, so an outcome-correct positive alone is not being mistaken for evidence that targeting works. The shrunken-SE ratio interval [0.690512, 0.718514] and noisy empirical-efficiency interval [1.391674, 1.447885] fail calibration in their intended directions. Joint coverage of pointwise intervals is 0.679375, with upper bound 0.692768 below 0.95. All nine property rows satisfy their declared roles (three positives, four controls, two diagnostics). The docs explicitly disclose the outcome-wrong/density-declared arm as a gain claim, not a fully correct-density double-robustness positive.

The inspected shared verdict paths do meaningful recomputation within these limits. `schema.py:145-176` validates finite estimates, ordered intervals and coverage indicators against each row's own interval and truth. `performance.py:172-236` computes standardized-bias equivalence, an exact Clopper-Pearson lower coverage bound and a bootstrap SE-ratio interval; the positive verdict is their conjunction except for declared point-only cells. `test_method_evidence.py:723-751` reconstructs Student and binomial endpoints, lines 754-791 reconstruct verdicts from endpoints and failure accounting, and lines 887-903 compare raw-property-row summaries with published tables. Shared calibration controls at `property_verdicts.py:886-953` change SEs or add independently seeded bound-scale noise and rebuild interval columns; they do not merely alter stored verdicts. The broad 90% coverage floor and 0.25-SD bias margin are explicitly declared, with tighter calibration gates distinguished. They support those tolerance claims rather than exact 95% coverage; no new defect was inferred from their breadth alone.


Support classification is deliberately coarser than the simulation design for many methods. The sampled code attaches measured learner/n limits separately; `OPTION_ALLOWLIST` explicitly excludes most learner tuning and seeds from keys. For EP and dose response the specialized measured registries are correctly exempted from ordinary point-support rows (`_support_rows.py:5170-5193`). This audit did not establish a configuration receiving unsupported inference that was not already disclosed as a limitation.


Known or disproved candidates were excluded: weighted score thresholds use the documented separate convention; shared density-bin edges are explicitly recorded; C-TMLE selector inference restrictions and DR-TMLE adaptive/one-wrong-nuisance limits are documented. The survival study's failed all-parameter band remains visibly failed and was not relabelled as a defect in verdict computation.

## Open questions

Q1. The dose-response oracle says “The implementation never enters this module” (`tests/studies/dose_response_law.py:29`) but imports and calls the shipped `equivalent_kernel` (lines 40, 163, 238, 270); the second-quadrature test imports the same helper (`tests/unit/test_dose_response_design.py:24,67`). The present truths independently checked correctly, and separate kernel moment tests provide protection, so this is not submitted as a substantive defect. Would maintainers prefer an independently implemented kernel for the truth/bound instrument, or a narrower statement explaining the shared target-definition dependency? This is an independence/wording question, not a claim that existing dose-response estimates or verdicts are wrong.


Q2. Is the claim that adding replications cannot lose a verdict intended only for fixed empirical summaries? `docs/technical-reference/method-evidence/how-to-read.md:27-30` and `tests/unit/test_evidence_framework.py:593-605` use unconditional wording, while the tests hold empirical bias/SD or coverage rates fixed. It is not a sample-path guarantee: the 99% Clopper-Pearson lower bound passes .90 for 376/400 covered replications but fails after adding one miss (376/401). This is a wording clarification, not a finding that the coverage rule or a published verdict is wrong. For a property strictly inside its margin, increasing replication count can establish it with probability tending to one while a realized verdict can still change either way.

```python
from scipy.stats import beta
for n, covered in [(400,376),(401,376)]:
    lower = beta.ppf(.005, covered, n-covered+1)
    print(n, covered, lower, lower >= .90)
```

```text
400 376 0.9025959242204717 True
401 376 0.8997982245735395 False
```
