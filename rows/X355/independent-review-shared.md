# X355 independent review, policies that share an empty history

**Verdict — Keep the derivation, but do not ship the relaxation of the withholding rule as justified. I found a failure on a new law within the stated one-SD range.**

**1 blocker · 0 major · 2 minor**

## Findings

### 1. Blocker — The newly available intervals can have poor coverage even within one outcome SD

`plans/rows/X355/plan.md:542` · `src/cleverly/inference/unseen_history.py:185–187`

**Questions (b), (c). Confidence high in the measurements, medium in the severity judgment.**

The algebra justifies reducing a sensitivity bound. It does not establish the safety of displaying the newly eligible intervals. The distinction matters because eligibility itself depends on the estimated standard error.

I constructed a two-visit law with a continuous outcome, a rare large outcome in one observed treatment history, and a late-start history with no observations. The treatment probabilities are correctly declared. Both policies randomize at both visits.

| History | Outcome law |
|---|---|
| 00 | Normal, mean 0, SD .8 |
| 10 | Normal, mean 0, SD .3 |
| 11 | Standardized Bernoulli(.04), mean 0, SD 1 |
| 01 | Unobserved, mean \(-k\sqrt{.5925}\) |

There are 1,000 people, exactly half treated initially. The second treatment probability is .5 for initially treated people and .001 otherwise. I sampled conditional on no 01 observations, an event of probability \(.999^{500}\approx .606\). This conditioning selects the samples where the change matters.

The policies have first-treatment probability .5. Their subsequent treatment probabilities after 0 and 1 are respectively (.137, .9) and (.100, .1).

The deliberately skewed outcome and choice of policy difference are a stress test. A rare expensive event driving a continuous outcome, such as medical expenditure, is a credible application. I chose the difference after a pilot on a separate seed to put the decision near the threshold.

**Results from 2,500 fresh fits.** Exactly 301 contrasts were newly shown. All 301 would have been withheld under the previous arithmetic.

| Missing-outcome displacement \(k\), in reference SDs | Covered among 301 newly shown | Coverage | All 2,500 diagnostic intervals |
|---:|---:|---:|---:|
| 0 | 262 | .870 | .962 |
| .3 | 251 | .834 | .962 |
| .4 | 246 | .817 | .962 |
| .7 | 223 | .741 | .957 |
| 1 | 187 | .621 | .944 |
| 1.5 | 135 | .449 | .916 |
| 2 | 79 | .262 | .868 |

Here \(\sqrt{.5925}=.7697\) is the population SD of the observed mixture conditional on the missing history. The values of \(k\) specify fixed laws, not sample-dependent truths. The actual fitted predictions also have estimation error.

Crucially, I checked the latter separately. **At \(k=.3\), every missing-cell prediction of both policies in all 301 newly shown fits was within one empirical outcome SD of the truth.** The largest error was .950 SD. Coverage was .834, with Monte Carlo SE .021. At \(k=0\) the maximum error was .703 SD. The rows at and above \(k=1\) should not be interpreted as satisfying the fitted-error restriction.

The mechanism is visible in the numbers.

- The empirical correlation between the estimate and its reported plug-in SE was .941.
- The mean contrast estimate was .00128 across all fits and .04619 among the newly shown fits.
- At \(k=.3\), the latter group's bias was .05047, or 1.55 SE on average. Its mean calculated shift was .01565, or .488 SE.
- The maximum new \(B\) among those fits was .49983. The minimum old \(B\) was 2.953.

The larger estimates disproportionately have larger SEs, which gets them past the cutoff. This is selection on the reported uncertainty. It occurs even at zero population displacement.

I also compared an actual fit against the parent worktree.

| | Before | Finished change |
|---|---:|---:|
| Estimate | .03374893 | .03374893 |
| SE | .03064804 | .03064804 |
| Shift | .09697931 | .01514023 |
| Status | `unseen_history_plugin` | `influence_curve` |

The new interval was \([-.0284111,.1058272]\).

**Judgment on the stopping condition.** Restricting the model-error claim to one SD is scientifically defensible independently of the replay. Changing the stopping criterion after seeing its failure does not provide independent validation. Moreover, the new example meets the restated criterion if bias means bias among the contrasts newly shown, which is the population of interest in this review.

There is an important qualification. The example does **not** disprove the fixed-mass inequality. Its unconditional bias at \(k=.3\) is .00555. The discrepancy arises from selecting estimates for display. If the intended criterion concerns only bias attributable to the missing-cell perturbation with the fitted sample held fixed, the example exposes a gap between that criterion and the practical safety claim.

**Smallest fix.** Retain the shared-error calculation as a diagnostic, restore the previous withholding decision pending independent validation of coverage among newly shown contrasts, and specify in advance whether the stopping criterion concerns conditional or unconditional performance. Include this law in that validation.

### 2. Minor — The earlier-visit test accepts reading the wrong visit

`tests/unit/test_unseen_history_shared.py:241–268` · `src/cleverly/longitudinal/unseen_history.py:301`

**Question (d). Confidence high.**

Replace `own[fit.horizon - 1]` with `own[1]` in the filing call. This uses visit 2's masses at horizon 3 while retaining horizon 3's predictions.

The existing three-visit test still passes.

| | Horizon-3 shift |
|---|---:|
| Correct implementation | .1030852219 |
| Wrong visit | .0992789351 |
| Test's earlier-visit floor | .0856581271 |

The same test correctly failed when I added an earlier visit to the saving. It detects that particular error but does not adequately distinguish which visit supplies the masses.

**Smallest fix.** Calculate the exact expected last-visit contribution on this fixture, or construct two empty visits with substantially different masses and check the result directly.

### 3. Minor — The equal-policy test does not reliably exercise the rounding correction

`tests/unit/test_unseen_history_shared.py:196–205` · `src/cleverly/inference/unseen_history.py:186–187`

**Question (d). Confidence high.**

Setting `_ROUNDING = 0` leaves `test_two_equal_policies_have_no_shift` passing in this environment, including its weighted and continuous cases.

A contrived but deterministic floating-point example with two identical records, mass .1, SD .4 and each stored shift one representable number above `.1*.4` gives:

| Rounding tolerance | Computed contrast shift |
|---:|---:|
| 0 | \(1.38777878\times10^{-17}\) |
| \(10^{-12}\) | 0 |

The production correction is useful. Its regression test depends on incidental floating-point summation.

**Smallest fix.** Add the deterministic `nextafter` case below and assert an exactly zero result.

---

## (a) Independent derivation and implementation check

**No finding in the shared-error arithmetic.**

I wrote the following derivation down before reading the shared-history paragraphs and section 17.

For a terminal missing treatment level \(a\) at row \(i\), the regression supplies the prediction without a residual observation for that level. Integration under the policy and transport through previous visits give the signed first-order coefficient

\[
m_c=\lambda_c\frac{w_i}{n}W^{(c)}_{i,t-1}q^{(c)}_t(a\mid H_i).
\]

This is a sensitivity calculation with fixed estimated masses. The weights approximate propagation through an actual refit.

At the same row, level, outcome, cause and horizon, each terminal regression estimates a common truth \(Q\). The fitted predictions \(p_c\) need not agree. Consequently,

\[
\sum_c m_c(p_c-Q)
=
\left(\sum_c m_c\right)(p_o-Q)
+\sum_c m_c(p_c-p_o).
\]

If every model error is within its respective \(\sigma_c\), a valid bound is

\[
\min\left\{
\sum_c |m_c|\sigma_c,\quad
\sigma_o\left|\sum_c m_c\right|
+\sum_c |m_c||p_c-p_o|
\right\}.
\]

The choice of the largest absolute coefficient for \(o\) is reasonable. It is not required by the identity. One could obtain a tighter bound by maximizing the absolute linear expression over the intersection of the admissible intervals for \(Q\), when that intersection exists.

The code implements the displayed conservative bound. It aligns the union of row-level indices, computes the saving separately at each such index, and subtracts savings grouped by cause and horizon.

### Small hand calculation

I used one shared cell and three means with signed masses \((.15,-.12,.02)\), predictions \((.4,.5,.6)\), and SDs \((.4,.3,.5)\).

- Separate bound \(=.15(.4)+.12(.3)+.02(.5)=.106\).
- Shared uncertainty \(=.4|.15-.12+.02|=.020\).
- Prediction discrepancy \(=.12(.1)+.02(.2)=.016\).
- Final bound \(=\min(.106,.036)=.036\).

`UnseenShift.shift` returned `0.036000000000000004`.

### Scope of the identity

| Case | Judgment |
|---|---|
| Unequal policy weights | Use the signed residual mass. Partial cancellation is correct. |
| Only some histories shared | Cancel only matching row-level terms. Other histories retain their contributions. |
| Different terminal predictions | The discrepancy term is necessary. |
| Earlier visits | Continuation values generally depend on the future policy. Keeping the separate sum is justified. Identical continuations could permit a further refinement. |
| Ratios and nonlinear contrasts | Use the gradient on the inference scale. The statement is first order. |
| Working-model coefficients | Row-specific loadings matter. Keeping the existing separate calculation is conservative. |
| Clusters | Change the variance calculation, leaving the row-level error identity intact. My 100-cluster probe changed the SE from .021174 to .020210 and left the shift at .0132658. |
| Cross-fitting | A fold-specific prediction still estimates the same row-level truth. |
| Hazard model | Path matching and survival weighting would require a separate argument. The existing exclusion is justified. |
| SDR | The terminal conditional outcome target is common. Earlier policy-specific pseudo-outcomes generally are not. |
| Sequential IPW | Retaining the sum is appropriate because the terminal regression justification is absent. |
| Fitted tilts and pooled isotonic levels | Retaining the sum is a reasonable conservative restriction. |

The plan's derivation agrees with mine. Its use of a triangle inequality can be conservative even when the predictions are known. That is acceptable for the stated purpose.

## (b) Would I make the change without the registered study?

**Yes to the calculation. No to adopting the relaxed reporting rule on the existing evidence.**

I would independently introduce the common-truth correction. It follows from the estimand at the terminal visit and handles unequal predictions without assuming identical policies.

Whether that correction should release previously suppressed intervals is a separate empirical decision. Finding 1 is why I would currently retain the old release rule.

## (c) Was the restatement justified?

**Partly.** A one-SD sensitivity analysis can legitimately exclude larger errors from its mathematical guarantee. The previously identified .767 coverage case remains an important practical limitation, particularly for rare risks.

The restatement does not resolve selection among newly displayed contrasts. My within-range results make the practical version of the new stopping condition fail. I would withdraw the release-rule relaxation and retain the calculation for further evaluation.

## (d) Mutation checks

I invoked individual test functions directly against in-memory changes, restoring each change before the next. I did not run a test suite.

| Part removed or changed | Result |
|---|---|
| Entire shared saving | Test failed |
| Prediction discrepancy | Failed |
| Largest-mass reference selection | Failed |
| Rowwise netting replaced by global netting | Failed |
| Alignment of unequal index sets | Failed |
| Observation weights | Failed |
| Label lookup by row | Failed |
| Prediction by treatment arm | Failed |
| Continuous-outcome rescaling | Failed |
| Gradient magnitudes | Failed |
| Cause separation | Failed |
| Horizon separation | Failed |
| IPW exclusion | Failed |
| Adding earlier-visit saving | Failed |
| Positive-part cap on savings | Failed for three and four means, passed for two |
| Zero-gradient exclusion | Failed |
| Nonfinite-total guard | Failed |
| Reading visit 2 instead of the last visit | **Survived** |
| Rounding tolerance | **Survived** |

Removing the hazard exclusion also survived a non-hazard SDR test, as expected. The permitted test file contains no hazard or tilt fit. I cannot credit it with testing those exclusions. In particular, T12 lists a tilt, which I did not find in this file.

The original randomized admissible-error checks passed for two, three and four means. An intentionally excessive saving failed that check.

## (e) Docstrings and messages

**No material finding in the specified docstrings.**

The `_shared_saving` inequality is true under the stated error assumption. `UnseenShift.shift` correctly describes the subtraction. `_last_visit` correctly distinguishes arm-specific predictions from predictions for a single assigned level.

The phrase “how far the mean moves per unit of error” in `LastVisitErrors.mass` would be more precise with “estimated first-order” added. The actual movement of a refit depends on nuisance estimation and targeting.

The withholding exception observed during the probes accurately explained the missing-history issue and the availability of `plugin_std_error` and `plugin_interval`. I did not inspect unrelated message implementations.

---

## Reproduction record

### Coverage probe

Short form of the final simulation. The test helper supplies the policy constructors and learner options. The balanced first allocation and conditioning on no 01 observations are intentional.

```python
from tests.unit.test_unseen_history_shared import *

rng = np.random.default_rng(173)
out = []

for j in range(2500):
    n = 1000
    a, b = rng.integers(2, size=(2, n))
    a = np.arange(n) % 2
    b *= a
    f = pd.DataFrame(dict(
        A1=a, A2=b, W=rng.normal(size=n), half=.5,
        Y=np.where(
            b,
            (rng.binomial(1, .04, n)-.04)/np.sqrt(.0384),
            rng.normal(size=n)*np.where(a, .3, .8)
        )
    ))
    f["g"] = np.where(a, .5, .001)
    f["ng"] = 1-f.g
    ps = {"hi": (.5, .137, .9), "lo": (.5, .1, .1)}
    opts = LEARNERS | dict(
        n_folds=1, reference="lo",
        outcome_learner=LinearRegression()
    )
    r = quiet(lambda: LTMLE(
        {k: plan(k, *v) for k,v in ps.items()}, **opts
    ).fit(
        f, outcome="Y", treatment=["A1","A2"],
        baseline=["W"],
        treatment_probabilities={
            "A1": {0:"half", 1:"half"},
            "A2": {0:"ng", 1:"g"}
        }
    ))
    x = r["ate_regimen[hi vs lo]"]
    s = f.Y.std(ddof=0)
    p = np.concatenate([
        u.steps[1].targeted_by_arm[a == 0, 1]
        * np.ptp(f.Y) + f.Y.min()
        for u in r.fits.values()
    ])
    old = sum(r[mean(k)].unseen.shift for k in ps)
    shown = x.inference != UNSEEN
    ci = x.ci if shown else x.plugin_interval
    out.append([
        x.psi, x.plugin_std_error, x.unseen.shift,
        old, shown, *ci, s, p.min(), p.max()
    ])

x,se,b,old,v,lo,hi,s,m,M = np.array(out).T
new = (v > 0) & (old >= se/2)

for k in [0,.3,.4,.7,1,1.5,2,3]:
    q = -k*np.sqrt(.5925)
    truth = .0185*q
    hit = (lo <= truth) & (truth <= hi)
    admissible = np.maximum(abs(m-q), abs(M-q)) <= s
    print(k, new.sum(), hit[new].sum(), hit[new].mean(),
          hit.mean(), (new & admissible).sum(),
          (x[new]-truth).mean(),
          np.mean((x[new]-truth)/se[new]))

print(np.corrcoef(x,se), np.mean(b[new]/se[new]))
```

Only the missing outcome law changes across the rows of the coverage table. It cannot change a fit in this conditional experiment. Reusing the same 2,500 samples therefore gives paired comparisons of coverage for different fixed truths.

**Pilot and comparison variants.** The pilot used seed 73, initially random first allocation, and differences .034 and .040. I discarded the pilot with half probabilities declared at both visits. The correctly declared pilot used balanced allocation, `.001` at the missing arm and difference .040. Declaring zero there was rejected as unidentified. I stopped the pilots once they had served their calibration purpose. The final run used seed 173 and difference .037. The parent comparison executed the same generator under the other source path, importing the fixture constructors without the new inference classes. For the cluster probe I assigned `f["cl"]=np.arange(n)//10` and supplied `id="cl"`.

### Hand calculation and rounding probe

```python
from cleverly.inference.unseen_history import (
    LastVisitErrors, UnseenShifts, UnseenShift
)
import numpy as np

def calc(g, sd, p, m):
    items = tuple(
        LastVisitErrors(np.array([0]), np.array([v]),
                        np.array([q]), z)
        for v,q,z in zip(m,p,sd)
    )
    rec = UnseenShifts(
        tuple("abc"[:len(g)]), np.array(sd)*m,
        items, ((None,2),)*len(g)
    )
    return UnseenShift(rec, np.array(g)).shift

print(calc([1,-1,1], [.4,.3,.5],
           [.4,.5,.6], [.15,.12,.02]))

item = LastVisitErrors(np.array([1]), np.array([.1]),
                       np.array([.3]), .4)
rec = UnseenShifts(
    ("a","b"), np.full(2, np.nextafter(.1*.4,1)),
    (item,item), ((None,2),)*2
)
print(UnseenShift(rec, np.array([1.,-1.])).shift)
```

### Mutation probes

Short form of the mutation harness, using the future-annotations import when recompiling the functions.

```python
from __future__ import annotations
import inspect, textwrap
import tests.unit.test_unseen_history_shared as t
import cleverly.inference.unseen_history as i
import cleverly.longitudinal.unseen_history as l
import cleverly.longitudinal.estimator as est

def change(mod, name, old, new, check, *args):
    fn = getattr(mod, name)
    src = textwrap.dedent(inspect.getsource(fn))
    assert old in src
    exec(src.replace(old,new), vars(mod))
    if name == "with_unseen_histories":
        est.with_unseen_histories = l.with_unseen_histories
    try:
        getattr(t, "test_"+check)(*args)
        print("survived", old)
    except AssertionError:
        print("failed", old)
    finally:
        setattr(mod,name,fn)
        est.with_unseen_histories = l.with_unseen_histories

def prop(old,new,check):
    saved = i.UnseenShift.shift
    src = textwrap.dedent(inspect.getsource(saved.fget))
    exec(src.replace(old,new),vars(i))
    i.UnseenShift.shift = i.shift
    try:
        getattr(t,"test_"+check)()
    finally:
        i.UnseenShift.shift = saved
```

The substitutions used with that harness were:

```python
# _shared_saving, one replacement at a time
[
 ("return float", "return 0 #"),
 ("together +=", "together += 0 *"),
 ("np.argmax(np.abs(mass)", "np.argmin(np.abs(mass)"),
 ("np.abs(mass.sum(axis=0))", "abs(mass.sum()) / shared.size"),
 ("np.maximum(apart - together, 0.0)", "apart - together"),
 ("mass[row, at] = slope", "mass[row, at] = np.sign(slope)"),
 ("at = np.searchsorted(shared, item.index)",
  "at = np.arange(len(item.index))")
]

# with_unseen_histories
[
 ("own[fit.horizon - 1]", "own[1]"),
 ("regressions and", "True and"),
 ("and fit.hazard is None", "")
]

# _last_visit
[
 ("np.asarray(fit.obs_weights, dtype=float)[:, None]", "1"),
 ("index // n_levels", "index * 0"),
 ("reshape(-1)[index]", "reshape(-1)[index-1]")
]

# UnseenShift.shift
[
 ("self.record.horizons[position]",
  "self.record.horizons[position][0]"),
 ("self.record.horizons[position]",
  "self.record.horizons[position][1]"),
 ("if not np.isfinite(apart):", "if False:"),
 ("self.gradient != 0.0",
  "np.ones_like(self.gradient,dtype=bool)")
]
```

I separately replaced `UnseenHistory.last_on` with `lambda self,span:self.last`, set `i._ROUNDING=0`, and replaced the saving with `sum(x.sd*x.mass.sum() for x in errors)`. Each change was isolated.

The additional earlier-visit mutant combined the last and earlier mass records.

```python
import sys
original = l._last_visit

def early(data,fit,visit,sd):
    if fit.horizon == 3:
        earlier = sys._getframe(1).f_locals["own"][1]
        a = original(data,fit,visit,sd)
        b = original(data,fit,earlier,sd)
        if a and b:
            return i.LastVisitErrors(
                np.r_[a.index,b.index+100000],
                np.r_[a.mass,b.mass],
                np.r_[a.prediction,b.prediction],sd)
    return original(data,fit,visit,sd)

l._last_visit = early
try:
    t.test_an_earlier_visit_keeps_the_sum()
finally:
    l._last_visit = original
```

### Shell commands and tools

One persistent Bash session, through the shell execution and stdin tools only. No app, connector, browser, `gh`, external posting, push, study execution, or test-suite execution. The following is the compact command record, with repeated inspections grouped and the Python heredocs represented by the probes above.

```bash
HISTFILE=/dev/null bash --noprofile --norc
stty -echo
export TMPDIR=/dev/shm PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
cd /dev/shm

git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-wxqcm9 main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 21e0d5f9ed1596c908a3574704b7f82a24294df1
git worktree add -q --detach /dev/shm/before 452e02c1b73^

cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
  https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git fetch -q origin 8025e099d877f12855ad73fff24709af191481d0
git checkout -q 8025e099d877f12855ad73fff24709af191481d0 \
  -- rows/X355/plan.md
cd /dev/shm/tmle

p=../plans/rows/X355/plan.md
i=src/cleverly/inference/unseen_history.py
l=src/cleverly/longitudinal/unseen_history.py
e=src/cleverly/longitudinal/estimator.py
t=tests/unit/test_unseen_history_shared.py

git rev-parse HEAD 452e02c1b73^
git -C ../before rev-parse HEAD
git rev-parse --short HEAD
git log --oneline 452e02c1b73^..HEAD -- "$i" "$l" "$t"
git log --format='%h' \
  f51e492abcafd6dc01df7cb9e5a55061c49ca4ff..HEAD \
  -- "$i" "$l" "$t"
git diff --stat 452e02c1b73^ HEAD -- "$t" "$l" "$i"
git diff 452e02c1b73^ HEAD -- "$l" | grep -E 'levels|kept|shared|tilt|^@@'
git diff 452e02c1b73^ HEAD -- "$i" | grep '^+' | grep -E 'sum|shift|horizon'
git diff 452e02c1b73^ HEAD -- "$t" | grep '^+def test'

grep -nE '^#+ (2\.[2367]|1[78]|T1[23])|Policies that share an empty history|^.{0,8}T1[23]\b' "$p" | cut -c1-85
sed -n '70,125p;268,/^#/p;346p' "$p"
grep -nE '^(class| *def) |last_visit|shared_saving' "$i" "$l"
grep _ROUNDING "$i"
cat "$t"
grep -nE '^def test|tilt|cluster|hazard' "$t"
nl -ba "$t" | sed -n '55,62p;351,370p'
nl -ba "$i" | sed -n '53,104p;167,188p'
nl -ba "$l" | sed -n '154,161p;237,336p'
grep -rnE 'with_unseen_histories\(|\.last_on\(|UnseenShifts\(' \
  src/cleverly --include='*.py'
sed -n '6407,6431p;10826,10838p;15238,15249p' "$e"
nl -ba "$e" | sed -n '6390,6409p'

cat > ../derivation <<'EOF'
# Independent fixed-mass derivation reproduced in (a).
EOF
sed -n '126,155p;538,$p' "$p" | head -100
nl -ba "$p" | sed -n '541,545p'

export PYTHONPATH=$PWD/src:$PWD
python -c 'import tests.unit.test_unseen_history_shared'
python -c 'import sklearn,cleverly'
python -m pip install -q --disable-pip-version-check \
  --no-cache-dir --target ../deps pytest
export PYTHONPATH=$PYTHONPATH:/dev/shm/deps
install_dep() {
  python -m pip install --disable-pip-version-check -q \
    --no-cache-dir --target ../deps --no-deps "$@"
}
install_dep narwhals
install_dep cloudpickle
python -c 'from tests.unit.test_unseen_history_shared import *; r=fitted(panel(),PLANS,reference="even"); x=r["ate_regimen[wide vs even]"]; print(x.psi,x.se,x.inference)'

# Probe scripts created with cat heredocs and revised with sed -i.
python ../probe.py
python -i ../probe.py
python -c 'import sys;sys.path.append("..");import probe;probe.sim(3000,.040)' > ../log 2>&1 &
python ../stats.py
python -c 'import sys;sys.path.append("..");import known;known.sim(3000,.040)' > ../klog 2>&1 &
python -c 'import sys;sys.path.append("..");import known;known.sim(2500,.040)' > ../klog 2>&1 &
python ../kt.py
kill 869
kill 910
python -c 'import sys;sys.path.append("..");import known;known.sim(2500,.037)' > ../flog 2>&1 &
python ../ft.py

sed '/^from cleverly.inference.unseen_history/d;/^def mean/,$d' \
  "$t" > ../helper.py
PYTHONPATH=/dev/shm/before/src:$PYTHONPATH python ../compare.py
python ../compare.py
python ../mut.py
python ../extra.py
python ../more.py
python ../cluster.py

# Repeated output, temporary script and process checks.
pwd
jobs
ps -p 869,910,932,933,944 -o etime,time,stat
wait 1022
wait 1030
ls ../out* ../true* ../final*
cat ../derivation ../probe.py ../known.py ../mut.py ../ft.py
cat ../mlog ../m2 ../elog ../morelog ../flog
tail ../log ../klog ../oldlog ../newlog
head -1 ../new2
grep '^9 ' ../old2
tail ../clog ../clog2 ../clog3 ../clog4
python ../ft.py
exit
```

The script revisions included correcting a constant baseline, using `plugin_std_error` for withheld estimates, correcting the declared treatment probabilities, switching to the fresh simulation seed, and trying `cluster`, `clusters`, `cluster_id`, then the supported `id` argument. The mutation harness also required updating the estimator's imported function reference after replacing its defining function.

### Scope and limitations

I checked the finished source at `21e0d5f9ed15`, the relevant changes `452e02c1b73`, `364f4580a5f`, `e1e2cfeb0ff`, and their combined difference from `1ba609f0c3d1`, the parent worktree. I used the supplied base for the scoped history check and the supplied plan revision `8025e099d877`.

The shared-error inequality, row and arm alignment, unequal gradient handling, prediction discrepancy, observation weights, and cluster separation were sound in the checks performed.

I did not independently validate hazard fits, fitted tilts, working-model fits, bootstrap behavior, or the registered study. I did not measure the coverage law under SDR or cross-fitting. The measured failure concerns the ordinary one-fold iterated-mean fit and conditional coverage among newly displayed contrasts. It should not be generalized into a claim that the shared-error inequality itself fails.