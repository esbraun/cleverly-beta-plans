# X343 independent plan review, the separated top group

# Verdict — Revise before implementation

**0 blockers · 2 major · 0 minor**

The separated-top-group clause addresses the intended spread-score and spread-dose examples. I found two reproducible gaps in the new rule. One makes withholding depend on row order and numerical coding. The other misses a genuinely separated silent group when there is a larger observation above it.

## 1. Major — Both new cutoffs are numerically unstable

**Location:** §2.2, code row 13, §4, `probes/sim.py:148–149`.

**Input:** An external score calibration slope, binary outcome, balanced treatment arms, with the following score distribution in each arm.

| Score | Rows per arm |
|---:|---:|
| .11 | 10 |
| .06 | 20 |
| 0 | 200 |

The ten highest scores have no events. Approximately one quarter of the remaining rows have events. These are plausible rounded predictions from a discrete scoring system.

The centered score loadings are proportional to 10, 5 and −1. The gap ratio is mathematically exactly .5, and the top group holds 58.82% of the side.

**Observed:** Permuting the same data changes the decision.

| Permutation seed | Computed gap ratio | Main 95% CI | Silent share | Decision |
|---:|---:|---|---:|---|
| 0 | .5000000000000000 | [−1.98081, 1.98081] | .49508 | Withhold |
| 4 | .5000000000000001 | [−1.98081, 1.98081] | 0 | Show |

This is a full score fit using the probe's loading reconstruction. The reported interval is unchanged to the displayed precision.

The **second .5 cutoff fails independently**. Use ten scores of 4, thirty of 2 and sixty of 0 per arm, with the same outcome construction. The top group holds exactly half of the side's squared loadings.

| Score multiplier | Computed top share | Silent share | Decision |
|---:|---:|---:|---|
| 1 | .5000000000000021 | .38754 | Withhold |
| .1 | .4999999999999988 | 0 | Show |

The gap ratio remains one third. Changing score units alone crosses the second cutoff.

The new comparisons use raw floating-point inequalities. The existing .9 cumulative-share calculation already makes an allowance for rounding.

**Confidence:** High.

**Smallest fix:** Specify relative tolerances for both inclusive comparisons, using the existing cumulative-share convention as a starting point.

```python
j = np.flatnonzero(q[1:] <= GAP * q[:-1] * (1 + 1e-12))
# ...
cs[j[0]] >= TOP_SHARE * cs[-1] * (1 - 1e-12)
```

Add exact-boundary tests for both constants under permutations and rescaling. The proposed .45 and .55 tests are too far from the boundaries to detect this failure. The existing .8 tie test exercises a different comparison.

## 2. Major — An isolated maximum masks a second, qualifying silent group

**Location:** §2.2, §2a(3)(k), §2.4, `probes/sim.py:148–151`.

**Input:** An external score with four discrete levels, balanced treatment arms.

| Score | Rows per arm | Observed events |
|---:|---:|---|
| .55 | 1 | None |
| .25 | 15 | None |
| .10 | 30 | Approximately one quarter |
| 0 | 100 | Approximately one quarter |

A rounded score with an isolated highest category and a second elevated category is plausible. The exactly balanced counts and regularly spaced events are constructed for reproducibility.

The mean score is .05. The centered loadings, in units of .05, are 10, 4, 1 and −1.

- The first gap is \(4/10=.4\). Its group has one row and fails the minimum size.
- The second gap is \(1/4=.25\). Its group has 16 rows, all silent, and holds \(340/470=.7234\) of the side's squared loadings.
- The .9 leading set includes varying rows below that second gap.

The code inspects only `j[0]`. Failure of the first candidate ends the search.

**Observed:**

| Probe | Main 95% CI | Silent share | Decision |
|---|---|---:|---|
| Proposed gap .5 | [−.64489, .55978] | 0 | Show |
| Diagnostic gap .3 | Same | .66842 | Withhold |

The diagnostic change merely skips the first gap, exposing the second. I would retain the proposed .5 constant.

For an illustrative law with risks .02 and .22 in the two arms of the elevated categories, and .25 elsewhere, the true calibration slope is .59574. The shown interval misses it. The probability of no event across the two elevated categories in both arms is 1.36% under that law. This is a single counterexample, not a coverage estimate.

This miss differs from §2a(3)(k). There is a substantial gap below the silent group, and that group holds appreciably more than half the side. Nor does the miss arise from netting at another node.

**Confidence:** High on the mechanism and decision, medium on its practical frequency.

**Smallest fix:** Find the first gap whose prefix satisfies the size and squared-share requirements, then check that prefix for silence. An earlier undersized or underweight prefix should not terminate the search.

Add this four-level example to §4. Check the changed candidate selection against the existing loss probes before adopting it. If retaining the literal first-gap rule is deliberate, document this additional miss in §2a(3)(k) and narrow the claim in §2.4.

## Checks with no finding

| Check | Result |
|---|---|
| A varying qualifying top group newly withheld | **No finding.** The varying-top negative control contributed zero silent variance. I found no convincing counterexample within the requested clause. |
| Top group of two, share .45, gap ratio .55 | **No finding.** All three negative controls contributed zero silent variance. |
| Exact ties within a loading level | **No finding** for equal computed loadings. The failure in finding 1 concerns rounding at the inclusive gap and share boundaries. |
| Removing the silent group before computing \(E,D\) | **No finding.** A hand calculation with four silent unit loadings and twelve .4 loadings, three events, gave \(S=.4,\ E=.0675,\ D^2=.0252\), matching `one`. |
| Score seeds 7 and 16, low scores to .15 | **No finding.** Both main intervals missed and the proposed shares were .79312 and .79051. |
| `score_spread` seeds 7 and 16 | **No finding.** Both main intervals missed and the shares were .85280 and .85833. |
| `dose_spread`, plain, weighted and clustered | **No finding.** Silent seeds 3, 13 and 3 respectively moved from zero to .63840, .40716 and .63718. Varying seeds 0–2 remained at zero in all three variants. |
| §2.3 spread-cell totals | **No finding.** The component counts sum to 408/409, 1,209/1,242 and 288/434. |
| §2a(3)(i), survival miss | **No finding.** The disclosed 4/58 withholding and .83 coverage among the remaining fits agree with the recorded numbers. |
| §5.1 `score_spread` silent gate | **No finding.** The evidence gives 403/414 = .97343. For the stated exact interval, 189 misses in 1,500 give a lower limit of .850399 and 190 give .849685. The stated allowance of 189 is correct. |

## Limits of the review

I reviewed the specified clause and ran individual fits and short numerical probes. I did not run a test suite, a study, or the complete ablations. I did not independently reproduce the reported aggregate coverage or the probability of passing the joint study gates.

The fitted-weight .8 example and the two-horizon cancellation test were inspected as proposed tests, without independently constructing those two fixtures. There is no implementation of the proposed library change to verify.

## Commits read

- Library — `018cb8218644bfc1231fdc13ca85ad52046de3a3`
- Plan and probes — `1f632eaa36a200687aba51c0cdbac23f7c4c95c5`
- Plan comparison base — `46e79d95`

## Commands and tools

One persistent Bash shell, Git, Python, pip, `sed`, `grep`, `head`, `ls` and `cat`. Python used NumPy, SciPy, pandas, scikit-learn and the checked-out library and probes. I installed the missing `narwhals` and `cloudpickle` dependencies under `/dev/shm`.

**Apps, connectors and `gh`: none.** No pushes or posts. No changes outside `/dev/shm`.

The following is the complete command list in short form, with repeated inspection commands grouped and probe bodies given below.

```bash
cd /dev/shm
HISTFILE=/dev/null bash --noprofile --norc
export HOME=/dev/shm TMPDIR=/dev/shm
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1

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
git checkout -q 1f632eaa36a200687aba51c0cdbac23f7c4c95c5 -- \
  rows/X343/{plan.md,scope.md,probes,evidence-review} \
  rows/X343/independent-plan-review{,-2}{,-check}.md
git --no-pager diff 46e79d95 1f632eaa -- \
  rows/X343/plan.md rows/X343/probes

cd rows/X343
git --no-pager diff -U0 46e79d95 1f632eaa -- plan.md |
  grep '^+' | grep -Ei 'gap|top|spread|separat|half|silent|\.5'
sed -n '131,175p' probes/sim.py
python -c 'import numpy,pandas,sklearn'
grep -nEi 'round|ties|gap|separated|spread|permut|recod|high values|top group' \
  plan.md | cut -c1-270
sed -n '108,130p' probes/sim.py
ls /dev/shm/tmle/src
python -c 'import numpy,pandas,sklearn;print(numpy.__version__,sklearn.__version__)'
sed -n '93,104p;270,277p;316p;333p;344,345p' plan.md
export PYTHONPATH=/dev/shm/tmle/src:probes
python -c 'import sim'
head -20 probes/routes.py
export PYTHONPATH=$PYTHONPATH:/dev/shm/deps
python -m pip install -q --no-cache-dir --target /dev/shm/deps narwhals
python -c 'import sim'
sed -n '42,48p' probes/routes.py
python -m pip install -q --no-cache-dir --target /dev/shm/deps cloudpickle
python -c "import sim,routes; print([routes.one(
  'score_24_2000_.02_.12_.4_.15_cv',i) for i in [7,16]])"

cat >/dev/shm/p.py <<'PY'
# Probe A below
PY
python /dev/shm/p.py
sed -n '141,157p' plan.md
python - <<'PY'
# Probe B below
PY
sed "s/for scale in .*:/sim.GAP=.3;\n for scale in [.05]:/;s/\[0,1\]:/[0]:/" \
  /dev/shm/p.py | python
sed 's/for scale in .*:/for scale in [.01]:/;s/seed in \[0,1\]/seed in [4]/' \
  /dev/shm/p.py | python

# Probes C and D below, each via python heredoc
git --no-pager diff -U0 46e79d95 1f632eaa -- plan.md |
  sed -n '/^@@ .*+27[0-9]/,/^@@ /p'
# Probe E below via python heredoc
exit
```

### Probe A — Real score fits with discrete scores

Short form of the temporary script. It reuses `routes.score` with fixed input arrays, retaining the fit and loading calculations.

```python
import sim, routes, inspect, numpy as np, warnings
warnings.simplefilter("ignore")
routes.patch()
src = inspect.getsource(routes.score)
src = (src[:src.index("    z=")] +
       "    n=len(v); kw=dict(cross_fit=False)\n    " +
       src[src.index("Z=np."):src.index("; tv=")] + "\n" +
       src[src.index("    e=Causal"):src.index("    lo,up")] +
       """    q=np.sort(l[l>0])[::-1]; m=hi.sum()//2
    print(c.supplies_inference, np.round(c.ci,5),
          q[m]/q[m-1], np.cumsum(q*q)[m-1]/np.cumsum(q*q)[-1],
          round(s_,5))
""")
exec(src, routes.__dict__)

for vals,cnt in [
    ([10,5,-1],[10,20,200]),
    ([3,1,-1],[10,30,60]),
    ([10,4,1,-1],[1,15,30,100])
]:
    x=np.repeat(vals,cnt)
    a=np.repeat([0,1],len(x))
    hi=np.tile(x>=4 if len(vals)==4 else x==vals[0],2)
    y=(~hi*(np.arange(len(a))%4==0)).astype(float)
    for scale in [1,.1,.05,.01]:
        for seed in [0,1]:
            i=np.random.default_rng(seed).permutation(len(a))
            routes.__dict__.update(
                v=(np.tile(x,2)[i]+1)*scale,
                a=a[i], hi=hi[i], y=y[i])
            routes.score("",0)
```

The two `sed` invocations reran this with `GAP=.3` and permutation seed 4 respectively.

### Probe B — Locate a permutation crossing the boundary

```python
import numpy as np
for vals,cnt in [([10,5,-1],[10,20,200]),
                 ([3,1,-1],[10,30,60])]:
    for scale in [.01,.05,.1,.02,.03,.04,.06,.07,.08,.09,.15]:
        x=(np.tile(np.repeat(vals,cnt),2)+1)*scale
        r={}
        for seed in range(12):
            v=np.random.default_rng(seed).permutation(x)
            B=np.c_[np.ones(len(v)),v-v.mean()]
            l=len(v)*(B@np.linalg.inv(B.T@B)[:,1])
            a,b,c=np.unique(abs(l))
            t=np.cumsum(np.repeat([c,b,a],cnt)**2)
            r.setdefault(b<=c/2 and t[9]>=t[-1]/2,
                         (seed,b/c,t[9]/t[-1]))
        if len(r)>1:
            print(scale,r)
            break
```

This found seeds 0 and 4 for the first distribution. The preliminary search then stopped on the second distribution because two absolute loading levels coincide. Probe A independently verified both cutoff failures.

### Probe C — Varying dose fits

```python
import sim, wide
sim.CUTS=(-.9,.9)
for mode in ("","_wt","_cl"):
    for i in (0,1,2):
        print(i,wide.both("lt_2000_48_.3_.03_.06"+mode,i))
```

### Probe D — Gate arithmetic, silent dose fits and netting

```python
import numpy as np
from scipy.stats import beta
for n in (189,190):
    print(n,beta.ppf(.005,1500-n,n+1))

import sim, wide
sim.CUTS=(-.9,.9)
for mode in ("","_wt","_cl"):
    for i in range(3,50):
        r=np.random.default_rng(i)
        v=r.uniform(.9,1,48)
        r.random(1952)
        m=r.binomial(1,.5,2000)==r.binomial(1,.5,2000)
        r.normal(size=2000)
        if mode=="_wt":
            r.normal(size=2000)
        if not r.binomial(1,.03+.06*v)[m[:48]].any():
            print(i,wide.both("lt_2000_48_.3_.03_.06"+mode,i))
            break

l=np.r_[np.ones(4),np.full(12,.4)]
y=np.zeros(16)
y[-3:]=1
print(sim.one(l,l,l*0,y,.1,.9))
```

### Probe E — Negative controls and spread scores

```python
import sim, routes, numpy as np
for h,k,q,event in [(2,6,.4,0),(9,44,.5,0),
                    (4,8,.55,0),(4,12,.4,1)]:
    l=np.r_[np.ones(h),np.full(k,q)]
    y=l*0
    y[-1]=1
    y[0]=event
    print(sim.one(l,l,l*0,y,.1,.9)[0,0])

for i in [7,16]:
    print(routes.one("score_24_2000_.02_.12_.05_.13_cv",i))

print(.2*70/470/.05,.78**16*.98**16)
```