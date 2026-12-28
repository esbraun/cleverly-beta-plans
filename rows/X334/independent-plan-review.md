# X334 independent plan review

**Verdict — Do not implement rev 8 as written.** The change of interval is feasible, but the justification and validation of the added variance need another pass. There is also a supported case with a coverage ceiling below .87.

**3 blockers · 4 majors · 2 minors**

## Findings

### B1 — Blocker — A supported contrast can have coverage below .87

**Plan §§2a.2, 2a.3, 3.2, T9. Confidence high.**

The zero-spread exception preserves a failure that the added variance cannot see.

Consider a randomized treatment with probability .5, 4,000 patients, and a contraindication affecting .05% of the population. Compare treating everyone with treating everyone except patients with the contraindication. Outside that group the outcome risk is .5 under either treatment. Inside it the risks are .7 and .3. The true absolute contrast is .0002.

The probability that the sample contains no contraindicated patient is

\[
(1-.0005)^{4000}=.13526761.
\]

On that event the policies coincide on every observed row. The difference curve is zero, both groups have zero mass, and the plan retains MOVER.

I reproduced three such fits using the package, with an observed covariate taking two ordinary values and the contraindication represented by a third, absent value.

| Treated observations | Treated risk | Label | Package interval |
|---:|---:|---|---|
| 2,000 | .50 | supported, T19 | (0, 0) |
| 2,000 | .47 | supported, T19 | ±.0001151254 |
| 1,800 | .46 | supported, T19 | ±.0001705322 |

All miss .0002. All have a zero difference variance and a p-value of 1.

There is a useful analytic check here. With constant nuisance learners on the observed population, restrict attention to 1,800–2,200 treated patients and a treated proportion between .46 and .54. The arm SE is below .012. At correlation 1 the MOVER half-width is the absolute difference of the arm's two logit half-widths. Its maximum over that rectangle is below .000178. Hoeffding bounds give the following upper bound on coverage under the corresponding intercept-only calculation:

\[
1-.9995^{4000}
 \left(1-2e^{-20}-2e^{-5.76}\right)
=.865585.
\]

The package fits verify the route and the arithmetic at the boundary and interior of that calculation. This is an analytic bound with package witnesses, not a Monte Carlo estimate of package coverage.

The prevalence is unusual but plausible for a contraindication or a rare genetic subgroup. The plan acknowledges the weakness below 25 deciding rows. T9 nevertheless makes preserving an especially bad instance a requirement.

**Smallest fix:** distinguish identical policies by construction from policies that happen to coincide on the sample. For the latter, qualify the inference as experimental when there is no observed disagreement. If unchanged support labels are mandatory, explicitly exclude this case from the coverage claim and add a failing coverage control before accepting that decision.

### B2 — Blocker — The maximum reach is not an exact upper limit for a heterogeneous group

**Plan §2, “The added variance: the reach” and “Why this form”. `hidden_variance.py:4–10`. Confidence high.**

The zero-event binomial calculation is valid for a specified collection of independent trials with a common risk. It does not imply the claimed bound for a weighted sum of differing risks.

Here is a deliberately constructed example that isolates the error. Take 100 followers with masses \(1/i\), a common mechanism, no observed events, and true conditional risks

\[
p_i=\max(1-.185i,0),\quad i=1,\ldots,100.
\]

Use these very risks as the predictions. The prediction order is therefore correct. I passed both the node-weight and prediction cuts to the reference.

| Quantity | Value |
|---|---:|
| Probability of observing no events | .02600398 |
| True weighted event total, before division by \(n\) | 1.35833333 |
| Largest reach, before division by \(n\) | 1.29726341 |

The true total exceeds the purported upper limit on an event having probability greater than .025. The predictions do not rescue it. The example even grants the procedure zero residual subtraction.

This is a counterexample to the stated exact-bound argument. It does not establish that every resulting two-sided interval undercovers.

**Smallest fix:** limit the exact statement to the homogeneous binomial calculation. Describe the maximum over cuts as a proposed empirical correction. If an actual bound is required, derive it for the weighted heterogeneous functional and validate that bound separately.

### B3 — Blocker — The longitudinal decomposition does not justify adding the group variances independently

**Plan §2, “Groups”, “The reach”, and the paragraph defining \(V\). Confidence high.**

Independence across patients does not make the different groups contributed by a single patient independent.

Consider two sequential binary decisions, with no intermediate covariates, and independent observed assignments with probability .5 at both nodes. Compare policies whose probabilities of treatment are \((.8,.2)\) and \((.4,.4)\).

On the observed path \((1,1)\), both policies have path probability .16. Their final outcome residual therefore has coefficient zero in the difference curve.

The plan's decomposition gives these path-probability contributions:

| Group | Signed contribution |
|---|---:|
| First-node difference followed by the first policy | \((.8-.4)\times.2=.08\) |
| Common first-node share followed by the second-node difference | \(.4\times(.2-.4)=-.08\) |

After division by the observed path probability .25, the two residual coefficients are +.32 and −.32.

The squared coefficient of the sum is zero. The sum of squared coefficients is .2048. That difference is a covariance term involving the very same terminal outcome.

The decomposition of the **mean** by a common prefix can be useful. It does not establish the variance decomposition in the plan. Nor does it establish that subtracting each group's \(V\) separately credits the right amount of variance already present in the contrast curve.

These are ordinary stochastic regimens, with no extreme probabilities.

**Smallest fix:** define the residual contribution at the patient and outcome-node level, combine its signed loadings before deciding which variance is already represented, and derive how overlapping hidden components should be combined. Add this cancellation example to T11. A study cell with both policies stochastic and different at both nodes is needed.

## Major findings

### M1 — Major — The reference is not an implementation of the stated general correction

**`evidence/hidden_variance.py:4–24`, plan §§2, 3.6, T11. Confidence high.**

There are four material differences.

| Input | Reference behavior | Plan behavior |
|---|---|---|
| 100 followers, all outcomes .3 | Reach 1 | Reach \(.7[1-.025^{1/100}]=.0253517\) |
| Bounded outcomes .2 and .3 mixed | Neither value is counted | The whole cut is not constant |
| Fit with alpha other than .05 | Uses .025 and 1.959964 | Uses the fit's alpha and quantile |
| Longitudinal group with intermediate residuals | Uses `W*resid` | Uses the sum of the partially weighted residuals |

The first discrepancy is directly reproducible. The reference returns an added variance of approximately .2603 instead of .0001673 for the constant-.3 example with zero residuals.

For the last discrepancy, with 100 equal followers and no events, the reference adds .0003414455 when the final residual is zero. A group residual vector alternating ±.2 has \(V=.0004\), sufficient to remove that addition entirely. The reference's documented arguments cannot represent an intermediate residual on a patient who is no longer a follower.

There is also a scope issue. `influence.py:259` explicitly gives continuous outcomes no parameter bounds, even with declared outcome bounds. The ordinary point-estimator route therefore cannot deliver T11's constant-.3 example through MOVER eligibility.

**Smallest fix:** make the reference accept the complete per-unit group residual, alpha, and general outcome values. Either identify an actual eligible bounded nonbinary builder or classify the .3 example as a helper-level test. Use the same general reference in the longitudinal evidence.

### M2 — Major — The prediction-cut evidence uses a different prediction from the proposed implementation

**Plan §§2, 2a.3, 5. `pilot_reach.py`, `pilot_ties.py`, `pilot_follow.py`, `reach.py`. Confidence high.**

The third set of cuts is important precisely when the order of predictions matters. Several pilots substitute observed cell proportions for the fit's initial predictions.

For example, `pilot_ties.py` fits an interaction logistic learner with a continuous noise covariate. Its added-variance calculation subsequently uses a cellwise group mean, with .5 for an empty cell. Every patient in a cell receives the same substituted prediction.

In the proposed implementation, the logistic learner can distinguish patients within the same cell, including patients with no observed event. The cuts and the number of followers at each cut change. A cross-fitted prediction can differ further.

This matters to the reported recovery from .790 to .996 in `tied_parts`. The experiment establishes that the substituted ordering is useful. It does not establish that the specified ordering gives that recovery.

A concrete illustration is three equally weighted followers with outcomes \(0,1,0\). A prediction tie gives no all-zero lower prefix. Predictions ordered as .01, .02, .03 give a prefix of one zero. Reordering the middle event to the highest prediction gives a prefix of two zeros.

**Smallest fix:** extract the actual pretreatment-targeting predictions and mechanisms from the package for a handful of the existing pilot fixtures. Compare the complete selected cuts, \(V\), added SE, and interval against the surrogate calculation. Add at least one cross-fitted tied-parts fixture.

### M3 — Major — The claimed first-order argument needs additional conditions

**Plan §2, “What follows”, items 2 and 5. Confidence high.**

Three conditions are missing.

- A fixed-share cut with structural outcome risk zero remains hidden with probability one. The claimed exponential disappearance of hidden cuts is false without requiring a positive chance of another outcome.
- For continuous weights, the highest cut has mass proportional to the maximum weight divided by \(n\). This is not universally \(O(1/n)\). For example, normalized inverse-probability or observation weights with a Pareto tail of exponent 3 have a maximum of order \(n^{1/3}\), despite a finite second moment.
- The prediction-cut argument needs conditions on the fitted order. A prediction derived on the same outcomes can select all observed zeros first. The usual calculation for a fixed subset cannot simply be applied after that selection.

A structural-zero group can also have \(V=0\) forever, contradicting the claim that \(V\) eventually exceeds the correction. Its reach may still be negligible on the overall first-order scale. That requires a different argument.

**Smallest fix:** state sufficient conditions concerning positivity, weight tails, follower counts, prediction fitting, and nondegeneracy of the contrast. Prove the weaker result actually needed, that the added variance is negligible relative to the relevant first-order variance under those conditions.

### M4 — Major — The registered-study audit can miss changed verdicts

**Plan §5, “Registered studies”, and §§2a.4, 8. Confidence high.**

The audit proposes refitting when a side expects fewer than ten outcomes of the rarer kind. The correction operates on ordered subsets within a group, not just a whole side.

For example, a policy contrast can have 100 expected events in a common, lightly weighted portion and 1.8 in a heavily weighted portion. The side exceeds the proposed refit threshold by a factor of ten and can still frequently receive the correction. That is the motivation for the first and second cut sets.

The plan also acknowledges that the correction cannot be reconstructed from committed columns. A newly excessive interval can change a coverage ceiling, length gate or power verdict. Containment of Wald does not settle those gates.

There is an additional distinction: the proposed rule contains Wald, but it need not contain the old MOVER interval. The rare-tilt probe below provides a concrete example.

**Smallest fix:** refit every affected study group with a two-sided coverage gate, length gate, power gate or rejection gate unless absence of the correction can be established from its design. Perform that inventory before implementation. State explicitly whether a confirmed regression in an existing supported study blocks the merge.

## Minor findings

### m1 — Minor — The 99% reach ratio assumes a 95% fit

**Plan §2, “What follows”, item 5. Confidence high.**

For large \(m\), the stated ratio is

\[
\frac{z_{.995}}{z_{1-\alpha/2}}
\frac{\log(\alpha/2)}{\log(.005)}.
\]

I get .9150 for a 95% fit, .8854 for a 90% fit, and .8735 for an 80% fit.

**Smallest fix:** qualify the .91 statement with the original 95% level, and test a nondefault alpha.

### m2 — Minor — The sharing and numerical equality conventions are incomplete

**Plan introduction, §§1, 3.2, T8–T10. `hidden_variance.py:8,15`. Confidence high.**

The stated routing rule has two exceptions that belong in its public definition: negligible difference variance and missing records. The helper also discards mass at or below \(10^{-12}\), and `np.isclose` retains its default absolute tolerance of \(10^{-8}\) despite the explicit relative tolerance.

Consequently, a positive weight can count for sharing while the corresponding group contributes nothing to the correction. Distinct small weights or predictions can be coalesced. Some of these extreme inputs are contrived, but near-natural-course tilts are an intended use.

T8 tests .29 and .31, without testing equality at .30. T10 specifies replacement of components without addressing whether the added variance, computed earlier by `with_components`, is now stale.

**Smallest fix:** specify the numerical conventions separately, test equality and adjacent floating-point values at the thresholds, and ensure replacing components cannot retain a supplement computed from unrelated records.

## Checks with no finding

| Check | Result |
|---|---|
| Feasibility of switching to skew-widened t | **No finding.** The existing package machinery can supply the proposed interval. |
| Cross-moment identity | **No finding.** The cubic expansion is correct. Marginal arm information and correlation generally do not determine the third moment of the difference. |
| Skew sign and Wald containment | **No finding** for the eligible skew branch with a finite reference and the same or larger SE. |
| Monotonicity of the skew limits | **No finding** with fixed variance and acceleration. |
| Common-prefix decomposition of policy means | **No finding** under the appropriate intervention and observation assumptions. The variance claim is separate, as discussed in B3. |
| Unchanged static MOVER arithmetic | **No finding** on the fit checked. |
| Coverage and tail gate count thresholds | **No finding.** Independently calculated below. |
| Main new-study stop conditions | **No finding** for the explicitly named no-merge cells. The treatment of an existing-study regression remains incomplete. |

### Independent feasibility and unchanged-fit checks

I used 4,000 rows with known treatment chance .5 and 90 treated events against 16 untreated events, with 2,000 observations per arm. These are fixed counts, chosen to expose the mechanism without running a simulation.

For odds times 2 against the natural course, the package gave a supported T31.incremental estimate of .0061666667.

| Interval | Lower | Upper |
|---|---:|---:|
| Existing MOVER | .0050664161 | .0086838724 |
| Existing skew-widened t applied to the difference | .0045098574 | .0078976232 |

The Wald half-width was .00164835. MOVER's lower half-width was .00110025. The skew rule's lower half-width was .00165681. The proposed switch repairs the short side on this input.

For the fitted-mechanism static ATE on the same counts, the package returned `supported`, estimate .037, and interval

```
(0.02732326447970585, 0.04749187944886309)
```

The bytes of its existing interval and those obtained by directly taking the retained `_mover_interval` branch were identical. This checks the proposed retained arithmetic. There is no post-change implementation against which to conduct a genuine end-to-end before/after comparison.

### Gate arithmetic

I evaluated the beta quantiles on either side of the proposed boundaries.

| Successes or misses out of 4,000 | Relevant 99% endpoint | Result |
|---:|---:|---|
| 3,723 covered | lower .91976271 | Fail |
| 3,724 covered | lower .92002966 | Pass floor |
| 3,895 covered | upper .97981923 | Pass ceiling |
| 3,896 covered | upper .98003870 | Fail |
| 193 misses on a side | lower .03993974 | Pass |
| 194 misses on a side | lower .04016803 | Fail |

These gates can pass and fail at the stated counts. I could not verify the joint pass probability, the paired skew-control gates, or the length-control predictions from these calculations alone.

### Routes inspected

I traced the existing component construction in point TMLE, longitudinal estimation, two-phase reconstruction, tilt targeting and user contrasts. I also inspected the interval reference, omitted-variable endpoint calculation, covariance construction, and inversion grid.

The proposed split is compatible with the existing MOVER eligibility checks. The inversion grid currently reads `_default_std_error()` separately from the interval machinery, so the implementation must update both readers of the supplemented spread.

The important unverified routes are longitudinal replay, mixed node types, non-discrete treatments, cross-fitted prediction records, two-phase weights, survival endpoints, and the simultaneous-band standardization. The plan names several of these but the reference cannot execute their complete correction. I found no additional ordinary component constructor that clearly bypasses the proposed split.

## Limits of this review

I did not run a test suite or a study. I did not rerun the supplied simulation programs. I used short deterministic fits, direct calls to the reference, and probability calculations.

The coverage calculation in B1 concerns an extreme but plausible sparse subgroup, already within a weakness acknowledged by the plan. I did not establish a new package coverage failure below .92 for a law with more than 25 observed deciding rows. The heterogeneous counterexample in B2 attacks the claimed mathematical guarantee and is deliberately constructed.

I could not verify post-change serialization, support stamps, bootstrap notes, covariance matrices, simultaneous bands, performance, or actual regression-test results. No implementation of those changes exists yet.

## Reproducibility

### Commits read

- Library — `0c2e4d0b10d18cfe5c62e57d4531848690a5d936`
- Plan and permitted evidence — `3edd4ebb96d7598aec95187cb7f1eb19503eb912`, rev 8

I verified the library HEAD and compared the selected plan checkout against the requested commit. The latter comparison exited 0.

### Tools and commands

I used one persistent Bash shell through the shell execution and session-input tools. No app, connector, browser, `gh`, other agent, test runner or study runner was used. All working files and downloaded dependencies were under `/dev/shm`.

The following is the short-form command inventory. Repeated reads, output truncation with `head` and `tail`, and equivalent successive edits of the probes are consolidated.

```bash
bash --norc --noprofile
unset HISTFILE
export TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 0c2e4d0b10d18cfe5c62e57d4531848690a5d936
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q 3edd4ebb96d7598aec95187cb7f1eb19503eb912 -- \
  rows/X334/plan.md rows/X334/scope.md rows/X334/evidence
cd rows/X334

wc -l plan.md scope.md evidence/*
cat scope.md plan.md evidence/hidden_variance.py
grep -n '^#' plan.md
sed -n '167,251p' plan.md
cat evidence/{pilot_reach,package,pilot_reach_covariates}.py
cat evidence/{second_order,pilot_follow,size,cand}.py
head -54 evidence/reach.py
head -34 evidence/pilot_added_cells.py
head -28 evidence/pilot.py
tail -35 evidence/pilot_ties.py

T=/dev/shm/tmle
C=$T/src/cleverly
I=$C/inference/influence.py
export PYTHONPATH=$T/src:$PWD/evidence OPENBLAS_NUM_THREADS=1
python -c 'import cleverly'
grep -A15 '^dependencies' $T/pyproject.toml
python -c 'import sklearn,pandas;print(sklearn.__version__)'
df -h /dev/shm
export PYTHONPATH=/dev/shm/deps:$PYTHONPATH
python -m pip install -q --disable-pip-version-check --no-cache-dir \
  --target /dev/shm/deps --no-deps narwhals cloudpickle
python -c 'import cleverly,inspect
from cleverly.estimators import TMLE
print(inspect.signature(TMLE.fit))'

grep -rnE 'with_components\(|components=' "$C" --include='*.py'
grep -nE 'parameter_bounds|variance|skew|standard|arm|alpha' "$I"
grep -A28 'def parameter_bounds' "$I"
sed -n '1904,1926p;2860,3078p;4490,4510p;4583,4620p;4680,4775p' "$I"
grep -nE 'outcome_family|outcome_bounds|bounded|family:|bounds:|alpha:' \
  "$C/estimators/tmle.py"
sed -n '1813,1828p' "$C/estimators/tmle.py"
sed -n '6550,6596p;15190,15218p' "$C/longitudinal/estimator.py"
head -90 "$C/sensitivity/_limits.py"
grep -nE 'bound_limits\(|std_error|sided=|level=' "$C"/sensitivity/*.py
sed -n '4010,4078p' "$C"/sensitivity/omitted*.py
grep -nE 'mover_ci|skew_widened_ci|acceleration|def .*df' "$C"/inference/*.py
sed -n '610,646p' "$C/inference/delta.py"
grep -nE 'hazard_bound|def |if ' "$C/inference/node_variance.py"
grep -A28 'def hazard_bound' "$C/inference/node_variance.py"
grep -nE 'components|covariance|arm' "$C/inference/results.py"
sed -n '731,774p;1214,1240p' "$C/inference/results.py"
grep -nE 'contrast|experimental_for' "$C/_support.py"
grep -nE 'variance|standard|std_error' "$C"/inference/*band*.py
grep -n 'def .*covariance' "$C"/inference/*.py

# Probe scripts created by cat and modified by sed, summarized below.
cat > /dev/shm/p.py
sed -i ... /dev/shm/p.py
sed ... /dev/shm/p.py > /dev/shm/q.py
sed -i ... /dev/shm/q.py
sed ... /dev/shm/q.py > /dev/shm/z.py
sed ... /dev/shm/q.py > /dev/shm/w.py
sed ... /dev/shm/w.py > /dev/shm/d.py
sed ... /dev/shm/d.py > /dev/shm/b.py
python -W ignore /dev/shm/{p,q,z,w,d,b}.py  # individually
python -  # inline arithmetic probes below
git -C "$T" rev-parse HEAD
git diff --cached --quiet 3edd4ebb96d7598aec95187cb7f1eb19503eb912 \
  -- plan.md scope.md evidence
echo $?
```

### Probe 1 — Fits, scale selection and byte comparison

This consolidates the successful fixed-count fits and the sparse-subgroup variants.

```python
import numpy as np
import pandas as pd
from dataclasses import replace
from sklearn.linear_model import LogisticRegression as LR
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.dummy import DummyClassifier
from cleverly.estimators import TMLE
from cleverly.interventions import Static, Rule, Incremental

def rule(w):
    return 1 - (np.asarray(w["S"]) == 1)

for t in ["rare", "static", "empty", "zero", "tiny",
          "perfect", "ordinary", "boundary"]:
    j = np.arange(4000)
    A = j % 2
    S = (j < 400).astype(int) if t == "zero" else -(j // 2000)
    Y = (j % 4 < 2).astype(int) * (S != 1)
    if t in ["rare", "static"]:
        Y = (j % 2000 < np.where(A, 90, 16)).astype(int)
    if t == "perfect":
        Y = -S
    if t == "ordinary":
        Y[:240] = 0
    if t == "boundary":
        A = (j % 20 < 9).astype(int)
        Y = (j % 2000 < 920).astype(int)

    f = pd.DataFrame(dict(A=A, Y=Y, S=S, g0=.5, g1=.5))
    opt, known = {}, {}
    if t in ["rare", "tiny"]:
        odds = 2. if t == "rare" else 1.000000000001
        opt = dict(estimands=None,
                   incremental=[Incremental(1.), Incremental(odds)])
        known = dict(treatment_probabilities={0:"g0", 1:"g1"})
    elif t != "static":
        opt = dict(estimands=None, interventions=[
            Static(1), Rule(rule, name="rule", rule_kind="known")])

    q = make_pipeline(PolynomialFeatures(2, interaction_only=True),
                      LR(C=1e12, tol=1e-12))
    g = LR()
    if t in ["ordinary", "boundary"]:
        q, g = DummyClassifier(), DummyClassifier()

    r = TMLE(outcome_learner=q, treatment_learner=g,
             cross_fit=False, simultaneous=False,
             random_state=0, **opt).fit(
        f, outcome="Y", treatment="A",
        covariates=["S"], **known).single()
    e = next(v for k,v in r.estimates.items() if k.startswith("ate"))
    x = replace(e, components=None, skew_interval=True)
    a,b = e.components
    print(t, e.support.label, e.psi, e.ci, e.pvalue,
          e.variance/max(a.variance,b.variance), x.ci, 3.92*e.std_error)
    if t == "static":
        print(np.array(e.ci).tobytes() ==
              np.array(e._mover_interval((a,b), .05, 0)).tobytes())
```

Exploratory variants included constant covariates, an initially miscoded nonbinary outcome, 10 instead of 16 control events, known versus fitted mechanisms, `q_bounds` on a binary outcome, and `alpha=.99999999` with `W=Y`. The first two exposed input validation, `q_bounds` was refused for binary outcomes, and the changed submodel alpha produced experimental support. I excluded those variants from the supported counterexample.

### Probe 2 — Reference reach and subtraction

```python
import numpy as np
from hidden_variance import group, Z

i = np.arange(1,101)
w = 1/i
a = np.ones(100)
y = np.zeros(100)
for slope in [.18, .185]:
    p = np.maximum(1-slope*i, 0)
    print(np.prod(1-p), w@p,
          Z*100*np.sqrt(group(w,a,y,y,100,Q=p)))

for value in [.3, 0]:
    print(Z*np.sqrt(group(a,a,np.full(100,value),y,100)))

print(group(a,a,y,y,100))
print(group(a,a,y,y,100,H=a,last=y))
print(group(a,a,y,np.tile([-.2,.2],50),100,H=a,last=y))
```

### Probe 3 — Sparse-group probability and MOVER limit

```python
from math import exp
from scipy.stats import binom
from scipy.special import expit, logit
from hidden_variance import Z

print(.9995**4000, binom.cdf(1879,4000,.5))
print(2*binom.cdf(1799,4000,.5), 2*binom.cdf(827,1800,.5))
print(1-.9995**4000*(1-2*exp(-20)-2*exp(-2*1800*.04**2)))

for p,s in [(.47,.008),(.47,.012),(.47,.016),(.46,.012)]:
    h = Z*s/(p*(1-p))
    print(p,s,expit(logit(p)+h)+expit(logit(p)-h)-2*p)
```

### Probe 4 — Gates and confidence-level scaling

```python
import numpy as np
from scipy.stats import beta, binom, norm

for k in [3723,3724,3895,3896,193,194]:
    print(k, beta.ppf(.005,k,4001-k),
          beta.ppf(.995,k+1,4000-k))
print(binom.sf(3895,4000,.964))

for alpha in [.05,.10,.20]:
    print(alpha, norm.ppf(.995)/norm.isf(alpha/2)
          * np.log(alpha/2)/np.log(.005))
```

The principal recommendation is to retain the feasible interval-switching work, resolve the zero-disagreement support decision, and settle the heterogeneous and overlapping-group variance arguments before committing to the proposed correction and its study.