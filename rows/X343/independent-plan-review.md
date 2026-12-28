# X343 independent plan review

# Verdict — Rev 5 needs revision before implementation

**3 blockers · 5 major findings · 1 minor finding**

The basic detection idea works on the original defect. The largest problems are the definition of the hazard rule, the handling of contrasts across separate designs, and the evidence for competing risks. I would retain the investigation of the rule and revise the plan before committing to its proposed implementation and study.

## Findings

### 1. Blocker — The hazard rule is undefined for some legitimate contrasts

**Location** — §§2.2, 3 items 2 and 7, 4. `longitudinal/hazard.py:4189–4295`.

**Breaking input** — A working model with two horizons, or two causes, and a contrast whose ordinary projection loadings cancel at an early node.

The plan uses the solved hazard loading for variance but the ordinary plan loading for identifying leading rows. It then defines the silent part by multiplying the former by a ratio involving the latter.

Those loadings are different linear maps. Their null spaces need not agree.

For example, consider two cell contributions at an early node, each of unit weight, with ordinary loadings \(1,-1\). Let the remaining conditional incidences of the cause be .1 and .8. The ordinary loading is zero, but the solved loading is

\[
(1-.1)-(1-.8)=.7.
\]

A silent component of the first cell alone gives a nonzero numerator over a zero denominator in §2.2. Assigning zero at that division loses an outcome contribution of .7, whose squared loading is .49.

The actual two-cause fit also gave distinct maps. At the first node of one row, the own-cause and competing-cause residual loadings on the first cause's three terms were respectively `0.981267` and `-1.098692`. At the last node the competing-cause loading was exactly zero.

The proposed record stores two coefficient-space arrays and a scalar normalization. It does not specify how to represent all of these maps or the undefined ratio for arbitrary combinations.

**Confidence — High.**

**Smallest fix** — Apply the hazard walk's linear map to the projected silent cell contributions directly. Store the ordinary leading map separately from the solved full and solved silent maps. Specify how to handle a nonzero solved loading with zero ordinary loading. Add a cancelling two-horizon contrast and a cross-cause contrast to the hand calculations.

### 2. Blocker — Replicate refits break the promised common design for cross-cause contrasts

**Location** — §§2a(2), 3–4. `longitudinal/estimator.py:6968–6980,10660–10661`, `inference/_projection_leverage.py:899–913,1198–1203`, `inference/influence.py:1184–1205`.

**Breaking input** — Hazard MSM, two nodes, two causes, 1,000 rows, 40 thin rows, early cause probabilities .35 each, 20 JK1 replicate columns, `replicate_variance="refit"`.

I ran the fit and subtracted the two causes' coefficients of the thin-group modifier.

| Read from the fitted result | Output |
|---|---:|
| Both coefficient statuses | `sparse_arm_plugin` |
| Replicate route | `refit` |
| Same deciding-design object | `False` |
| `combine` of coefficients with slopes \(1,-1\) | `None` |
| Public contrast estimate | 0.2718191612 |
| Public contrast SE | 0.1643859892 |
| Number of deciding records on the contrast | **0** |

The source explains the result. The hazard walk initially shares a design across causes. `_msm_estimates` calls `keeping` separately for each cause. With replicates, `keeping` constructs a fresh design by `replace`. `combine` requires object identity, so `derived_deciding` falls back to the individual input records.

Consequently the new rule never gets the combined loading on this route. A cancellation can remain withheld, and a combination concentrating on silent rows can remain shown.

This is an existing limitation that directly defeats the new plan's stated scope.

**Confidence — High.**

**Smallest fix** — Construct and retain one corrected deciding design per joint walk and split, including its linearized covariance, and reuse it for every cause. Require a nonempty combined record in the public contrast test. Exercise both addition and cancellation under refits.

### 3. Blocker — The competing-risk probe does not implement the specified silent-direction rule

**Location** — §2.2, §2a(2), `probes/oth.py:99–121`, `longitudinal/msm.py:1241–1278`.

**Breaking input** — `cr-2_40_1000_.35_1_1-identity`, seed 7.

The probe constructs its observed design from `nd[-1].trained_on` and puts the silent-direction contributions at the last node only. The library's `cell_outcomes` also accepts an earlier event, including a competing event that establishes absence of the target cause.

My fit gave the following counts.

| Observation rule | Observed row–cell outcomes |
|---|---:|
| Library `cell_outcomes` | 853 |
| Competing-risk probe | 167 |
| Observed outcomes omitted by the probe | **686** |

The supplied probe returned a silent share of zero on this draw, with estimated coefficient 0.137005 and SE 0.088204. That is the output of the incomplete calculation. I did not establish that the corrected share on this draw exceeds .10.

The discrepancy matters particularly when early incidence is high. An early competing event is evidence of a zero for the target cause. Removing those rows can change the rank and null space used to identify silent directions.

The probe also uses the first cause's coefficient vector for the silent projection of both causes. The plan does not supply an independent calculation validating that choice.

**Confidence — High.**

**Smallest fix** — Rebuild the probe from the cause-specific observed-cell indicator and the actual node of resolution. Retain the early observations in the design, and compare the solved contribution with a small direct calculation for both causes. Redo the affected feasibility measurements before relying on them.

### 4. Major — The proposed score status gives a false explanation

**Location** — §§3 items 5, 10–11, 4, 7. `effect_curves.py:1532–1535,2671–2715`.

**Breaking input** — Difference-scale external-score calibration with 600 rows, 48 high scores between .9 and 1, all 48 outcomes zero, remaining scores between 0 and .02.

The score slope had the following properties.

| Quantity | Value |
|---|---:|
| Estimate | 0.06401458 |
| SE | 0.04723967 |
| Deciding-row count | **91.99** |
| High-score fraction of squared positive loading | .91893 |
| High-score fraction of squared negative loading | .92038 |

Both sides have a silent leading set. Even using a conservative cap of .125 for each 24-row set, the implied share is above .82.

I simulated the planned withholding by making the calibration slope's `deciding_df` return zero. The existing public score assessment reason was

> a t reference, because fewer than 40 rows or clusters decide the estimate, which no study of the score assessment measures

There were about 92 deciding rows, and the simulated coefficient had no interval. Neither part of that explanation is correct.

Changing the general inference-status description does not change `SCORE_REASONS`, which the score assessment assembles independently.

On the log-ratio route the all-zero high-score fit also raised `DataError` with `separation_suspected` before a calibration record was available. A test that expects every such draw to return a withheld coefficient will fail before reaching the new rule.

**Confidence — High.**

**Smallest fix** — Give score assessments an independent silent-outcome reason. Distinguish a low count, withholding for silence, and both together. Test the public assessment reason, support record and coefficient status. Include a convergent log-ratio fixture and separately assert the pre-existing separation refusal.

### 5. Major — The theoretical direction of the cluster error is wrong

**Location** — §2.2, “Clusters and replicate weights.”

**Breaking input** — A cluster containing two rows with identical residual noise, unit marginal variance and opposite coefficient loadings \(1,-1\).

The plan says the row calculation with correlated outcomes is too small, never too large. The actual contribution is

\[
1+1+2(1)(-1)\rho=2-2\rho.
\]

At correlation .5 the true contribution is 1 while the row calculation gives 2. At correlation 1 the true contribution is zero. With equal-sign loadings and correlation .5 the true contribution is 3.

This counterexample uses positive correlation throughout. It applies naturally to an effect contrast or calibration slope with both treatment arms represented inside a cluster.

The row diagnostic can therefore err in either direction. Using a cluster-correct denominator does not fix the numerator.

**Confidence — High.**

**Smallest fix** — Remove the one-sided claim. Describe the clustered numerator explicitly as a row-based diagnostic with unidentified cross-covariances. Add paired-cluster hand checks with equal and opposite loadings. If a directional guarantee is required, derive a cluster-level bound first.

### 6. Major — The variance and noise interpretation is stronger than the arithmetic supports

**Location** — §§2.1–2.2, 2a(3i), 7.

**Breaking inputs** — Multiple residuals on a row, mutually exclusive causes, or heterogeneous outcomes in a varying leading set.

There are three related issues.

- An iterated survival node can carry different pseudo-outcome residuals for different horizons. The shipped `node_pieces` stores them separately in an \(n\times C\) residual array. Replacing their weighted sum with a single residual times the sum of the loadings is generally invalid. For residuals .2 and .8 and loadings \(1,-1\), the correct contribution is −.6 and the summed loading is zero.
- Two mutually exclusive event indicators have covariance \(-p_1p_2\). For probabilities .35 and .35 and equal loadings, summing marginal variances gives .455. The variance of their sum is .21. For opposite loadings it is .70. The proposed cause-by-cause calculation omits this distinction.
- The quantity \(D\) is a square root of an uncentred fourth-moment sum. It is not generally the standard deviation of \(E\). With fixed equal-magnitude residuals, the squared residuals have zero variance while \(D\) is positive. Nor does chance stop at one standard deviation.

The plan acknowledges that its numerator is a cautious figure. That qualification is appropriate, but it conflicts with assertions that these are true missing shares or general limits on the missing variance. The normal-coverage calculation only follows if the indicated fraction really is omitted variance and the remaining distributional assumptions hold.

**Confidence — High.**

**Smallest fix** — Separate the observable diagnostic from the unknown variance loss throughout. State the conditions under which the variance and coverage illustrations are exact. Keep cell-specific residuals for the first-order-curve reconstruction test. Give the noise cap an empirical justification and include a two-cause covariance calculation.

### 7. Major — The decision-study evidence and sampling rules are not aligned

**Location** — §§2.3, 5.1, `probes/gate.py:12–18`, `probes/oth.py:70–75`, `probes/results.md:199–226`.

**Breaking inputs** — An IPSI draw in which an event occurs only in the bottom quarter of high doses, and a study that stops upon obtaining 10,000 shown intervals.

The probe's IPSI “either way” category includes a constant upper three quarters **or** constant mixed paths. The proposed study category includes constant mixed paths only. These differ whenever the top three quarters are constant but the mixed paths vary.

The reported 168 either-way draws per IPSI law and zero varying misses therefore do not directly establish the study's varying gate.

There is a separate sampling ambiguity. The plan specifies 10,000 **shown** fits for coverage and also describes the control as main's coverage on the same fits. If “same fits” means precisely those 10,000 selected by the new rule, the two coverages are identical because intervals are unchanged. The gates then demand at least 9,461 and at most 9,442 successes on the same intervals. They cannot both pass.

If the intended control includes all baseline-shown fits encountered while collecting the new rule's 10,000 shown fits, its denominator is random and associated with the stopping criterion. The stated fixed-binomial calculations no longer justify that gate as written.

**Confidence — High on the category mismatch and incompatible common denominator. Medium on which sampling interpretation was intended.**

**Smallest fix** — Freeze a common stream of attempts. Compute each coverage on its explicitly specified eligible population. Use a fixed attempt budget or independent fixed-size samples for the exact bounds. Use the same IPSI classification in the pilot, declaration and historical comparison. Count refusals and pre-existing withholding separately.

### 8. Major — Several supported routes cannot implement the specified record from the proposed inputs alone

**Location** — §§2a(2), 3 items 7–10, 4. `estimators/tmle.py:11173–11177`, `msm.py:1454–1467,1647–1653`, `inference/influence.py:1184–1205,6610–6685`.

**Breaking inputs** — A continuous-treatment MSM with a nonlinear design or nonconstant projection weight, and contrasts of separately fitted coefficient blocks.

The point MSM currently passes the coarse integration design and weights. A continuous treatment's observed design and observed weights are separate fields. Passing the received treatment, as proposed in item 9, does not make that treatment an index into the integration grid.

For example, a received dose .37 need not equal any quadrature node. The projected design at .37 must be supplied or evaluated separately. The fluctuation covariate alone also does not generally identify the unweighted design and clever-weight normalization required by §2.2.

The contrast issue extends beyond replicate hazards. `derived_deciding` falls back to reading the inputs individually whenever the supplied records come from different designs. This can occur with separate cause fits, separate blip stages and other separately constructed coefficient blocks. The plan's assertion that all groups and contrasts share one design is too broad.

The proposed test list has no explicit continuous-treatment observed-dose witness or different-design combination witness.

**Confidence — High on the source interfaces and fallback. Medium on the full set of reachable cross-block combinations.**

**Smallest fix** — Pass the observed design, projection weights and mechanism normalization explicitly on the continuous-treatment route. Inventory which public combinations share records. For the remaining supported combinations, define a joint row-aligned calculation or explicitly narrow the claim and test the fallback.

### 9. Minor — The row's cessation rule has two different definitions

**Location** — §§2a(4), 5.1–5.2, 8.

**Breaking input** — A census of 400 fits with three newly withheld intervals and two newly labelled intervals.

The withholding rate is .75%. The combined changed-status rate is 1.25%. Section 2a(4) allows continuation, while §5.2 counts both and says a cell above 1% ends the plan.

There is also a distinction between exceeding a loss limit and failing its confidence-bound gate. The document uses both formulations as stopping conditions.

**Confidence — High.**

**Smallest fix** — Write one stopping table specifying numerator, denominator, treatment of labels, confidence criterion, retry allowance and point in the implementation sequence. With 400 census observations, explicitly identify which fifth observation ends the row.

---

## Checks with no finding

| Check | Result |
|---|---|
| Basic feasibility | **No finding.** An independently constructed longitudinal fit reproduced the defect, and the proposed leading-set calculation distinguished it from a varying group. |
| Fixed-sample coverage and control cutoffs | **No finding.** The stated integer boundaries agree with two-sided 99% Clopper–Pearson limits when the respective sample sizes are fixed at 10,000. |
| Ordinary replicate linearization | **No finding.** The corrected curve's covariance is retained on an ordinary point refit. Its use as a substitute for the later refit variance is implementable. |
| Existing refit treatment of `few_deciding_units_plugin` | **No finding.** The refit machinery distinguishes unavailable inference from an unusable point estimate and retains records for eligible contrasts. |
| Strictness of the proposed thresholds | **No finding.** The text consistently specifies withholding above .10 and labelling above .01 through .10. Exact equality still needs tests. |
| Basic order of work | **No finding.** The proposed dependency on the pinned X336 changes is consistent with the source interfaces. |

### Independent feasibility and numerical checks

The longitudinal fixture used two treatment nodes, a 24-row group, twelve group followers, a continuous cost outcome and an identity-link MSM.

| Group outcome | Estimate | Existing SE | Calculated silent variance | Calculated share |
|---|---:|---:|---:|---:|
| All zero | −0.490308565 | 0.037351892 | 0.027786981 | **.952191** |
| Varying | 0.286320873 | 0.137855912 | 0 | **0** |

Both existing estimates supplied inference under `sparse_arm_plugin`. Repeating the fits after the diagnostic calculation reproduced both estimates and SEs exactly.

The second fixture establishes that the refit denominator choice is consequential. I used a deliberately rescaled, declared `other` design to place the diagnostic near the cut.

| Variance route | Estimate | SE | Share using that SE |
|---|---:|---:|---:|
| Linearized | −0.3957274974 | 0.2304696008 | **.100484** |
| Refit | −0.3957274974 | 0.2316761281 | **.099544** |

The hidden variance was .00593354337. The refit record retained the linearized variance of .05311624. The plan explicitly chooses the linearized result here, so I have **no finding against that choice**. This is a useful regression fixture because substituting the final SE reverses the decision. The artificial scaling is a boundary test, not evidence about the frequency of such reversals in real surveys.

For the fixed-size binomial checks:

| Successes | Relevant exact bound |
|---:|---:|
| 9,460 | Lower .939913 |
| 9,461 | Lower .940018 |
| 9,442 | Upper .949950 |
| 9,443 | Upper .950045 |

## What I could not verify

- No implementation of X343 exists. Equality of pre-change and implemented post-change estimates, SEs, serialization, plots and memory use remains unverified. My numerical equality check concerns the diagnostic and repeated unchanged fits.
- I did not run a test suite, a pilot, a census or a study. The historical coverage tables, estimated joint gate-pass probabilities and study runtime remain unreplicated.
- I did not establish corrected coverage or a corrected withholding rate for the two-cause laws. The observation-mask discrepancy suffices to invalidate reliance on the existing probe for that question.
- I did not exhaustively exercise every estimator, link, censoring mechanism, saved-result route or downstream reporting operation.
- I did not inspect any other plan row or any review or progress file.

## Commits read

| Repository | Commit |
|---|---|
| `cleverly-tmle` | `018cb8218644bfc1231fdc13ca85ad52046de3a3` |
| `cleverly-beta-plans`, X343 rev 5 | `f1957278a7bf51eb71590690fd03ea8d53f42b0c` |

## Reproduction appendix

### Shell and tools

One persistent Bash session, operated through shell execution and standard input. Git, Python, pip, shell built-ins, `stty`, `wc`, `cat`, `grep`, `sed`, `head`, `tail`, `find` and `df`.

**Apps, connectors and `gh` used — none.** No pushes, posts, test-suite runs or study runs. All created checkouts, dependencies and scripts were under `/dev/shm`.

### Command list

The following is the compact command inventory. Repeated source-range reads and script edits are consolidated by file and purpose. The probe scripts below give the final short forms, including the boundary variants.

```bash
HISTFILE=/dev/null bash --norc --noprofile -i
stty -echo
cd /dev/shm
export TMPDIR=$PWD PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 018cb8218644bfc1231fdc13ca85ad52046de3a3

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q f1957278a7bf51eb71590690fd03ea8d53f42b0c -- \
  rows/X343/plan.md rows/X343/scope.md rows/X343/probes
cd rows/X343
wc -l plan.md scope.md probes/*
cat scope.md plan.md
grep -n '^#' plan.md
sed -n '125,215p' plan.md
cat probes/{pt,zero_group,h,gate}.py
```

```bash
cd /dev/shm/tmle
export PYTHONPATH=$PWD/src
python -c 'import cleverly'
grep -A18 '^dependencies' pyproject.toml
python -c 'import sklearn,pandas'
df -h .
find src -name effect_curves.py
python -m pip install --no-cache-dir --target /dev/shm/pkg \
  narwhals cloudpickle -q
export PYTHONPATH=$PYTHONPATH:/dev/shm/pkg
python -c 'import cleverly,sklearn; print(sklearn.__version__)'
git rev-parse HEAD

P=/dev/shm/plans/rows/X343/probes
head -93 "$P/sim.py"
sed -n '97,183p' "$P/sim.py"
head -75 "$P/surv.py"
sed -n '73,109p' "$P/surv.py"
head -26 "$P/oth.py"
sed -n '26,121p' "$P/oth.py"
head -12 "$P/laws.py"
grep -nE 'constant|regimen' "$P/laws.py"
grep -nE 'haz|CAUSE|share2|walk_piece|comp\(' "$P"/{oth*,surv*}.py
grep -nE 'score|two causes|competing|hazard|^#' "$P/results.md"
sed -n '112,125p;194,227p;240,254p' "$P/results.md"

head -105 tests/unit/test_replicate_projection_fits.py
sed -n '105,126p' tests/unit/test_replicate_projection_fits.py
head -55 tests/unit/test_score_assessment_tmle.py
sed -n '81,143p' tests/unit/test_score_assessment_tmle.py
grep -nE 'MODIFIERS|log_ratio|assess_score' tests/unit/*score*py
grep -n 'def _jk1' -A6 tests/unit/test_replicate_weights.py
python -c 'from tests.unit.test_replicate_projection_fits import *;
from tests.unit.test_score_assessment_tmle import law_effect'
# The helper import failed because pytest was absent.
# The probes used the public API directly instead.
```

Source inspection, with repeated searches grouped:

```bash
cd src/cleverly
grep -rnE 'linearized|\.keeping\(|deciding_reference|sparse_rows_note|part.sparse|CONSTANT_OUTCOME_REASON|label_sparse_rows|_one_step_estimates' \
  --include='*.py' .
grep -nE 'calibrat|_corrected_scores|replicate|deciding|constant|def ' \
  effect_curves.py
sed -n '1518,1540p;2605,2840p' effect_curves.py

grep -nE 'replicat|linearized|deciding|def ' \
  inference/_projection_leverage.py
sed -n '757,916p;973,1103p;1195,1206p' \
  inference/_projection_leverage.py
grep -nE 'deciding|refit|inference|def ' inference/replicate.py
sed -n '744,770p;834,907p' inference/replicate.py
grep -A22 -E '^def (reads_refits|refit_withheld)' \
  inference/cluster_jackknife.py
grep -nE 'refit_withheld|reads_refits|keep_withheld' \
  inference/cluster_jackknife.py
grep -nE 'variance|deciding|correct|replicate|contrast|def ' \
  inference/influence.py
sed -n '1051,1206p;6610,6686p;6905,6953p' inference/influence.py
grep -nE 'scale|other' data/replicates.py

grep -nE 'sparse|deciding' estimators/base.py
sed -n '1325,1398p' estimators/_arm_leverage.py
grep -nE 'msm_design=|msm_weights=' estimators/*.py
sed -n '11160,11186p' estimators/tmle.py
grep -nE 'msm_design|msm_weights' targets/base.py
sed -n '634,694p' targets/base.py
grep -nE 'continuous|observed|submodel' msm.py
sed -n '514,520p;1448,1469p' msm.py

sed -n '364,415p' longitudinal/_structural_leverage.py
grep -nE 'survival|cause|residual|def ' longitudinal/msm.py
sed -n '1137,1154p;1184,1282p;1440,1465p' longitudinal/msm.py
grep -nE 'walk|design|replic' longitudinal/hazard.py
sed -n '4189,4297p' longitudinal/hazard.py
sed -n '1319,1343p' longitudinal/sequential.py
grep -nE 'transform|pseudo_outcome|trained_on=' longitudinal/sdr.py
grep -nE 'known|probabilities|replicate|_corrected' longitudinal/blip.py
grep -nE 'known|probabilities|contrast|msm|corrected=|replicate|competing_learner' \
  longitudinal/estimator.py
sed -n '2849,2875p;6950,6988p;10654,10669p;13364,13396p;13420,13460p;13690,13734p' \
  longitudinal/estimator.py
grep -n 'def .*frame' longitudinal/data.py
cd ../..
```

Probe execution and edits:

```bash
# Scripts created with cat > ... <<'PY' and edited with sed / sed -i.
python -Wignore /dev/shm/p
python -Wignore /dev/shm/s
python -Wignore /dev/shm/s2
python -Wignore /dev/shm/r
python -Wignore /dev/shm/t
python -Wignore /dev/shm/u
python -Wignore /dev/shm/f
PYTHONPATH=$PYTHONPATH:$P python /dev/shm/hz
PYTHONPATH=$PYTHONPATH:$P python /dev/shm/l
PYTHONPATH=$PYTHONPATH:$P python /dev/shm/hr
python - <<'PY'
from scipy.stats import beta,binom
for k in [9460,9461,9442,9443]:
    print(k,beta.ppf(.005,k,10001-k),beta.ppf(.995,k+1,10000-k))
for k,n in [(17,1600),(18,1600),(60,8500)]:
    print(k,beta.ppf(.995,k+1,n-k))
PY
python -c 'z=.005933543368683127;print(z/(z+.23167612812285454**2))'
python -c 'print((1-.8*.5*.1)**40,.9**12,.9375**24)'
python -c 'print(.02037259*.125/.25/(.02037259*.125/.25+.04724**2))'
exit
```

### Probe 1 — Independent longitudinal feasibility

This uses the supplied instrumented fit helper to expose the existing score pieces. The fixture and the diagnostic calculation are independent.

```python
import sim, numpy as np, pandas as pd

n = 600
r = np.random.default_rng(8)
v = (np.arange(n) < 24).astype(float)
a = np.arange(n) % 2
f = pd.DataFrame(dict(
    A=a, A2=np.arange(n)//2 % 2, V=v,
    X=r.normal(size=n),
    Y=r.binomial(1,.5,n)*r.uniform(0,2,n)))

for constant in (True, False):
    f.loc[:23,"Y"] = 0 if constant else np.arange(24)/15
    def fit():
        z = sim.fit(f, lambda a,w:
            [np.ones(n),np.full(n,a),v], ("1","d","v"))
        return list(z.estimates.values())[2]

    e = fit()
    pieces,J = sim.CAP["p"]
    b = pieces[1]
    g = np.linalg.inv(J).T[:,2]
    h = (b.score*(b.design@g)).sum(1)
    u = (v==1)&(f.A==f.A2)
    other = (f.Y!=0)&(f.A==f.A2)
    s2 = min(np.mean(b.residual[b.score!=0]**2),
             .25*np.mean(f.Y[other]**2))
    z = s2*sum(h[u]**2)/n**2 if constant else 0
    print(e.psi,e.plugin_std_error,e.inference,
          z,z/(z+e.plugin_std_error**2))
    again = fit()
    print(e.psi==again.psi,
          e.plugin_std_error==again.plugin_std_error)
```

### Probe 2 — Score calibration and point replicate weights

Common setup for `p`, `s`, `s2`, `r`, `t`, `u` and `f`:

```python
import numpy as np, pandas as pd
from cleverly import (CausalStudy, ConditionalContrast,
                      PointTreatment, ReplicateDesign)
from cleverly.bases import Linear,Modifiers
from cleverly.estimators import TMLE
from cleverly.msm import MSM
from cleverly.data import CausalData
from sklearn.linear_model import LogisticRegression
import cleverly.effect_curves as ec
import cleverly.inference.influence as ii

def spy(fn):
    def call(p,j,n,**kw):
        global b,J,c
        b,J,c = p[0],j,fn(p,j,n,**kw)
        return c
    return call

ec.correct = spy(ec.correct)
ii.correct = spy(ii.correct)
n = 600
a = np.arange(n)%2
r = np.random.default_rng(7)
k = 24                         # also 48 and 100
v = r.uniform(0,.02,n)
v[:k] = r.uniform(.9,1,k)
y = r.binomial(1,.4,n).astype(float)
y[:k] = 0
f = pd.DataFrame(dict(W=v,S=v,A=a,Y=y))
kw = dict(outcome_learner=LogisticRegression(),
          treatment_learner=LogisticRegression(),
          random_state=0,cross_fit=False)

def loading():
    g = b.loading.T@np.linalg.inv(J).T[:,2]
    return (b.design[:,0]@g)*b.score[:,0]
```

Score route, including the simulated status-reader check:

```python
# For the 48-row status-reader variant only:
from cleverly.inference._projection_leverage import DecidingCombination as DC
old = DC.deciding_df
DC.deciding_df = property(
    lambda self: 0. if self.coefficients[2]==1
    else old.func(self))

for scale in ("difference","log_ratio"):
    try:
        u = CausalStudy(f,design=PointTreatment(
            outcome="Y",treatment="A",adjustment=("W",)))
        effect = u.identify(ConditionalContrast(
            Modifiers(["W"]),scale=scale,model=Linear(["W"])))
        s = effect.assess_score("S",computed_from=["W"],
            score_kind="external",scale=scale,**kw)
        e = s.estimates["calibration[S]"]
        h = loading()
        x = (v-v.mean())*(2*a-1)
        z = np.mean(b.residual**2)*sum(h[:k]**2)/n**2
        print(s.status_reason,e.psi,e.plugin_std_error,
              e.inference,e.deciding[0].row_count,z)
        print([sum(x[(x*i>0)&(v>.5)]**2)/sum(x[x*i>0]**2)
               for i in (1,-1)])
    except Exception as ex:
        print(repr(ex))
```

The 24- and 100-row score variants omitted the `DC` override. The point replicate calculations were run in fresh Python processes without that override.

```python
ps = np.arange(n)//15
cols = tuple("r%d"%i for i in range(40))
for i,name in enumerate(cols):
    f[name] = np.where(ps==i,0.,40/39)
f["wt"] = 1.

# Original JK1, then other with scales 262 and 147.6.
rep = ReplicateDesign(cols,"other",scale=147.6,
                      rscales=(1.,)*40,degf=39,mse=True)
d = CausalData.from_frame(f,outcome="Y",treatment="A",
    covariates=["W"],weights="wt",replicates=rep)
m = MSM(design=lambda A,W: np.column_stack(
    [np.ones(n),np.full(n,float(A)),W["W"]]),
    terms=["1","a","v"],design_kind="known")

for route in ("linearized","refit"):
    res = TMLE(**kw,msm=m,replicate_variance=route,
               simultaneous=False).fit(d).single()
    e = next(e for name,e in res.estimates.items()
             if "[v]" in name)
    if route=="linearized":
        h = loading()
        x = (np.c_[np.ones(n),a,v]@
             np.linalg.inv(J).T[:,2])[:24]
        ne = sum(x*x)**2/sum(x**4)
        z = min(np.mean(b.residual**2),3/ne)*sum(h[:24]**2)/n**2
    print(route,e.psi,e.inference,e.plugin_std_error,
          z/(z+e.plugin_std_error**2),
          e.deciding[0].design.linearized)
```

I also checked a concentrated-weight JK1 variant with `ps=np.arange(n)%40`, base weight 30 for PSU 39 and 1 elsewhere, and multiplied every replicate column by its base weight. That variant was already withheld by the existing rule.

### Probe 3 — High early incidence with two causes

```python
import oth,numpy as np

print(oth.compzone("cr-2_40_1000_.35_1_1-identity",7))
d,m,f = oth.M_CAP()
u = oth.M.cell_outcomes(d,f)[0]
v = np.stack([x.scored_nodes[-1].trained_on for x in f],1)
print(u.sum(),v.sum(),(u&~v).sum())

(pc,_),J,_ = oth.HC["h"]
p = pc.design(np.arange(d.n))
print(p.shape,p[0],np.max(abs(p[:,3,:3])))
```

### Probe 4 — Public cross-cause contrast with replicate refits

This adapts only the permitted `surv.comp` fixture, adding JK1 columns and returning the fitted result before the fixture summarizes it.

```python
import inspect,surv
from cleverly import ReplicateDesign
from cleverly.inference._projection_leverage import combine

s = inspect.getsource(surv.comp).split("    es=")[0]
s = s.replace("    d=LongitudinalData", """
    ps=np.arange(n)%20
    cols=tuple('rw%d'%i for i in range(20))
    for i,c in enumerate(cols):
        f[c]=np.where(ps==i,0.,20/19)
    f['wt']=1.
    d=LongitudinalData""")
s = s.replace("baseline=['V','X']",
    "baseline=['V','X'],weights='wt',"
    "replicates=ReplicateDesign(cols,'JK1')")
s = s.replace("tol=1e-2",
    "tol=1e-2,competing_learner=LogisticRegression(),"
    "replicate_variance='refit'")
surv.ReplicateDesign = ReplicateDesign
exec(s+"    return res",vars(surv))

z = surv.comp("cr-2_40_1000_.35_1_1-identity",7)
names = [k for k in z.estimates if "[v" in k]
x,y = [z.estimates[k] for k in names]
print(x.inference,y.inference,x.replicate.route,
      x.deciding[0].design is y.deciding[0].design,
      combine([(1,x.deciding[0]),(-1,y.deciding[0])]))
q = z.contrast(lambda u:u[0]-u[1],names)
print(q.psi,q.inference,len(q.deciding),q.plugin_std_error)
```

The first version omitted `competing_learner` and encountered the existing explicit refusal of the default competing learner for replicate refits. Supplying the logistic learner exercised the supported route reported above.