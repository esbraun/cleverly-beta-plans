# X353 independent plan review

# Verdict — do not implement rev 5 as written

**3 blockers · 4 majors · 1 minor**

The small-count repair works on a supported fit. The broader claim about hidden error does not hold across the routes the plan names. I also reproduced a new refusal on a supported fit, contrary to the stated scope.

## Blockers

### B1. The weight-cut argument counts rows where the rule counts independent units

**Section 2.2, lines 65–83. Confidence high.**

Consider a multisite study with 25 large sites contributing 20 patients each and 475 small sites contributing one patient each to the treatment cell. Treatment probabilities and policy shares are identical. Within each large site, outcomes are perfectly correlated. The large sites have hazard .10 and the small sites have hazard zero.

Perfect correlation is a deliberately severe case, but unequal site sizes and site-specific risk are plausible. The plan explicitly allows dependence within clusters.

There is one weight cut. Normalize the cell's mass to one.

| Quantity | Value |
|---|---:|
| Independent units | 500 |
| Hidden error | .051282 |
| Proposed R | .007351 |
| Actual reach including the capped variance term | .017575 |
| Probability of observing no event | .071790 |

The miss probability exceeds .025 even after allowing the extra width from the variance term. The error is almost three times the actual reach.

This also breaks the large-group qualification. Multiply both site counts by ten and reduce the large-site hazard to .01. There are now 250 independent risk-bearing sites. The miss probability is .08106, the error .005128, and the actual reach .001766.

The proof uses \(n\mu_j/\omega_j\) as the number of opportunities to see an event. That counts patients in this example. The binomial limit counts sites. Increasing the number of sites does not remove the discrepancy.

**Smallest fix.** Restrict the heterogeneous-hazard argument to independent rows. For clusters, derive the ordering and mass from independent-unit contributions, and add the unequal-site-size example to T5. Retain only the common-hazard claim for clusters until the other result is established.

### B2. Even the common-hazard claim fails for the iterated mean

**Section 2.2, lines 83 and 101. Section 3, item 4. Confidence high.**

Take 1,000 independent patients, a single treatment decision with known probability .02, no censoring, survival to visit two of .5, and a common visit-two hazard of .30. Use a static always-treated plan and `g_bounds=.001`.

The true mass at visit two is .5. The proposed iterated-mean mass is \(m/20\), where \(m\) is the observed number of treated survivors. It is random even with the true mechanism and no truncation.

For eight survivors:

| Quantity | Value |
|---|---:|
| True hidden error | .150000 |
| Proposed mass | .400000 |
| Proposed R | .147767 |
| Probability of zero events conditional on eight survivors | .057648 |

I fitted this input with the prototype. It reported eight followers, mass .4 and reach .14776665902112773. The fit was `experimental`, inside the plan's stated scope.

The unconditional calculation also fails. With \(m=1,\ldots,8\), the hidden error exceeds both R and the capped variance reach. The probability of those counts **and** no visit-two event is .035979. Even subtracting the probability of having no treated visit-one events leaves .035936.

This is an error in the mass used in the theorem. It is independent of treatment-model misspecification, trimming and the logit interval.

**Smallest fix.** Limit the exact assertion to a known or valid upper bound on the at-risk mass. Describe the iterated-mean calculation as a heuristic unless an upper bound for its mass is supplied. Add this calculation to T3.

### B3. Empty paths introduce a new public refusal and change band membership

**Sections 1, 2a.2 and 6. `inference/results.py:793`, `inference/multiplier.py:1420`, `longitudinal/estimator.py:11696`. Confidence high.**

I fitted a three-visit policy with 2,000 patients, ten initially treated patients, two first-visit events among them, and the eight remaining treated patients censored at visit two. The policy assigns .2 to treatment and then keeps the initial assignment.

This is a plausible rare-treatment cohort with loss of follow-up. I deliberately arranged the censoring to isolate the empty path.

| Output | Shipped | Prototype |
|---|---:|---:|
| Visit-two risk | .29644922102201227 | .29644922102201227 |
| Visit-two SE | .018139 | .073798 |
| Label | supported | supported |
| Eligible simultaneous-band members | 9 | 5 |
| `result.covariance([visit_two_risk])` | `[[0.00032901]]` | `CapabilityError` |

The new cell has zero followers and reach .140204956864445. The loading itself works. Attaching it makes the existing covariance reader refuse the selection. The band loses the affected risks and contrasts. The bootstrap reader also changes to diagnostic when `estimate.node` becomes non-null (`inference/results.py:2680`).

The plan says no refusal changes and describes the band and bootstrap routes as unchanged. Those statements are false for newly supplemented estimates.

**Smallest fix.** Decide explicitly whether the new refusal and loss of band membership are accepted. If so, change the scope, release note and T9 to cover them. If preserving existing public behavior is mandatory, resolve the covariance and joint-inference design before implementation.

## Majors

### M1. The static-plan cost is established much better than its benefit

**Sections 1, 2.2, 2.3 and 5, especially lines 93, 116, 220 and 230. Confidence high.**

The static-plan justification rests heavily on zero failures above .03 in 1,256 randomly selected laws with known chances. Here is another law within the ranges used by `order.py`.

| Group | Patients | Treatment chance | Hazard |
|---|---:|---:|---:|
| High risk | 80 | .003 | .80 |
| Other | 7,920 | .05 | .006 |

Use an always-treated plan. This represents a rare, high-risk subgroup that seldom receives treatment. The hazard separation is severe but plausible for an acute event. This example evaluates the same single-cell quantity as the plan's known-chance experiment.

The hidden error is .01394. On samples with no treated high-risk patient, no treated event, and 320–480 treated patients in the other group:

- The high-weight cut reaches .01.
- The whole-cell cut reaches at most .011462.
- The capped variance term reaches less than .009412.
- The probability of this subset of misses alone is **.073039**.

All these samples have a Kish count of at least 320. This is an exact binomial calculation. It does not depend on sampling noise in the plan's emulator.

This example falls under the plan's acknowledged small-heavy-group limitation. It does not falsify the reported random grid. It does show that its static result is a weak basis for changing every static fit.

The cost is substantial. In the registered pilot the always-treated SE ratio rises from 1.36 to 1.75 with coverage unchanged at .957. On the fitted `supported` static example, the new flagged coverage is .472 and .491 at horizons two and three. Neither is gated.

**Smallest fix.** Add a static positive control on which fitted weight cuts demonstrably help, a static width criterion, and the exact adverse law above. If there is no satisfactory tradeoff, separate the small-count repair from the extension to static plans.

### M2. The study cannot distinguish important wrong ordering rules or excessive widening

**Section 4, T1. Section 5, lines 204–220. Confidence high.**

Consider the implementation error of ordering solely by inverse treatment probability, dropping the policy probability from the ordering.

The proposed unequal-share gates both favor the same ordering under this error.

| Pilot | Correct weights by group | Inverse-chance weights by group |
|---|---|---|
| `unequal` | 75, .05 | 250, 16.67 |
| `swapped` | 2, 37.5 | 3.33, 250 |

The six constant-share cells cannot distinguish those two orders either. At the population mechanisms, all eight gated laws give the same ordering under the mutation. `swapped` distinguishes ordering by share, but it does not establish that the numerator belongs in the weight.

A plausible opposing example is 9,800 patients with \(g=.01,q=.001\), and 200 with \(g=.02,q=.2\). Suppose 98 and four patients follow, respectively, with hazard .4 in the second group alone.

| Quantity | Value |
|---|---:|
| Hidden error | .001600 |
| Correct R | .002409 |
| Inverse-chance-only R | .000177 |
| Wrong rule including the variance floor | .000726 |

There is another blind spot. A rule that uses a grossly inflated reach whenever the policy share varies can achieve perfect flagged coverage and positive paired gain in both unequal-share gates. The primary SE condition sees only a constant-share law. The negative controls are separate calculations and can still pass.

**Smallest fix.** Add a policy cell where inverse probability and \(q/g\) give opposite orders. Require the inverse-only mutation to fail. Add a width or excess-reach gate on the unequal-share cells. Include the opposing-order witness in T1.

### M3. The empty-path pilots count paths with zero remaining mass

**Section 2.2, line 77. Section 4, T9. `probes/proto4.py:41–50`, `probes/proto3.py:27–39`. Confidence high.**

The plan correctly says that a path after a hazard held at one has zero mass and must not generate another cell. Both prototypes append a cell when a positive-policy slot has no follower, without requiring positive surviving mass.

I forced all ten initially treated patients to have the first-visit event. The prototype reported the following records for the visit-two estimate.

| Node | Followers | Reach | Mass |
|---|---:|---:|---:|
| 1 | 10 | .083094 | .2 |
| 2 | 0 | **0** | **0** |

The extra cell is also present in the visit-three record. This is a deliberately concentrated event example. Fewer patients with all having the event are routine in the rare-arm laws.

The extra record contributes essentially no variance, but the pilot classifies it as an absent path. The prototype therefore cannot establish the reported empty-path subgroup performance under the plan's definition. It also has no absent-path collection branch for the two-dimensional slot-key representation of mixed-dose policies.

There is a related test omission. T9 specifies a two-node policy and asks for verification at the next node after the last follower is censored. That requires a third node.

**Smallest fix.** Require positive surviving mass before recording an absent path. Test a held-one predecessor, a censoring predecessor, a split into descendant paths, and mixed-dose slot keys. Recompute the empty-path pilot counts with those semantics.

### M4. The evidence for the final rule and the claimed study pass probability is incomplete

**Sections 3 and 5, lines 176, 219 and 269. `probes/proto4.py:58,79`, `probes/design3.py`. Confidence high.**

The prototype differs from the proposed rule on actual breaking inputs.

- It rounds weights relative to the largest weight. The plan explicitly abandoned this.
- Its iterated-mean calculation does not implement the one-cut exception for `ratio_trim=`.
- It turns a positive infinite iterated weight into zero. The plan puts a positive-policy, zero-chance row first.
- It distributes empty-cell loadings to zero-weight units, an acknowledged difference.

For example, weights \(10^{12},100,10\) become \(1,0,0\) under the prototype's relative rounding. The two finite lower groups lose their cut. This is a contrived numerical stress case, but fitted probabilities near separation make large ratios realistic.

The study evidence has a separate reproducibility problem. `design3.py` calculates marginal coverage and today's-control probabilities and resamples bias. It does not show the joint pass calculation, SE-ratio resampling, paired-gain resampling, or the additional wrong-rule controls underlying the claimed .97 whole-study pass probability.

The final order of work also omits T9 explicitly. It puts the new study after implementation and two further reviews, although a failed gate is named as the result that stops the row.

**Smallest fix.** Bring the prototype into agreement with rev 5 before using it for the initial audit. Supply the joint gate calculation with all legs and loss handling. Run the discriminating controls and the empty-path checks before the full implementation review. Add T9 explicitly to the work order.

## Minor

### m1. The comparison of diffuse and single-unit loadings is mathematically incorrect

**Section 2.2, line 75. Confidence high.**

Nonnegative inner products imply that adding a loading cannot reduce the squared norm. They do not imply that spreading a loading produces at least as much variance as concentrating it.

With an existing loading \((1,0)\), adding a unit-norm loading on the first unit gives squared norm 4. Adding the evenly spread unit-norm loading gives \(2+\sqrt2=3.4142\).

**Smallest fix.** Claim only that the diffuse loading supplies its own squared reach and has nonnegative cross-terms. Remove the stronger comparison.

## Checks with no finding

- **Feasibility — no finding.** On a supported policy fit with two event-free followers, the estimate stayed at .08160630403413348. Its SE increased from .02567933102702079 to .08608403476252369. The prototype reached .1683772233983114 on mass .2, as the formula requires.
- **Original small-count defect — no finding.** The maximum Bernoulli variance is .25 once the upper risk limit crosses .5. The threshold is five followers at the stated alpha.
- **Equal-weight arithmetic — no finding.** I reproduced SE factors of 3.203, 1.665, 1.375, 1.192, 1.078 and 1.027 for counts 1, 2, 3, 5, 10 and 20. The reach constraint ceases to bind between 45 and 46.
- **Known-mass, common-hazard argument — no finding** for independent units and a single hidden cell on the risk scale. The zero-event binomial argument is valid under those conditions.
- **Independent-row weight ordering — no finding** in the large-group heuristic when the mass-to-count approximation holds, the mechanism is correct and the relevant groups concentrate. This does not extend to B1 or B2.
- **Pointwise non-narrowing — no finding** for the proposed loading construction with unchanged residual coefficients. The cap, nonnegative coefficients and \(\kappa\ge1\) suffice.
- **Unflagged numerical preservation — no finding.** I fitted an ordinary one-visit hazard example before importing the prototype and again after importing it. The raw floating-point bytes of the three estimate/SE pairs were identical.

| Estimate | Estimate | SE |
|---|---:|---:|
| Treated | .15871311843468136 | .015192474668219729 |
| Never | .15502572155181615 | .014547611678521494 |
| Difference | .003687396882865207 | .021030518375089225 |

- **Empty-path reach — no finding** on the positive-mass censoring example itself. The cell was counted once and its reach equaled its surviving mass.
- **Stopping condition — no finding** in the statement that a correctly implemented rule failing the new coverage gate or changing a registered gated verdict stops the row. The weakness is how early and how reliably the proposed checks detect that result.

## What I could not verify

There is no production implementation to inspect. I did not run test suites or studies. I could not independently establish the pilot coverage frequencies, registered-study verdicts, joint gate probability or runtime forecast.

I inspected the routing code but did not fit every combination of modified policies, competing causes, cross-fitting, replicate weights, jackknife, replay, trimming and node bounds. The byte comparison covered the ordinary unflagged fit, not all these combinations. The proposed joint inference behavior for newly empty paths needs an explicit decision.

## Commits and materials

- Library `e5b8b2c150a38a60751e254287242d42d00a8319`.
- Plan checkout `44331a286ca23017ec867f5e0720e3fac79a8b63`.
- Rev 5 plan commit `af877fed`. I verified that its `plan.md` blob and the checked-out plan blob were identical, `36f78f22d27276f1b91e1941b575211965c8922c`.
- Within the specified plan folder I read only `plan.md`, `scope.md` and material under `probes/`. I opened no review or progress file.

## Reproduction record

All commands ran in one interactive Bash shell. The following is the short-form command and probe record, with repeated reads and checks consolidated.

### Setup

```bash
bash --noprofile --norc -i
unset HISTFILE
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 GIT_TERMINAL_PROMPT=0
cd /dev/shm
pwd; ls
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q e5b8b2c150a38a60751e254287242d42d00a8319
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q 44331a286ca23017ec867f5e0720e3fac79a8b63 \
  -- rows/X353/plan.md rows/X353/scope.md rows/X353/probes
cd rows/X353
stty -echo
df -h /dev/shm
L=/dev/shm/tmle/src/cleverly
P=/dev/shm/plans/rows/X353/probes
export PYTHONPATH=/dev/shm/deps:/dev/shm/tmle/src:$P
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -c 'import numpy,scipy,pandas,sklearn'
python -c 'import sklearn,numpy; print(sklearn.__version__,numpy.__version__)'
grep -A18 '^dependencies' /dev/shm/tmle/pyproject.toml
python -m pip install -q --no-cache-dir --target /dev/shm/deps \
  narwhals cloudpickle
python -c 'import laws4'
```

### File inspection

```bash
wc -l plan.md scope.md probes/*
cat scope.md
grep -n '^#' plan.md
nl -ba plan.md | head -121
nl -ba plan.md | sed -n '122,199p;7p;31p;55p;83p;114p;117p;119p'
nl -ba plan.md | tail -77
head -95 probes/results.md
sed -n '96,120p' probes/results.md
tail -105 probes/results.md
cat probes/{proto4,laws4,gate,order,laws3,design3}.py
cat probes/{bn4,claim,infl,replay4,held}.py
head -46 probes/proto3.py
head -35 probes/routes2.py
sed -n '35,51p' probes/routes2.py
grep -nE 'def |flag|cells|round|reach|share' \
  probes/{proto4,laws3,routes2,infl,held}.py
git rev-parse :rows/X353/plan.md af877fed:rows/X353/plan.md

cd "$L/longitudinal"
git rev-parse HEAD
sed -n '941,1035p;2245,2351p;2780,2905p;4990,5018p;710,760p' hazard.py
grep -nE 'boundary_cells|hazard_boundary|hazard_constant_nodes|held_cells|weighted|cells=|observed_cells|q_observed' hazard.py
sed -n '4196,4234p;4479,4515p;4534,4578p;5128,5270p' sequential.py
grep -nE 'trim|cumulative_numerator|cumulative_unbounded|trained_on|clever=|at_risk=|_clever_covariate' sequential.py
sed -n '2820,2850p;10780,10814p;11689,11747p;11957,12025p' estimator.py
grep -nE 'boundary|constant_nodes|band|covariance' estimator.py
grep -n treatment_probabilities data.py
sed -n '495,541p;731,766p;780,810p;2628,2665p' ../inference/results.py
grep -nE 'node is|diagnostic|estimate_covariance|covariance_rule' ../inference/results.py
sed -n '1401,1426p' ../inference/multiplier.py
grep -nE 'node|supplement|band' ../inference/multiplier.py
sed -n '1212,1240p;3655,3685p' ../inference/influence.py
grep -nE 'bound|units|node' ../inference/node_variance.py
grep -nE 'node is|supplement' ../inference/*.py
grep -nE 'boundary|BoundaryNode|units|bound' ../plotting/_diagnostics.py
grep -nE 'boundary_node|BoundaryNode' ../plotting/*.py

S=/dev/shm/tmle/tests/studies
grep -nE 'control|ratio|node_variance' "$S/few_cluster_longitudinal_designs.py"
grep -nE 'bound|coverage|scale' "$S/boundary_node_ltmle.py"
sed -n '19,37p;95,115p;310,351p' "$S/boundary_node_ltmle.py"
grep -nE 'def |bound|coverage' "$S/boundary_node_properties.py"
grep -nE 'risk|surviv' "$S/boundary_node_laws.py"
grep -nE 'def |assert|treatment_probabilities|at_risk' \
  /dev/shm/tmle/tests/unit/test_boundary_node_variance.py
```

### Probe 1 — unchanged fit

Written with `cat` and run with `python /dev/shm/check.py`.

```python
import warnings
import numpy as np, pandas as pd
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LogisticRegression
warnings.simplefilter("ignore")

def fit():
    rng = np.random.default_rng(42)
    n = 1200
    d = pd.DataFrame(dict(
        w=rng.normal(size=n),
        a=rng.binomial(1, .5, n),
        y=rng.binomial(1, .16, n)))
    lr = LogisticRegression()
    return LTMLE(
        {"treated": 1, "never": 0}, reference="never",
        n_folds=1, simultaneous=False, survival_model="hazard",
        targeting="iterative", random_state=0,
        outcome_learner=lr, treatment_learner=lr
    ).fit(d, treatment=["a"], outcome=["y"], baseline=["w"])

x = fit()
import proto4 as p
z = fit()
for k, e in x.estimates.items():
    b = z.estimates[k]
    print(k, e.psi, e.std_error,
          np.array([e.psi, e.std_error]).tobytes()
          == np.array([b.psi, b.std_error]).tobytes(), e.node)

import laws4 as l
print(l.one(123, 2000, .15, .15, .003, .003, .4, .4))
```

### Probe 2 — thin and empty paths

I used `sed` to extract the single-fit function from `laws4.py` into `/dev/shm/part`, inserted the indicated input alterations before constructing the policy, and changed the function to return the fitted result. I used `cat` and `sed -i` for the drivers and variants.

```bash
sed -n '/^def one/,/^    out=\[\]/p' "$P/laws4.py" |
  sed 's/simultaneous=False/simultaneous=True/;s/    out=\[\]/    return r/' \
  > /dev/shm/part
cat /dev/shm/part
python /dev/shm/empty.py
python /dev/shm/thin.py
```

The short form below combines the separate driver files and input edits. Each variant was run as a single paired fit.

```python
from laws4 import *
from cleverly.inference.multiplier import band_member

# Insert one variant immediately before f1 in laws4.one.
# Keep the generator's seed, learners and policy definitions.

# Thin variant, p=.001
mask = d["A1"] == 1
d["Y1"][mask] = 0

# Empty variant, p=.005
mask = (d["A1"] == 1) & (d["Y1"] == 0)
d["C2"][mask] = 0
d["Y2"][mask] = np.nan
d["A2"][mask] = 1
for key in ["A3", "C3", "Y3"]:
    d[key][mask] = np.nan

# Held-one variant, p=.005
mask = d["A1"] == 1
d["Y1"][mask] = 1
d["C1"][mask] = 1
for key in ["A2", "C2", "Y2", "A3", "C3", "Y3"]:
    d[key][mask] = np.nan
```

I also made a preliminary empty-path fit assigning exactly one treated first-visit event and censoring the remaining treated patients. The reported B3 result uses the cleaner version preserving the generated first-visit outcomes.

```python
# Driver for the edited function
from laws4 import *
from cleverly.inference.multiplier import band_member
exec(open("/dev/shm/part").read())

for mode in ("ship", "new"):
    P.hz.HazardInputs.boundary_cells = (
        P._bc if mode == "ship" else P.boundary_cells)
    P.use(mode)
    r = one(123, 2000, .2, .2, p, p, .1, .1)
    print(mode, P.INFO)
    print(sum(map(band_member, r.estimates.values())))
    for k, e in r.estimates.items():
        if "stay" in k:
            print(k, e.psi, e.std_error, e.node is not None,
                  e.support.label, e.supplies_inference)
    try:
        print(r.covariance(["risk_regimen[stay @ t=2]"]))
    except Exception as ex:
        print(type(ex).__name__, str(ex)[:150])
```

### Probe 3 — iterated mean

Written with `cat` and run with `python /dev/shm/it.py`.

```python
from laws4 import *
from cleverly.longitudinal import LongitudinalData
from sklearn.linear_model import LinearRegression

n = 1000
rng = np.random.default_rng(3)
a = np.arange(n) < 20
y = rng.binomial(1, .1, n)
y[:20] = np.arange(20) < 12
d = pd.DataFrame(dict(
    W=rng.normal(size=n), A=a*1, Y1=y,
    Y2=np.where(y, np.nan, np.where(a, 0, rng.binomial(1,.1,n)))))
D = LongitudinalData.from_frame(
    d, treatment="A", outcome=["Y1","Y2"], baseline=["W"],
    treatment_probabilities=np.full((n,1), .02))
r = LTMLE(
    {"x":1,"ref":0}, reference="ref", n_folds=1,
    simultaneous=False, random_state=0, g_bounds=.001,
    outcome_learner=LR(), pseudo_learner=LinearRegression()
).fit(D)
print(P.INFO)
for e in r.estimates.values():
    print(e.psi, e.std_error, e.support.label)
```

### Probe 4 — exact calculations

Run through `python - <<'PY'` in the same shell. These are the consolidated short forms of the arithmetic checks, including the parameter checks used to select the witnesses.

```python
from math import sqrt
from scipy.stats import binom, beta
h = lambda m: 1-.025**(1/m)
z = 1.96

# Cluster witnesses
for a in (25,250):
    m = 20*a
    d = 2.5/a
    print(h(m), 20*d/39, (1-d)**a,
          z*sqrt(h(m)*(1-h(m))*419*a)/(39*a))

# Static witnesses
for N, H, d, lo, hi in [
    (10000,100,.005,400,600),
    (8000,80,.006,320,480)]:
    L = N-H
    p = .05*(1-d)/(1-.05*d)
    prob = .997**H*(1-.05*d)**L
    print(prob*(binom.cdf(hi,L,p)-binom.cdf(lo-1,L,p)))
    for m in (lo,hi):
        print(h(m)*max(1,m/(N*.05)),
              z*sqrt(m*h(m)*(1-h(m)))/(N*.05))

# Iterated-mean exact miss probabilities
for N in (10,20,40,100):
    for d in (.25,.28,.3,.31,.32,.33,.34,.35):
        k = []
        for m in range(1,50):
            p = min(h(m),.5)
            if max(m*h(m),z*sqrt(m*p*(1-p))) < N*d/2:
                k.append(m)
        if k:
            prob = (1-N/2000*d)**1000 * binom.pmf(
                k,1000,N/2000*(1-d)/(1-N/2000*d)).sum()
            if prob > .025:
                print(N,d,k,prob)
print(.7**8, .4*h(8))
print(.997**1000*binom.pmf(range(1,9),1000,.007/.997).sum()
      - .99**1000)

# Ordering mutation
print(h(102)*.00498, h(98)*.00098, h(4)*.004,
      z*sqrt(h(102)*(1-h(102))*400.98)/10000)

# Equal-weight repair
for m in (1,2,3,5,10,20,45,46,50,200):
    p = min(h(m),.5)
    print(m,h(m),max(sqrt(p*(1-p)),h(m)*sqrt(m)/z)
          /sqrt(h(m)*(1-h(m))))

# Additional arithmetic checks
print(beta.ppf(.005,round(.972*2400),2400-round(.972*2400)+1))
print(.2*h(4),h(304),.8*.1+.2*.4)
```

**Tools used:** shell execution and continuation of that same shell session, Bash built-ins, Git, `ls`, `df`, `stty`, `wc`, `cat`, `grep`, `nl`, `head`, `tail`, `sed`, Python, pip, NumPy, pandas, SciPy, scikit-learn, the pinned library and the specified probe modules. No app, connector, browser, `gh`, test suite or study runner. No pushes or posts. All created files and dependency installations were under `/dev/shm`.