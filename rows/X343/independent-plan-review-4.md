# X343 independent plan review 4

# Verdict — Keep the rule. Accept the change of gated laws with a reporting correction.

**0 blockers · 1 major · 1 minor**

The 60-row failure is real. The rule gives up some intervals that cover well, but the larger readings identify a substantial concentration of misses. I would retain the .10 cutoff. Moving the gates is defensible provided the study preserves evidence of what failed at 60 rows, including the cost of discarding whole fits.

## Findings

### Major — The proposed reporting leaves out an important part of the loss

**Location:** Plan §5.2, “Outcome of the census,” decisions 1–2. `tests/studies/projection_thin_cells.py:560–590,717–736`.

**Input:** The registered `rows_competing` law, 2,000 observations, 60 thin rows, four visits, two causes. This is the plan's own input.

**Evidence:** In 500 independent draws, I obtained the following results.

| Quantity | Count | Share |
|---|---:|---:|
| `a_V_1` withheld | 46 | 9.2% |
| `a_V_2` withheld | 65 | 13.0% |
| Both interactions withheld | 7 | 1.4% |
| Either interaction withheld | 104 | 20.8% |
| Any coefficient withheld | 108 | **21.6%** |

The study's `kept_fit` requires **every** estimate to supply inference. Its attempts table counts lost fits. The census counts individual coefficients.

These are materially different measures of availability. The proposed sentence about losing a tenth of the interaction intervals is accurate for each interaction individually, but a reader cannot infer from it that roughly a fifth of competing-risk fits are discarded by the study.

There is a second consequence. Of the 454 available `a_V_1` intervals, 437 covered. Only 392 make it into the study's kept sample, of which 383 covered. The other 62 available intervals covered 54 times.

Thus the study would report 97.7% coverage for a group whose individually available intervals covered 96.3%. These are estimates from a short probe, but the difference in conditioning follows directly from the implementation.

**Confidence:** High on the denominator and selection issue. Medium on the size of the coverage difference.

**Smallest fix:** For both retained 60-row cells, publish the following alongside the existing attempts table.

- Per-coefficient withholding among otherwise available intervals.
- Whole-fit withholding and the overlap between the two causes.
- Coverage among individually available intervals and among jointly kept fits.
- Diagnostic coverage of the otherwise available intervals removed by this rule, split at least at .10 and .30.

Keep the existing study's joint acceptance convention. Add these summaries from the attempted fits before rejection. State explicitly which denominator each table uses.

### Minor — The larger-noise rejection lacks a numerical record in the cited results

**Location:** Plan §2.4, second new row. `probes/results.md` §10.

**Input:** The five alternative noise bounds mentioned in the plan, applied to `rows_hazard`, `late24` and `surv-early40`.

**Evidence:** The plan gives a range of 218–227 losses out of 3,000 and says one version restores all 300 `surv-early40` intervals at .910 coverage. Section 10 contains the cutoff table and the larger-cell table, but no table identifying the five noise bounds and their results.

My own simpler alternative, multiplying the existing noise allowance by 1.5, reduced losses from 42 to 34 out of 500 in `rows_hazard`. It also failed to approach 1%. That supports the direction of the rejection but does not reproduce the five versions.

**Confidence:** High that the cited section lacks the record. I have not established that the plan's numbers are wrong.

**Smallest fix:** Add five rows to §10 giving the formulas, denominators, withheld counts and coverage of restored intervals on the relevant laws. Identify the version singled out in §2.4.

## Answers to the five questions

### 1. Do the withheld intervals cover?

**Both. The size of the reading matters considerably.**

I used independent seeds and 500 fits of each registered survival law. I disabled only the new withholding cutoff in memory, retained the other eligibility rules, and read the resulting `plugin_interval`. The exact interaction truth is zero in both laws.

Each entry below is **covered / examined**. The endpoints on the right belong to the indicated bin.

| Silent share \(s\) | Hazard `a_V` | Competing `a_V_1` | Competing `a_V_2` |
|---|---:|---:|---:|
| \(s\le .10\) | 435/458 | 437/454 | 419/435 |
| \(.10<s\le .20\) | 20/20 | 26/27 | 20/21 |
| \(.20<s\le .30\) | 9/9 | 10/10 | 12/12 |
| \(.30<s\le .50\) | 9/11 | 5/7 | 16/20 |
| \(s>.50\) | 0/2 | 1/2 | 7/12 |
| **All withheld** | **38/42** | **42/46** | **55/65** |
| All otherwise available | 473/500 | 479/500 | 474/500 |

My larger-reading groups are small. The plan's larger samples show the same distinction more clearly. Subtracting its nested loss counts and covered counts gives the following.

| Law | \(.10<s\le .30\) | \(s>.30\) |
|---|---:|---:|
| Hazard `a_V` | 154/159, 96.9% | 57/84, 67.9% |
| Competing `a_V_1` | 58/60, 96.7% | 12/19, 63.2% |
| Competing `a_V_2` | 63/67, 94.0% | 33/52, 63.5% |

For example, the exact 95% binomial intervals for the two hazard groups are 92.8–99.0% and 56.8–77.6%.

**No finding** on the arithmetic or on the existence of a serious coverage problem at the larger readings.

### 2. Is withholding a cost or a right refusal?

There is a genuine cost at moderate readings and good evidence for refusal at large readings.

I would distinguish them by measuring coverage conditional on the information used to make the refusal, across multiple plausible data-generating laws. A covered realization alone does not establish that its procedure is reliable. Equally, a silent row alone does not establish that the omitted variance is large.

The code estimates a *possible* omitted variance. Its share is neither the actual omitted share nor the conditional probability that an interval misses.

I checked this with an additional point-treatment effect-modification example. The thin subgroup has 25 treated and 16 untreated people, and the dense subgroup has 500 in each arm. The outcome is zero or a positive amount uniformly distributed between .9 and 1.1. Dense event probability is .12, thin control probability .20, and thin treatment probability \(p\).

I conditioned on the thin treatment arm having no events. Under that condition, the observed data have exactly the same distribution for different values of \(p\), while the true interaction is \(p-.20\).

| True thin treated risk | Probability of the conditioning event | Coverage among 1,200 withheld intervals |
|---|---:|---:|
| .005 | 88.2% | 1,144/1,200, 95.3% |
| .08 | 12.4% | 1,084/1,200, 90.3% |
| .12 | 4.1% | 1,012/1,200, 84.3% |

These are conditional experiments, not estimates of overall coverage. The risks and subgroup sizes are plausible for an uncommon outcome in a treatment subgroup.

The example explains why I would hesitate to relax the rule solely because one registered law has good coverage in a particular bin. The data in that bin may also be compatible with a materially different truth.

**No finding** against retaining a conservative refusal on this evidence.

### 3. Do other cutoffs or netting do better?

Some improve availability on the registered laws. I found no convincing general replacement.

I used the code's own `_block_sums` to obtain missing variance, excess and squared noise, then recomputed the decision under alternative aggregation rules.

| Rule | Hazard fits losing an interval / 500 | Competing fits losing an interval / 500 |
|---|---:|---:|
| Current .10 | 42 | 108 |
| .15 | 27 | 80 |
| .20 | 22 | 62 |
| .30 | 13 | 41 |
| .50 | 2 | 16 |
| Noise allowance × 1.5 | 34 | 87 |
| Net opposite signs within cause | 42 | 103 |
| Net all signs and causes | 42 | 104 |

The competing-risk gate still fails even at .50. Netting makes little difference on these laws. It can also introduce new refusals because the noise of the pooled sum is calculated differently.

The plan's `surv-early40` results supply a useful independent warning about relaxing the cutoff. The .10–.20 band alone restores 11 intervals, of which nine cover. The full .50 alternative gives 273/299 coverage, or 91.3%. Those results are suggestive, although the small restored groups do not precisely locate an optimum.

**My own laws exposed a stronger problem with netting.** In the 25/16 example above, pooling opposite signs restored 991 of 1,200 intervals.

| Truth | Coverage of the same 991 restored intervals |
|---|---:|
| \(p=.005\) | 981/991, 99.0% |
| \(p=.08\) | 921/991, 92.9% |
| \(p=.12\) | 848/991, 85.6% |

For the last result the exact 95% interval is 83.2–87.7%.

A second example, with 35 treated and 25 control thin rows and thin control risk .32, gave 428 restorations under a .20 cutoff. Those restored intervals covered 400/428 at \(p=.005\), but only 315/428 at \(p=.08\).

The opposite arm can have ample observed variation without resolving the uncertainty about the event-free arm. This is a concrete reason to retain separate signs.

**No finding** against rejecting these alternatives. I would describe .10 as a conservative design choice. The experiments do not establish universal optimality.

### 4. Does moving the gated cells hide something?

**It changes the claim that the study can support.** That is acceptable if the change is explicit and the old failure remains visible.

The original 1% availability requirement at 60 rows was missed. The new laws can establish performance at 140 and 200 rows. They cannot establish that the old requirement was satisfied or that the default procedure has negligible availability cost throughout thin survival designs.

The documentation should say approximately the following.

> The original four-visit survival scenarios with 60 thin rows failed the 1% withholding requirement after the new rule was applied. Around one in ten otherwise available interaction intervals was withheld. With competing risks, the study also discards fits in which another coefficient is unavailable. The 60-row scenarios remain reported without a pass criterion. After observing this failure, we selected 140 and 200 thin rows for separate gated evaluations.

Publish the measured whole-fit rate as well as the interaction rates. Preserve the original scenario definitions and the failed comparison in the regeneration record.

The proposed independent sizing pilot, unchanged limits, and return to design review upon an unfavorable pilot are appropriate. The final study draws should be disjoint from every draw used for selection and sizing. The new sizes should not be presented as established minimum safe sample sizes.

**No finding** against the redesign itself, subject to the reporting correction above.

### 5. My view before and after reading the reasons

**Before:** I recorded the following assessment after the first 270 hazard and 269 competing-risk fits, before opening either requested plan excerpt.

- Keep .10 provisionally.
- Recognize the cost in the .10–.30 group.
- Retain separate signs.
- Preserve the failed check, whole-fit selection and per-target outcomes.
- Treat the larger gated laws as supporting a narrower claim requiring independent draws.

**After:** The larger nested coverage counts in §10 strengthened my view that the higher readings justify refusal. Rev 9 also acknowledges the moderate-reading cost and the failed gate more directly than I expected. I would accept its decision to retain the rule and move the gated laws.

My remaining concern is the evidence the revised study will actually expose to readers, especially for competing risks. I would fix that before accepting the plan unconditionally.

## Checks and limitations

**Sound checks**

- The survival interaction truths are zero under the specified law.
- The adverse coverage at high readings reproduces on fresh samples.
- Aggregate coverage can conceal poor coverage within the refused group.
- The registered cutoff alternatives do not recover the original availability requirement across both laws.
- The proposed new pilot does not itself constitute a coverage pass.

**Not checked**

- I did not run a test suite, the registered study, the 20,000-fit pilots or the final gated evaluations.
- I did not independently reproduce the five specific larger-noise formulas or the `surv-early40` fits. I used the permitted section 10 numbers for those comparisons.
- I did not inspect review files, progress files or other parts of the plan.
- The independent survival samples are sufficient for identifying the large availability loss. They are insufficient for certifying a 1% gate or distinguishing small differences near nominal coverage.
- The custom point-treatment probes condition on silence. Their results should not be interpreted as unconditional performance of the estimator.

**Commits read**

- Library — `1c9bb8001040cea539cf5e1f9353eb6ce57f02f3`
- Plan — `b39c113eb7821474008c36bb9b1b80160d9f0c87`

## Reproduction record

### Probe 1 — Registered laws and alternative rules

The following is the short form of `probe.py`. I used four Python workers in the same shell session and analyzed the first 500 draws of each law. The cutoff override was in the probe process only.

```python
import numpy as np, warnings
from tests.studies import projection_thin_cells_law as L
from cleverly.inference import _projection_leverage as P
from cleverly.inference import _silent_outcomes as B
from cleverly.exceptions import CleverlyError

warnings.simplefilter("ignore")
P.WITHHELD_SHARE = 1.

def trial(i):
    c, r = i % 2 + 1, i // 2
    law = L.Law("hazard", 60, causes=c, cross_fit=False)
    f = L.draw(law, np.random.default_rng([713,c,60,r]))
    try:
        est = dict(zip(L.truths(law), L.fit(law,f).estimates.values()))
    except CleverlyError as e:
        return [i, type(e).__name__]
    if not all(e.supplies_inference for e in est.values()):
        return [i, "excluded"]

    m = max(p.silent_share for e in est.values() for p in e.deciding)
    out = []
    for name,e in est.items():
        if not name.startswith(("a_V","V")):
            continue
        p = e.deciding[0]
        a,b = p.coefficients,p.design
        blocks = b.outcomes
        floor = 1e-9 * max((abs(x.loadings) @ abs(a)).max()
                           for x in blocks)
        z = np.array([
            sum(B._block_sums(x,a,floor)
                for x in blocks if x.cause == j)
            for j in set(x.cause for x in blocks)
        ])
        v = (a @ b.variance @ a) * b.rows.count**2

        def score(z,k):
            s,h,n = z.T
            t = k*np.sqrt(n)
            u = np.maximum(0,s-np.maximum(0,np.minimum(h,t)+t)).sum()
            return u/(u+v)

        lo,hi = e.plugin_interval
        out.append([i,name,int(lo<=0<=hi),p.silent_share,m,
                    score(z,1.5),score(z.sum(1),1),
                    score(z.sum((0,1)),1),e.psi,e.plugin_std_error])
    return out

if __name__ == "__main__":
    import multiprocessing as mp
    with mp.get_context("fork").Pool(4) as pool:
        for rows in pool.imap(trial,range(1000)):
            for row in rows:
                print(*row,flush=True)
```

### Probe 2 — Conditional laws of my own

Short form of `pair.py`. The initial exploratory `own.py` used the same model without forcing the first group to zero. I replaced its preliminary selection with direct conditional sampling for the reported results.

```python
from probe import *
import pandas as pd
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear, Modifiers
from cleverly.estimators import TMLE
from sklearn.linear_model import LinearRegression

def one(m,n,q,r):
    g = np.random.default_rng(r)
    a,v = np.repeat([[1,0,1,0],[1,1,0,0]],
                    [m,n,500,500],axis=1).astype(float)
    y = g.binomial(1,np.where(v,np.where(a,.005,q),.12))
    y = y*g.uniform(.9,1.1,len(v))
    y[:m] = 0
    f = pd.DataFrame(dict(A=a,V=v,Y=y))
    prob = np.where(v,m/(m+n),.5)

    fit = TMLE(
        outcome_learner=LinearRegression(),
        outcome_by_arm=True, cross_fit=False, simultaneous=False,
        effect_modification=EffectModification(
            Linear(["V"]),Modifiers(["V"]),"difference")
    ).fit(f,outcome="Y",treatment="A",covariates=["V"],
          treatment_probabilities={0:1-prob,1:prob}).single()

    e = list(fit.estimates.values())[-1]
    d = e.deciding[0]
    b,a = d.design,d.coefficients
    z = B._block_sums(b.outcomes[0],a,1e-8)
    s,h,t = z.sum(0)
    u = max(0,s-max(0,min(h,np.sqrt(t))+np.sqrt(t)))
    w = (a @ b.variance @ a)*b.rows.count**2
    lo,hi = e.plugin_interval
    return int(e.supplies_inference),d.silent_share,u/(u+w),lo+q,hi+q

for m,n,q in [(40,20,.5),(25,16,.2),(35,25,.32)]:
    for r in range(1200):
        print(m,q,r,*one(m,n,q,r),flush=True)
```

The shift by \(q\) allows the same conditional draws to be evaluated at multiple true treated risks.

### Probe 3 — Tabulation and arithmetic

Short form combining `stats.py`, `report.py`, `final.py`, `alt.py`, `readpair.py` and the inline arithmetic checks.

```python
import pandas as pd
from scipy.stats import binomtest

d = pd.read_csv("obs",sep=" ",
    names="i name hit s m noise side both psi se".split())
d = d[d.i<1000]
assert d.i.nunique()==1000

def rate(x):
    return int(x.hit.sum()),len(x)

for name,t in d.dropna().groupby("name"):
    print(name,rate(t),rate(t[t.s<=.1]),rate(t[t.s>.1]),
          rate(t[t.m<=.1]),rate(t[(t.m>.1)&(t.s<=.1)]))
    for lo,hi in [(-1,.1),(.1,.2),(.2,.3),(.1,.3),
                  (.3,.5),(.5,1),(.3,1)]:
        print(lo,hi,rate(t[(t.s>lo)&(t.s<=hi)]))

for j in range(2):
    t = d[(d.i%2==j)].dropna()
    print((t.groupby("i").m.max()>.1).sum())
    for k,c in [("s",.1),("s",.15),("s",.2),("s",.3),
                ("s",.5),("noise",.1),("side",.1),("both",.1)]:
        print(k,c,(t.groupby("i")[k].max()>c).sum(),
              rate(t[(t.s>.1)&(t[k]<=c)]),
              rate(t[(t.s<=.1)&(t[k]>c)]))

t = d[d.i%2==1]
print(pd.crosstab(t[t.name=="a_V_1"].set_index("i").s>.1,
                  t[t.name=="a_V_2"].set_index("i").s>.1))

x = pd.read_csv("pairs",sep=" ",
                names="m q r ok s u lo hi".split())
for m,t in x.groupby("m"):
    for p in [.005,.08,.12,2/m,3/m,4/m]:
        hit = (t.lo<=p)&(p<=t.hi)
        for b in [t.u<=.1,t.s<=.15,t.s<=.2,t.s<=.3,t.s>.1]:
            print(m,p,(1-p)**m,hit[b].sum(),b.sum())

for a,b in [(154,159),(57,84),(58,60),(12,19),(63,67),
            (33,52),(9,11),(848,991),(981,991)]:
    print(a,b,binomtest(a,b).proportion_ci())
```

### Commands and tools

One persistent Bash shell through the shell execution tool and its standard-input continuation. **No app, connector, browser, `gh`, external posting or push.** All working files were under `/dev/shm`.

Here is the command list in short form, consolidating repeated progress checks, script creation and diagnostic calls. The public clone URLs are represented by repository variables to omit account details.

```bash
HISTFILE=/dev/null bash --norc -i
stty -echo
cd /dev/shm
export TMPDIR=$PWD HOME=$PWD PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1

git clone -q --filter=blob:none --no-checkout "$TMLE_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-e1wmkx
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' > .git/info/sparse-checkout
git checkout -q 1c9bb8001040cea539cf5e1f9353eb6ce57f02f3
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q b39c113eb7821474008c36bb9b1b80160d9f0c87 \
  -- rows/X343/plan.md rows/X343/scope.md \
     rows/X343/probes rows/X343/evidence-review
cd /dev/shm

p=plans/rows/X343
s=tmle/tests/studies/projection_thin_cells
export PYTHONPATH=$PWD/tmle:$PWD/tmle/src

cat tmle/src/cleverly/inference/_silent_outcomes.py
wc -l $p/probes/{laws,census}.py
df -h .
python -c 'import numpy, scipy, pandas'
cat $p/probes/{laws,census}.py
find tmle -iname '*thin*'
cat ${s}_law.py
grep -nE 'rows_|def |CELLS' $s.py
python -c 'from tests.studies import projection_thin_cells as S'
grep -A15 '^dependencies' tmle/pyproject.toml
sed -n '49,72p;225,246p;264,270p;452,465p;560,592p;660,709p' $s.py
sed -n '110,126p;74,84p;247,256p;305,325p;367,375p;715,739p' $s.py
grep -nE 'WITHHELD_LIMIT|causes =' $s.py
head -6 $s.py
grep -nE 'silent|withheld|WITHHELD_SHARE' \
  tmle/src/cleverly/inference/_projection_leverage.py
sed -n '867,874p' tmle/src/cleverly/inference/_projection_leverage.py
grep -A23 'def deciding_dfs' \
  tmle/src/cleverly/inference/_projection_leverage.py
grep -A31 'def reported_inference' tmle/tests/studies/evidence/schema.py
cat /sys/fs/cgroup/{cpu.max,memory.max}

python -m pip install -q --target . narwhals
python -m pip install -q --target . cloudpickle
python -c 'import sklearn; print(sklearn.__version__)'

# Created and adjusted the scripts printed above using cat,
# shell here-documents and sed -i.
python -c 'import probe'
python -c 'from probe import *; ...'  # smoke fits and timing
python -u -c 'from probe import *; ...' >bench &
timeout 420 python probe.py >obs 2>err &
python own.py >o 2>oe &
python own.py >other 2>oe &
python stats.py
python alt.py
python pair.py >pairs 2>pe &
python readpair.py
python report.py

# Recorded the independent view before reading the reasons.
printf '%s\n' '<assessment reproduced in answer 5>' >view
cat view

grep -nE '^#{2,4} (2\.4|5\.2)|^\|.*([Oo]ther cuts|larger noise|projection-thin-cells)|Outcome of the census' \
  $p/plan.md
grep -nE '^##+ (10|11)' $p/probes/results.md
sed -n '184p;394,415{ /^#/q;p; }' $p/plan.md
sed -n '325,${ /^## /q;p; }' $p/probes/results.md

git -C tmle rev-parse HEAD
git -C plans diff --cached --quiet \
  b39c113eb7821474008c36bb9b1b80160d9f0c87 \
  -- rows/X343/plan.md rows/X343/probes/{laws.py,census.py,results.md}
echo $?

# Repeated observation and timing checks, in short form.
cat bench err oe pe o
cat probe.py pair.py
head obs other pairs
tail obs err oe pe
wc -l obs pairs other
ps -C python -o pid,etime,pcpu
jobs
sleep 22
sleep 24
while [ "$(tail -1 obs|cut -d' ' -f1)" -lt 1000 ]; do sleep 2; done
kill -TERM %1
python final.py
python - <<'PY'
# Inline conditional coverage and overlap calculations
# reproduced in Probe 3.
PY
ps -p "$WORKER_PIDS" -o pid,stat,comm
kill -TERM $WORKER_PIDS
sleep 1
ps -C python -o pid,stat
```

The initial study-module import encountered missing `pyarrow` in its evidence machinery. I used the study's law module directly for the fits and read its interval accessor from source. No study runner or test suite was invoked.