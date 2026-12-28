# X337 independent review, bounded hazard walks

**Verdict — Changes requested.** The new check repairs genuine convergence failures, but its documented guarantee is too strong and the new tests do not establish that the change of likelihood is necessary.

**0 blockers · 2 major · 1 minor**

## Findings

### Major 1 — A converged fit can exceed the advertised 5% limit

**Questions 1, 2** · `src/cleverly/longitudinal/hazard.py:3960–3972`, `docs/technical-reference/longitudinal-tmle.md:298–301`

The per-horizon algorithm checks the secant candidate against the event likelihood. When that candidate fails, it accepts the fallback without checking its event likelihood.

I reproduced this with a deliberately simple, contrived, one-visit public `LTMLE` fit. Each treatment arm has 40 observations, equally divided between two baseline strata. The starting hazards are .08 and .46, the upper bound is .5, and the observed event counts in the strata are zero and 14.

| Quantity | Result |
|---|---:|
| Initial event loss | 32.472304 |
| Permitted loss | 34.095919 |
| Returned event loss | 37.574275 |
| Increase | **15.71%** |
| Final relative score | 1.33 × 10⁻¹⁶ |
| Iterations | 1 |
| Converged | True |

With 18 events instead of 14, the increase was **43.45%**, also with convergence.

These examples give the correct empirical arm means, .35 and .45 respectively. They demonstrate a violated safeguard, not a wrong risk estimate. The observed event rates in the high stratum exceed the declared bound, which makes these stress cases particularly relevant to the distinction between the two losses.

**Confidence — high.**

**Smallest fix —** State explicitly that the limit applies to secant proposals and one-step proposals, and that the per-horizon fallback is exempt. If the intended guarantee really covers every accepted step, check the fallback too and define the failure behavior. Add the example above before imposing that stronger rule, since rejecting its fallback would discard a solved estimating equation.

### Major 2 — Every new bounded regression case passes with the old likelihood

**Question 6** · `tests/unit/test_outcome_floor_hazard.py:112–174`, `tests/unit/test_survival_node_bounds_design.py:530–543`

I replaced `event_loss` with `walk_loss`, leaving the wider allowance intact. **All four new bounded checks passed**, including the two individual design fixtures.

The high-bound test compares the limit with the same function used to construct it. It also evaluates a manually moved state without asking the solver to accept or reject it.

I found a replacement witness using the valid-bound simulation described under question 5, seed **1074**, upper bound .12.

| Algorithm | Correct event check | Old loss with 5% |
|---|---:|---:|
| Per-horizon convergence | Yes, 3 iterations | No, 15 iterations |
| Treated risk | .452224 | .431059 |
| One-step convergence | Yes, 13 steps | No, 25 steps |
| Treated risk | .453246 | .448220 |

For the per-horizon solution, event loss went from 515.378881 to 516.305901, a rise of **0.180%**. Quasi-binomial loss went from −6.591869 to −5.968779, a rise of **9.45% of its initial absolute value**. This distinguishes the two implementations directly.

**Confidence — high.**

**Smallest fix —** Add seed 1074 for both algorithms. Assert convergence, compare event loss against an independently calculated multinomial likelihood, and assert that the quasi-binomial loss crosses the 5% threshold. Add a stationary-fallback iteration-count assertion and a bounded one-step trace assertion.

### Minor 1 — The explanation of the quasi-binomial loss is inaccurate

**Question 1** · `src/cleverly/longitudinal/hazard.py:3511–3515`, `docs/technical-reference/longitudinal-tmle.md:1522–1528`

The documentation says the quasi-binomial loss grows without limit as a hazard approaches its bound, and that the bounded step lowers this loss.

Neither statement holds generally. With lower bound zero, upper bound .12, and an observed event, the transformed response is 8⅓. As the scaled probability approaches one, its negative quasi-log-likelihood tends to **negative infinity**. A non-event gives positive infinity. The implemented clip keeps both finite.

Moreover, the seed-1074 solution above actually **increased** aggregate quasi-binomial loss. The secant algorithm seeks a score root and need not descend the frozen-direction objective.

**Confidence — high.**

**Smallest fix —** Explain that quasi-loss can have either sign and can change sharply near a bound. Distinguish the fluctuation's score identity from a descent guarantee for the entire solver.

## Results by question

### (1) Is this the likelihood the bounded update should improve?

**No, as an optimization objective. Yes, as the observed-event likelihood used for a safety check.**

For one person-node, write \(y_j=dN_j\), \(\lambda_j=l_j+s_jp_j\), \(s_j=u_j-l_j\), and \(p_j=\operatorname{expit}(\theta_j)\). The bounded fluctuation sets

\[
\theta_j(\epsilon)=\theta_j+s_j\epsilon h_j.
\]

The actual event log-likelihood is

\[
\ell_E=\sum_j y_j\log\lambda_j+
(1-\sum_j y_j)\log(1-\sum_j\lambda_j).
\]

Its derivative is

\[
\ell_E'=
\sum_j s_j^2p_j(1-p_j)h_j
\left[
\frac{y_j}{\lambda_j}
-\frac{1-\sum_k y_k}{1-\sum_k\lambda_k}
\right].
\]

The targeting score instead follows from the quasi-log-likelihood, with \(z_j=(y_j-l_j)/s_j\),

\[
\ell_Q=\sum_j[z_j\log p_j+(1-z_j)\log(1-p_j)],
\qquad
\ell_Q'=\sum_jh_j(y_j-\lambda_j).
\]

These derivatives are for freely moving logits. Clipping introduces one-sided derivatives. Summing over at-risk person-nodes with the walk weights gives the corresponding empirical objectives.

**No finding** in `_event_terms` or `event_loss` as implementations of the weighted event loss. The two derivatives explain why allowing some event-loss increase can be reasonable. They provide no particular percentage.

### (2) Why 5%? Can divergence or oscillation pass as convergence?

The documented justification is empirical. The reported favorable examples rose by at most 1.7%, and one bad example rose by 872%. That leaves a large interval for choosing a threshold. There is no demonstrated separation at 5%.

The convergence decision still uses the score or declared stopping rule. The changed allowance admits candidates to the walk but does not itself declare convergence.

I looked for a false convergence in 60 additional two-fold tree fits, 500 observations, six visits, intercept −5, visit-2 upper bound .9, seeds 0–59.

- 41 converged within 12 iterations.
- Five converged despite an intermediate increase in relative score.
- The largest returned risk across all 60 was .187840.
- The largest final-to-initial event-loss ratio was .966643.

I also reproduced the known unguarded seed 836. At 15 iterations it returned a control risk of .9999999992, loss ratio 9.723879, and `converged=False`. An enforced 5% limit returned .097861 with convergence on that unbounded example.

**No finding of a divergent or persistently oscillating fit newly reported as converged.** The fallback exception in major 1 remains. The search does not establish that the threshold is safe universally.

### (3) Can estimates change without `node_bounds=`?

**No finding.**

I compared parent and commit on 20 independent logistic fits and eight tree fits covering both algorithms. All 84 point estimates matched bit for bit. The logistic-fit variances matched too.

The code supports this result. Without active bounds, `event_loss` delegates to `walk_loss`, the original slack is retained, and `_event_terms` preserves the original arithmetic.

### (4) Does ending the stationary fallback early preserve the estimate?

**No finding for the estimate.** Diagnostic metadata can change.

I constructed a pinned one-visit fit with starting predictions .6, upper bound .5, and 26 events in 40 observations per arm.

| Result | Parent | Commit |
|---|---:|---:|
| Risk | .49975 | .49975 |
| Relative score | .15025 | .15025 |
| Iterations | 8 | 0 |
| Converged | False | False |
| Failure | `max_iter_reached` | `bounds_pinned` |

The fallback is deterministic given the state and inputs. Equal logits preserve the hazards, scores, next direction and fallback. Repeating the step cannot improve this estimate. The change in failure classification follows from `_classify` at `hazard.py:3835–3845`.

### (5) Independent convergence, estimate and coverage comparison

I used a three-visit survival law with \(W\sim N(0,1)\), treatment probability \(\operatorname{expit}(W)\), and hazard

\[
\lambda_t=\operatorname{expit}(-2.3+.8W+.5A+.1t).
\]

At visit 2 I capped the **true hazard** at the declared upper bound. Thus both bounded simulation laws satisfy their bounds. I used 500 observations, logistic learners, one fold, and 15 maximum iterations. The initial binding percentages below count observed-arm predictions within 0.1% of the cap across rows.

| Upper bound | Draws | Binding | Parent converged | Commit converged | Draws with changed estimates |
|---|---:|---:|---:|---:|---:|
| None | 20 | — | 20 | 20 | 0 |
| .60 | 100 | .914% | 100 | 100 | 0 |
| .12 | 100 | 26.738% | 88 | 100 | 13 |

For the frequently binding case, the largest absolute changes in treated risk, control risk and risk difference were .02868, .03417 and .03130. Among the 88 pairs where both converged, only one changed, by at most .0000141.

I integrated the intervention risks over the normal distribution, splitting the numerical integral at the cap. At .12 the truths were .406411, .306545 and .099866.

**Empirical 95% Wald coverage, out of 100 draws**

| Bound | Version | Treated | Control | Difference |
|---|---|---:|---:|---:|
| .60 | Both | 95 | 96 | 91 |
| .12 | Parent, all returned estimates | 97 | 97 | 95 |
| .12 | Commit | 96 | 97 | 95 |
| .12 | Parent, failures counted as misses | 85 | 85 | 84 |

On the 13 changed draws alone, coverage was 13/13, 13/13 and 12/13 for the parent, versus 12/13, 13/13 and 12/13 for the commit.

**No finding of material coverage deterioration.** The convergence improvement is clear in this sample. The coverage comparison is small and cannot resolve percentage-point differences reliably.

### (6) Do the tests fail without each part?

I called the two new bounded test methods individually with isolated monkeypatches. I also called the two individual design regression fixtures for the likelihood and slack mutations.

| Removed or altered part | Accepts solution | High-bound check | Design 16 / 37 |
|---|---|---|---|
| Event loss replaced by quasi-loss | Pass | Pass | Pass / Pass |
| Bounded slack reset to .001 | Fail | Fail | Pass / Pass |
| Stationary fallback break removed | Pass | Pass | — |
| One-step candidate uses quasi-loss | Pass | Pass | — |
| Trace records event loss instead | Pass | Pass | — |
| Secant likelihood rejection disabled | Fail | Pass | — |

The first two test methods exercise per-horizon fits. The design fixtures were called individually, without running their study. A dash indicates an unexecuted combination.

**Finding — major 2.** The new cases distinguish the slack but miss the central likelihood substitution. They also leave the stationary exit and bounded one-step behavior insufficiently protected.

## Review record

**Sound checks.** The event-loss formula and masking, unchanged unbounded estimates in the comparisons, stationary-fallback estimate equivalence, and improved convergence under frequently binding valid bounds.

**Limits.** I did not run a test suite, the registered study, or the full 300-draw comparison. I did not reproduce its exact 28 failures, establish a general false-root exclusion theorem, or probe every competing-risk, weighting and longitudinal configuration. Coverage here uses estimate ± 1.96 standard errors.

**Commits read**

- Change `d6dc58b648fe9b7991fdb7fe1973aa15ae64821f`
- Parent `c4a21b714810577e9ee94ee45dd94baaf6fff188`
- Plan and scope `271dfe5be6aac98364035a93f28fc58f498c47f7`

**Tools.** One persistent Bash shell, Git, Python and ordinary shell utilities. No app, connector, browser, `gh`, external posting or push. All created files were under `/dev/shm`.

### Commands used, in short form

Repeated inspection and output-polling commands are grouped. Probe filenames correspond to the scripts below.

```bash
bash --noprofile --norc
unset HISTFILE
cd /dev/shm
export HOME=$PWD TMPDIR=$PWD OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1

git clone -q --filter=blob:none --no-checkout \
 https://github.com/esbraun/cleverly-tmle.git tmle
cd tmle
git fetch -q origin claude/project-thread-mf2t03 main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q d6dc58b648fe9b7991fdb7fe1973aa15ae64821f
git worktree add -q ../base c4a21b71481
cd /dev/shm
git clone -q --filter=blob:none --no-checkout \
 https://github.com/esbraun/cleverly-beta-plans.git plans
cd plans
git checkout -q 271dfe5be6aac98364035a93f28fc58f498c47f7 \
 -- rows/X337/plan.md rows/X337/scope.md
cd /dev/shm/tmle
git --no-pager show d6dc58b6
git rev-parse HEAD HEAD^
git -C ../base rev-parse HEAD
stty -echo

wc -l ../plans/rows/X337/{plan,scope}.md
cat ../plans/rows/X337/scope.md
grep -inE 'hazard|claim|range' ../plans/rows/X337/plan.md
sed -n '247,259p' ../plans/rows/X337/plan.md

h=src/cleverly/longitudinal/hazard.py
head -50 "$h"
sed -n '82,102p;1252,1275p;1350,1365p;3245,3276p;
3456,3469p;3562,3587p;3623,3656p;3806,3850p;
3934,4009p;4080,4144p;4157,4249p;4625,4668p;5045,5081p' "$h"
grep -nE 'quasi|loss_limit|walk_loss|solve_per_horizon|converged|survival|incidence|hazards|moved|reclipped' "$h"
grep -nE 'loss_limit|walk_loss|max_iter|class LTMLE' \
 src/cleverly/longitudinal/*.py
grep -nE 'def .*error|def .*interval' src/cleverly/*/*.py
head -74 tests/unit/test_outcome_floor_hazard.py
sed -n '75,90p;198,218p' tests/unit/test_outcome_floor_hazard.py
sed -n '25,65p' tests/unit/test_outcome_floor_fits.py
grep -nE 'def |targeting=|node_bounds|loss_limit|one_step' \
 tests/unit/{test_outcome_floor_hazard,test_hazard_walk_blocks,test_survival_node_bounds_design}.py
grep -A14 '^dependencies' pyproject.toml
grep -nE 'pyarrow|pytest|study' pyproject.toml
python -V
python -m pip list | grep -Ei 'scikit|narwhal|cloudpickle|pandas'
export PYTHONPATH=/dev/shm/deps:src:.
python -m pip install -q -t ../deps narwhals cloudpickle pytest
python -m pip install -q -t ../deps pyarrow
export PYTHONWARNINGS=ignore
python -c 'import sklearn,narwhals,cloudpickle'
python -c 'import tests.unit.test_outcome_floor_hazard'
python -c 'import tests.unit.test_survival_node_bounds_design'
# Inspected vars() of a bounded fit's estimate and hazard record.

# Wrote the following scripts with cat heredocs and sed.
python ../p.py > ../new &
PYTHONPATH=../base/src:.:../deps python ../p.py > ../old &
python ../stats.py
python ../stress.py > ../stress &
python ../q.py > ../q &
python ../mut.py > ../mut &
python ../one.py
python ../two.py > ../two &
python ../stop.py &
PYTHONPATH=../base/src:.:../deps python ../stop.py &
python ../tree.py > ../tree &
python ../bits.py > ../bn &
PYTHONPATH=../base/src:.:../deps python ../bits.py > ../bo &
diff ../bo ../bn
python ../design.py > ../design &
python ../osc.py > ../osc &
python ../find.py > ../find &
python ../curve.py
python ../w.py
# Inline Python for paired differences and split-integral coverage.
# Output inspection and resource checks
cat ../{mut,design,tree,two,find,bn}
head ../{old,new,q,stress,osc}
tail ../{old,find}
wc -l ../{old,new,osc,bn,bo}
sort -k5nr ../stress | head
sort -k4nr ../q | head
grep '^0.12 74 ' ../{old,new}
awk '$3==0 {print $2,$4}' ../old
awk 'NF==7 {n++;c+=$2;u+=($6>0&&$2);
 if($5>m)m=$5;if($4>z)z=$4} END{print n,c,u,m,z}' ../osc
jobs
ps -o pid,time,etime,comm -p 847,881
df -h /dev/shm
```

### Probe scripts, in short form

The snippets below consolidate repeated imports, print statements and file-writing wrappers. The `survival`, `tree_fit`, `KnownClass` and `half` helpers come from the reviewed repository's unit-test support. No test runner was used.

**Paired fits, `p.py`**

```python
from tests.unit.test_outcome_floor_hazard import *
orig = hz.solve_per_horizon

def spy(s, i, *args, **kw):
    global ratio, bind
    z, h = orig(s, i, *args, **kw)
    ratio = (hz.event_loss(z,i)/hz.event_loss(s,i)
             if hasattr(hz,"event_loss") else 0)
    bind = (i.at_observed(s.hazards)[:,1,0] >= cap*.999).mean()
    return z, h

hz.solve_per_horizon = spy

def draw(seed, cap, n=500, b=.8, c=-2.3, g=1):
    rng = np.random.default_rng(seed)
    w = rng.normal(size=n)
    a = rng.binomial(1, expit(g*w))
    f = dict(W=w, A=a.astype(float))
    y = np.zeros(n)
    for t in (1,2,3):
        p = np.minimum(cap if t==2 else 1,
                       expit(c+b*w+.5*a+.1*t))
        y = np.maximum(y, rng.random(n)<p)
        f["Y"+str(t)] = y
    return survival(pd.DataFrame(f), 3, n_folds=1,
        outcome_learner=LogisticRegression(C=100),
        treatment_learner=LogisticRegression(C=100),
        node_bounds={2:(0.,cap)} if cap<1 else None,
        max_iter=15)

def out(j,r):
    h = next(iter(r.fits.values())).hazard
    print(cap,j,int(h.converged),h.n_iter,ratio,bind,
          *[v for e in r.estimates.values()
            for v in (e.psi,e.variance)],flush=True)

if __name__ == "__main__":
    for cap in (1.,.6,.12):
        for j in range(20 if cap==1 else 100):
            out(j,draw(1000+j,cap))
```

**Coverage and bits, `stats.py` and inline refinements**

```python
import numpy as np
from scipy.special import expit
from scipy.integrate import quad

for cap in (1.,.6,.12):
    q = []
    for a in (1,0):
        def density(w):
            p = expit(-2.3+.8*w+.5*a+.1*np.arange(1,4))
            p[1] = min(p[1],cap)
            return (1-np.prod(1-p))*np.exp(-w*w/2)/np.sqrt(2*np.pi)
        cuts = [(np.log(cap/(1-cap))+2.1-.5*a)/.8] if cap<1 else []
        q.append(quad(density,-10,10,points=cuts)[0])
    q.append(q[0]-q[1])
    pair = []
    for file in ("old","new"):
        d = np.loadtxt("../"+file)
        d = d[d[:,0]==cap]
        pair.append(d)
        ok = abs(d[:,6::2]-q)<=1.96*np.sqrt(d[:,7::2])
        print(q,d[:,2].sum(),d[:,5].mean(),ok.sum(0),
              ok[d[:,2]>0].sum(0))
    a,b = pair
    delta = abs(a[:,6::2]-b[:,6::2])
    print((delta>0).sum(0),delta.max(0),delta.argmax(0))
    print(np.array_equal(a[:,6:].copy().view("u8"),
                         b[:,6:].copy().view("u8")))
    for d in pair:
        ok = abs(d[:,6::2]-q)<=1.96*np.sqrt(d[:,7::2])
        print(ok[a[:,6]!=b[:,6]].sum(0))
```

I initially used 100-point Gauss–Hermite integration, then replaced it with the split integral above because the binding cap introduces a kink. The reported coverage uses the refined calculation.

**Additional stress fits, `stress.py` and `q.py`**

```python
import p, inspect
from p import *
for cap in (.08,.02,.2):
    p.cap = cap
    for seed in range(40):
        try:
            out(seed,draw(seed,cap,200,1.5,-1,1.8))
        except Exception as e:
            print(type(e),str(e)[:60])

T = TestTheLikelihoodCheckWithDeclaredBounds
src = inspect.getsource(T.bounded_fit)
for cap in (.12,.04):
    p.cap = cap
    for c in (-1.6,-1.,-.5):
        exec("if True:\n"+src.replace("-2.3",str(c))
             .replace("0.12","cap")
             .replace("n_folds=1","n_folds=1,max_iter=10"))
        for seed in range(6):
            h = T.record(bounded_fit(seed))
            print(cap,c,seed,p.ratio,h.converged,h.n_iter,h.trace[-1])
```

**Fallback and stationary state, `one.py`, `two.py`, `stop.py`**

```python
from tests.unit.test_outcome_floor_hazard import *
orig = hz.solve_per_horizon

def spy(s,i,*args,**kw):
    z,h = orig(s,i,*args,**kw)
    loss = getattr(hz,"event_loss",hz.walk_loss)
    print(loss(s,i),loss(z,i),h.trace[:6],h.n_iter,h.failure,
          np.unique(s.hazards),np.unique(z.hazards))
    return z,h

hz.solve_per_horizon = spy
# (initial-prediction function, event counts per arm, iterations)
cases = [
    (lambda x:.02+.48*x[:,0], [12,13,14,16,20], 8),
    (lambda x:.08+.38*x[:,0], [14,15,16,17,18], 3),
    (lambda x:np.full(len(x),.6), [26], 8)
]
for fn,counts,k in cases:
    for hi in counts:
        f = pd.DataFrame(dict(
            W=np.tile(np.repeat([0.,1.],20),2),
            A=np.repeat([0.,1.],40),
            Y1=np.tile(np.r_[np.zeros(40-hi),np.ones(hi)],2)))
        r = survival(f,1,n_folds=1,
            outcome_learner=KnownClass(fn),
            treatment_learner=half(),
            node_bounds={1:(0.,.5)},max_iter=k)
        print(hi,next(iter(r.estimates.values())).psi)
```

The stationary variant used `walk_loss` on both revisions so the parent could run unchanged.

**Tree probes, `tree.py`, `bits.py`, `osc.py`**

```python
from tests.unit.test_outcome_floor_hazard import *

# bits.py, independently on both revisions
for t in ("iterative","one_step"):
    for seed in (1,2,3,836):
        r = tree_fit(-5.,1000,seed,targeting=t,step_size=.1)
        h = next(iter(r.fits.values())).hazard
        print(t,seed,h.converged,h.n_iter,
              *[float(e.psi).hex() for e in r.estimates.values()])

# Independent processes for the following two probes.
orig = hz.solve_per_horizon
def spy(s,i,*args,**kw):
    z,h = orig(s,i,*args,**kw)
    print(seed,int(h.converged),h.n_iter,
          hz.event_loss(z,i)/hz.event_loss(s,i),
          max(z.levels(i.q,i.weights)[:,:,-1].flat),
          sum(np.diff(h.trace)>0),h.trace[-1])
    return z,h
hz.solve_per_horizon = spy

# osc.py
for seed in range(60):
    try:
        tree_fit(-5.,500,seed,node_bounds={2:(0.,.9)},max_iter=12)
    except Exception as e:
        print(type(e))

# tree.py
seed = 836
for bounds in (None,{1:(0.,.99)},{6:(0.,.9)}):
    for slack in (.05,np.inf):
        hz.loss_limit = lambda x,**kw:x*(1+slack)
        print(risks(tree_fit(-5.,1000,seed,
                             node_bounds=bounds,max_iter=15)))
```

**Isolated mutations, `mut.py` and `design.py`**

```python
import inspect
from tests.unit.test_outcome_floor_hazard import *
T = TestTheLikelihoodCheckWithDeclaredBounds

edits = {
 "break": (hz.solve_per_horizon,
    "if np.array_equal(moved.logits, state.logits):","if False:"),
 "curve": (hz.walk_curve,
    "event_loss(candidate, inputs)","walk_loss(candidate, inputs)"),
 "trace": (hz.walk_curve,
    "walk_loss(state, inputs) if tied else candidate_loss",
    "candidate_loss"),
 "secant": (hz._secant_step,
    "if event_loss(candidate, inputs) > limit","if False")
}
for name in ["event","slack",*edits]:
    with pytest.MonkeyPatch.context() as m:
        if name=="event":
            m.setattr(hz,"event_loss",hz.walk_loss)
        elif name=="slack":
            m.setattr(hz,"_BOUNDED_LOSS_SLACK",.001)
        else:
            f,old,new = edits[name]
            d = {}
            exec(inspect.getsource(f).replace(old,new),vars(hz),d)
            m.setattr(hz,f.__name__,d[f.__name__])
        for test in (T().test_it_accepts_the_right_solution,
                     T().test_it_refuses_hazards_driven_to_a_high_bound):
            with pytest.MonkeyPatch.context() as patch:
                try:
                    test(patch)
                    print(name,"pass")
                except AssertionError:
                    print(name,"fail")
```

```python
from tests.unit.test_survival_node_bounds_design import (
    test_the_likelihood_check_accepts_the_solution_at_a_bound as check)
from cleverly.longitudinal import hazard as hz
import pytest
for name in ("base","event","slack"):
    for j in (16,37):
        with pytest.MonkeyPatch.context() as patch:
            if name=="event":
                patch.setattr(hz,"event_loss",hz.walk_loss)
            if name=="slack":
                patch.setattr(hz,"_BOUNDED_LOSS_SLACK",.001)
            try:
                check(j,patch)
                print(name,j,"pass")
            except AssertionError:
                print(name,j,"fail")
```

**Discriminating witness and one-step probes, `find.py`, `curve.py`, `w.py`**

```python
from p import *
import inspect
hz.solve_per_horizon = orig
event = hz.event_loss
hz.event_loss = hz.walk_loss
for j in (1,7,13,30,33,37,40,56,64,74,75,89):
    r = draw(1000+j,.12)
    h = next(iter(r.fits.values())).hazard
    print(j,h.converged,h.n_iter,next(iter(r.estimates.values())).psi)
    if not h.converged:
        break

hz.event_loss = event
def log(s,i,*args,**kw):
    z,h = orig(s,i,*args,**kw)
    for loss in (hz.walk_loss,hz.event_loss):
        print(loss.__name__,loss(s,i),loss(z,i))
    return z,h
hz.solve_per_horizon = log
draw(1074,.12)

exec(inspect.getsource(draw).replace(
    "max_iter=15",'targeting="one_step",step_size=.1'))
T = TestTheLikelihoodCheckWithDeclaredBounds
exec("if True:\n"+inspect.getsource(T.bounded_fit).replace(
    "n_folds=1",'n_folds=1,targeting="one_step",step_size=.1'))
for loss in (event,hz.walk_loss):
    hz.event_loss = loss
    for r in [draw(1074,.12)]+[bounded_fit(j) for j in range(3)]:
        h = next(iter(r.fits.values())).hazard
        print(h.converged,h.n_iter,h.walk_loss_trace[0],
              h.walk_loss_trace[-1],next(iter(r.estimates.values())).psi)
```

The most useful regression input from this review is **seed 1074**. It has a valid population bound, distinguishes the two likelihoods at the same slack, and catches the regression in both targeting algorithms.