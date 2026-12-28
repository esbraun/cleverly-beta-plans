X340 independent review, repeat after the correction

**Verdict — NO. Keep the pilot hold until the decision gates are corrected.** The standard-error correction works. The remaining problems concern what the gates establish and what the floor replay establishes.

**Counts — 0 blockers, 3 major, 2 minor.**

## Findings

### 1. Major — A derived contrast can ignore reach and pass every gate

`tests/studies/cumulative_bound_omission.py:605–609,653–662`

The exemption for contrasts is too broad. D1 specifically selects draws where both level ratios are at least .95. Under its fixed bound, neither level can transmit the cumulative-bound status on those draws.

I supplied 6,000 D1 records with the following values.

| Input | Value |
|---|---:|
| Both level ratios | 1.0 |
| Contrast ratio | .8 |
| Contrast reach | .01 |
| Withheld | 6,000 |
| Bounded coverage | 4,700/6,000 |
| Open coverage | 5,600/6,000 |

The correct rule shows the contrast. A ratio-only rule withholds it.

Actual output:

```text
decision          pass
derived_control   pass
derived           pass
pilot             declare
```

The study therefore accepts precisely the defect that this cell is supposed to distinguish. The other cells cannot exclude an error confined to derived contrasts.

**Confidence — high.**

**Smallest fix.** Apply the reverse implication of `decision` to fixed-bound contrasts when both level ratios clear the cut. Require the D1 `derived` gate to count its own joint trigger, including reach. Add the records above as a negative test.

### 2. Major — Missing or impossible reaches qualify as evidence for the exemption

`tests/studies/cumulative_bound_omission.py:426–429,605–609,645–646`  
`tests/studies/cumulative_bound_omission_pilot.py:178–185`

`arm_record` converts a missing reach to `NaN`. The gate treats `NaN >= .65` as false. The added group then selects shown draws by ratio alone.

I replaced the reach of every shown record with `NaN`, leaving the withheld records unchanged.

| Input | B1 | K4 |
|---|---:|---:|
| Draws | 30,000 | 4,000 |
| Shown | 11,100 | 4,000 |
| Added | 9,990 | 700 |
| Shown hits | 10,200 | 3,760 |
| Gate verdicts | 4 pass | 5 pass |
| Pilot | `declare` | `declare` |

K4 also passed with reach **−1** throughout.

There is a separate limit to what the gates can establish. A P1 implementation returning a fabricated reach of 1 on all 6,000 withheld draws passed all five gates. A mutually consistent decision and recorded reach cannot independently validate the arithmetic of reach. The existing hand calculations are important here.

A global ratio-only rule would still be caught by the real B1 and K4 retention requirements.

**Confidence — high.**

**Smallest fix.** Reject missing ratios, missing reaches and negative reaches in gated records. Preserve positive infinity where it represents the documented absence of an exemption. Select added draws explicitly using both cuts. Keep independent numerical witnesses for reach calculations.

### 3. Major — The replay supports precautionary raises, but does not establish three measured failures under the cited study procedure

`src/cleverly/_longitudinal_floors.py:229–237`  
`docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md:139–155,217–220`  
`docs/technical-reference/inference.md:2250–2252`  
`tests/studies/few_cluster_sequential.py:47–53,423–436`

The distinction matters because the shipped table determines which estimates receive the few-cluster support label.

| Stochastic mean | Original | Shipped | Reported replay coverage | Assessment |
|---|---:|---:|---:|---|
| Censored, in sample | 39 | 40 | .711 | Strong support for raising |
| Uncensored, in sample | 10 | 40 | .877–.905 | Weakest evidence, particularly at the upper end |
| Uncensored, cross-fitted | 14 | 40 | .852–.880 | Strong support for raising |

A failure at 39 would justify 40 because the floor requires every subsequent count to pass. However, the cited replay stopped at 1,000 draws. The registered procedure's **first failing look is 3,000**. At 1,000, an unsuccessful coverage check returns `OPEN`.

For example, even 711 hits in 1,000 cannot produce a registered early failure at that look. The ordinary 99% exact lower limits for 711, 877, 905 and 880 hits are respectively .6726, .8479, .8786 and .8512. None establishes a passing cell. None is a registered failing verdict at that look either.

There is also a discrepancy in the screening procedure. `plan.md:150` specifies expansion from 100 to 1,000 after **more than 1%** newly lost. The evidence page specifies **more than 5%**. At a true loss of .07, the probabilities of missing expansion are:

```text
P(X <= 1), X ~ Binomial(100,.07) = .006013
P(X <= 5), X ~ Binomial(100,.07) = .291425
```

The available material does not establish which screen the final replay actually used.

The choice was made after seeing results. **That timing is disclosed**, including the prior measured entries and the reason for raising them. The problem is the stronger characterization of all three as measured failures.

**Confidence — high** on the sequential procedure and screening discrepancy, **medium** on the evidential strength of the individual replay results because the final per-configuration records were unavailable.

**Smallest fix.** Describe the three entries as conservative post-run overrides, give the separate 39-cluster readings, and reconcile the screening threshold. To retain the measured-failure claim, finish the affected cells under the registered stopping procedure.

### 4. Minor — Removing the pilot's decision check leaves the new gate tests green

`tests/studies/cumulative_bound_omission_pilot.py:151,176`  
`tests/unit/test_cumulative_bound_omission_design.py:188–195,232–250`

The three new inconsistent-pair tests assert the study gate verdict. They do not assert the pilot verdict for those records.

I removed `"decision"` from `SHARE_GATES` in memory and repeated the original P1 counterexample.

```text
                             shipped       mutant
decision gate                red           red
unexplained draws            6000          6000
pilot                        design review declare
```

The new negative gate assertions still read `red`. The existing pilot cases do not isolate this failure.

**Confidence — high.**

**Smallest fix.** Add an assertion that the otherwise passing P1 records with ratio .8, reach .01 and every draw withheld produce `design review`.

### 5. Minor — The warning can still print the wrong side of the cut

`src/cleverly/longitudinal/estimator.py:5914–5921`

Adding `1e-9` before flooring defeats the stated guarantee for sufficiently close values.

```python
ratio = np.nextafter(.95, 0)
reach = np.nextafter(.65, 0)
```

Actual output:

```text
bound_ratio 0.95, omission_reach 0.65
```

Both inputs are strictly below their respective cuts. The current tests use values farther from the boundary and pass.

**Confidence — high.**

**Smallest fix.** Floor the decimal representation of each float, or explicitly protect the two cut boundaries. Add the adjacent representable values on each side of both cuts.

## Disposition of the first four findings

| Original finding | Closed? | Result |
|---|---|---|
| 1. B1 added coverage | **Yes** | No finding on the original defect. The original records give `price` lower limit .9019 and `added` lower limit .8911. The pilot reopens the plan. |
| 2. Weighted clustered standard error | **Yes** | No finding on the correction. The standard errors now agree with direct weighted-mass calculations. |
| 3. Recorded pair versus decision | **Partly** | The original P1 example is closed. Findings 1 and 2 above remain. |
| 4. Pilot declares empty K4 group | **Yes** | No finding on the original defect. Both K4 and B1 return `design review` with an empty added group. |

## Power and numerical checks

### Power — no finding at the stated design inputs

I independently calculated the binomial acceptance probabilities and summed the paired-score acceptance probabilities conditional on discordant counts. I used the design's assumed coverage, shown shares and discordance.

| Gate | Effective draws | Assumed coverage | Probability of passing |
|---|---:|---:|---:|
| B1 added | 10,530 | .9143 | .99287 |
| B1 added, two Monte Carlo errors lower | 10,530 | .9101 | .82007 |
| B1 price | 11,280 | .9153 | .99882 |
| K4 added | 1,710 | .9500 | .99999998 |

The product for the open, shown, paired-shown and priced gates was **.98526**. The corresponding union-bound calculation was **.98519**. The remaining control and share assumptions leave ample room above .90. B1's pilot added group reopens by chance with probability approximately .01095 at its assumed size.

These are conditional design calculations. The B1 groups overlap, so multiplying their marginal probabilities is not an exact joint calculation. The union bound supports the intended conclusion without requiring independence.

### Finding 2 — no finding on shown numbers

I compared both worktrees using identical generated data, with the bound decision enabled and disabled in memory. I checked plain fits, weights alone, clusters alone, both, built-in differences, derived differences and a squared level.

On the 6,000-row weighted clustered example:

| Quantity | `6952f661` | `f1fe16cf` |
|---|---:|---:|
| Withheld always SE | .0178751614 | .0178759270 |
| Withheld built-in difference SE | .0267376719 | .0267097690 |
| Withheld derived difference SE | .0267183841 | .0267097690 |
| Derived difference ratio | .9132146114 | .9131142291 |
| Derived difference reach | .5635567061 | .5641454367 |
| Squared-level ratio | .7877138279 | .7897462827 |

The new built-in and derived differences agree. The direct weighted-mass calculation also agrees.

**Does another user-visible number change when withholding? Yes.** The diagnostic interval retains the documented normal reference. For the weighted clustered always estimate, with exactly the same point estimate and SE:

| | Shown | Withheld |
|---|---:|---:|
| Point estimate | .0004286196 | .0004286196 |
| SE | .0178759270 | .0178759270 |
| Reference df | 8.315789 | None |
| Interval lower | −.0405224478 | −.0346075536 |
| Interval upper | .0413796869 | .0354647928 |

That is the documented multiplier distinction. No finding. The shown never estimate remained identical. Weights alone and clusters alone showed no numerical regression.

One documentation detail worth correcting alongside this change is `src/cleverly/inference/results.py:1207–1209`, which still says a withheld input holds no centring mass. The corrected cumulative-bound case now does.

### Floor isolation — no finding

I compared all **628** runtime longitudinal entries across the worktrees, including the 448 mean and contrast entries and 180 model entries. Exactly the three entries above changed. No other entry moved.

### Do the new tests hold their fixes?

| Change removed | Result |
|---|---|
| B1 added gate | New assertion fails because the required gate is absent |
| B1 pilot's separate added coverage | Original bad B1 example becomes `declare` |
| Joint decision gate | The three new negative assertions lose their expected red verdict |
| Pilot's decision-gate membership | **Survives**, as described in finding 4 |
| Empty added-group handling | K4 becomes `declare` |
| Weighted clustered variance restamp | Old worktree disagrees with the new variance assertions |
| Raw-zero residual reading | Reach changes from .7767265 withheld to .6307770 shown |
| Downward warning formatting | The ordinary boundary examples distinguish the old formatting, with the residual exception in finding 5 |
| Three floor overrides | The committed-record equality assertion requires all three overrides |

I checked these by targeted probes and inspection of the assertions. I did not execute test suites.

## Recommendation

**Keep the hold.** Fix the derived-contrast and invalid-reach acceptance paths before using the pilot as evidence. Add the missing pilot regression assertion at the same time. The floor evidence issue can be settled separately before merge because it does not determine the pilot's K4 entry.

I found no new defect in the reach formula itself.

## Scope, commits and reproducibility

**Checked and sound:** the original B1 and empty-group reproducers, the original P1 inconsistency, the weighted clustered SE correction, the raw-zero witness, the floor-table isolation and the conditional power calculation.

**Could not check:** the final replay's individual draws, its actual expansion decisions, or a registered sequential failure of the three raised entries. No study or suite was run. The numerical probes do not establish invariance for every estimator and inference route.

**Commits read:** library baseline `6952f661`, corrections `c2f81c73` and `f1fe16cf`, and merge `1446f6ab` using `--remerge-diff`. The latter produced no resolution diff. The supplied main merge base was `6c3037aebf3`. Plans checkout `a79d3097`.

**Tools:** shell only, through `exec_command` and `write_stdin`. No app, connector, browser, `gh`, subagent, push or post. The initial shell exited during setup and its `/dev/shm` disappeared. I repeated setup in one replacement shell and kept it for the entire review. All working files and dependencies were under `/dev/shm`.

### Command list

Repeated reads and output polling are consolidated below. The two public repository URLs are represented by the supplied `TMLE_URL` and `PLANS_URL` to omit account identifiers.

```bash
HISTFILE=/dev/null bash --norc --noprofile -i
stty -echo
cd /dev/shm
export HOME=$PWD TMPDIR=$PWD HISTFILE=/dev/null
export GIT_PAGER=cat GIT_TERMINAL_PROMPT=0
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export PYTHONPATH=src:.
ls; df -h .
git clone -q --filter=blob:none --no-checkout "$TMLE_URL" tmle
cd tmle
git fetch -q origin claude/project-thread-qairtg main
git sparse-checkout init --no-cone
printf '/*\n!/tests/canonical/*/\n' >.git/info/sparse-checkout
git checkout -q f1fe16cfb24cf6492b647eae4183f3843e2e3a87
git worktree add -q ../old 6952f661
cd /dev/shm
git clone -q --filter=blob:none --no-checkout "$PLANS_URL" plans
cd plans
git checkout -q a79d30971751cb2b3ce72a5e5a78ad04e730554b \
  -- rows/X340/{plan.md,scope.md,evidence,evidence-review,independent-review.md,independent-review-check.md}
p=/dev/shm/plans/rows/X340
cat "$p/independent-review-check.md"
cd /dev/shm/tmle
git show --format=%s --stat c2f81c73 f1fe16cf
git show --format=%s --remerge-diff 1446f6ab
git show --format=%B f1fe16cf
git show --format=%B c2f81c73 >../diff
grep -E '^\+|^@@|^X340' ../diff
head -18 ../diff
git rev-parse --short HEAD
git -C ../old rev-parse --short HEAD
git diff --stat 6952f661 f1fe16cf -- \
  src/cleverly/inference/influence.py \
  tests/studies/cumulative_bound_omission*.py
python -V
python -c 'import cleverly'
python -m pip install -qt ../deps narwhals --no-deps
python -m pip install -qt ../deps cloudpickle --no-deps
export PYTHONPATH=src:.:/dev/shm/deps:$p/evidence-review
export PYTHONHASHSEED=0
python -c 'import cleverly,sklearn,pandas'
ls "$p"/evidence*
ls -R "$p/evidence/census" | head -70
ls ../old/src
cat "$p"/evidence-review/finished_{clusters,cells_consistency,b1_size}.py
cat "$p"/evidence-review/few_cluster_sizes_read.py
head -42 "$p"/evidence-review/finished_gate_records.py
head -23 "$p"/evidence-review/finished_zero_reading.py
head -18 "$p"/evidence-review/finished_identical.py
head -55 "$p"/evidence-review/few_cluster_cost.py
grep -inE 'replay|39 clusters|power|probability|\.90|E2|K4|B1' "$p/plan.md"
sed -n '138,154p' "$p/plan.md"
grep -nE '0\.0|39|1,000' "$p/scope.md"
grep -nE '0\.9|99%|K4|B1|reach|39' "$p/independent-review.md"
grep -nE 'few_cluster|5%|1%' "$p/evidence/census/results.md"
grep -nE 'threshold|39|newly|replay|925' "$p"/evidence-review/few_cluster_read.py
s=tests/studies/cumulative_bound_omission
d=tests/unit/test_cumulative_bound_omission_design.py
sed -n '35,249p;381,435p;462,522p;559,588p;645,673p' "$s.py"
grep -nE 'reach|withheld|def |CUT|PRICE' "$s.py"
sed -n '1,85p;153,201p' "${s}_pilot.py"
grep -nE 'reach|ratio' "${s}_pilot.py"
sed -n '20,44p;103,348p;378,400p' "$d"
grep -nE 'decision|SHARE_GATES|reach|ratio' tests/unit/test_cumulative_bound_omission*.py
sed -n '346,442p' tests/unit/test_cumulative_bound_omission_reach.py
grep -nE 'def |reach|TRUNCATED' tests/unit/test_cumulative_bound_omission_reach.py
sed -n '226,273p' src/cleverly/longitudinal/_omission.py
grep -nE 'bound_ratio|omission_reach|TRUNCATED_CUMULATIVE' \
  src/cleverly/longitudinal/estimator.py
sed -n '5998,6018p;6080,6102p' src/cleverly/longitudinal/estimator.py
grep -nE 'bound_hides|TRUNCATED_CUMULATIVE_STATUS|omission_reach|bound_ratio|centring|plugin_|withheld' \
  src/cleverly/inference/{influence,results}.py
sed -n '1250,1380p;3172,3196p;4917,4969p' src/cleverly/inference/influence.py
sed -n '1096,1148p;1195,1240p' src/cleverly/inference/results.py
sed -n '780,804p' src/cleverly/_inference_status.py
grep -n LONGITUDINAL_ESTIMAND_FLOORS src/cleverly/_inference_status.py
sed -n '230,242p' src/cleverly/_longitudinal_floors.py
grep -nE 'def _entries|RAISED_ENTRIES|assert _entries' \
  tests/unit/test_few_cluster_longitudinal_committed_record.py
grep -nE 'look|3.29|8_000|1_000' tests/studies/few_cluster_longitudinal_designs*.py
sed -n '790,808p' tests/studies/few_cluster_longitudinal_designs.py
grep -nE 'FAIL|fail|3_000' tests/studies/few_cluster_longitudinal_looks.py
grep -nE 'threshold|3_000|3.29|def |fail' tests/studies/few_cluster_sequential.py
sed -n '410,438p' tests/studies/few_cluster_sequential.py
grep -nE 'def .*floor|39' tests/studies/few_cluster_floor.py
sed -n '646,666p' tests/studies/few_cluster_floor.py
f=docs/technical-reference/method-evidence/few-cluster-longitudinal-designs.md
grep -nE 'coverage|\.90|\.9[0-9]|gate' "$f"
sed -n '30,46p;132,157p;196,223p' "$f"
grep -n 'measured failures' docs/technical-reference/inference.md
python "$p/evidence-review/finished_clusters.py"
```

The first import of the study modules encountered missing `pyarrow`. For the synthetic record probes I copied the modules under `/dev/shm`, omitting unrelated fit and evidence imports. The gate and pilot decision bodies were unchanged.

```bash
sed '73,75d' "$s.py" >../g.py
sed '41,42c import g as study' "${s}_pilot.py" >../pt.py
sed '4c import g as s,pt as p' \
  "$p/evidence-review/finished_gate_records.py" >../records.py
# Probe files written with cat >../NAME.py <<'PY'
for dir in ../old .; do
  (cd "$dir"; python ../fit.py >../$(basename "$PWD").out)
done
diff ../{old,tmle}.out
python ../gate.py >../gate.out
python ../check.py >../check.out
python ../zero.py >../zero.out
python ../mut.py >../mut.out
cat ../{gate,check,zero,mut}.out
```

Other shell operations were `pwd`, `jobs`, `wc -l`, `head`, `tail`, `grep`, `sed -i`, `basename`, redirections, background execution, and checking the temporary Git and pip logs. The setup was repeated following the initial shell interruption.

### Probe scripts, short form

**Fit and floor comparison**

```python
from finished_clusters import *
import cleverly.longitudinal.estimator as E
from cleverly._inference_status import LONGITUDINAL_ESTIMAND_FLOORS as F

print(len(F))
for k,v in sorted(F.items(), key=lambda kv:str(kv[0])):
    print(k,v)
t = groups(4,6000)
t["id"] = np.arange(6000)//100
t["v"] = np.where(t.id == 1,5.,1.)
h = E.bound_hides
for opts in ({},{"weights":"v"},{"id":"id"},
             {"weights":"v","id":"id"}):
    for off in (0,1):
        E.bound_hides = (lambda *a:False) if off else h
        r = fit(t,.1,**opts)
        n,a,c = r.estimates
        for e in [*r.estimates.values(),
                  r.contrast(lambda x:x[0]-x[1],[a,n],name="d"),
                  r.contrast(lambda x:x[0]**2,[a],name="sq")]:
            print(opts,off,e.name,e.inference,e.psi,
                  e.plugin_std_error,e.plugin_interval,
                  e.bound_ratio,e.omission_reach,
                  e.small_sample_df,e.reference_df,
                  hash(e.influence_curve.tobytes()))
```

The imported `groups` uses seed `[344,4]`, group probabilities `.99,.006,.004`, treatment probabilities `.6,.065,.05`, and outcome `4*A*(group==1)+N(0,1)`. `fit` uses the one-node LTMLE with dummy outcome and pseudo learners, `CellProbabilities`, one fold and random state 1. The supplied `finished_clusters.py` also independently computes `sqrt(influence_variance(curve,cluster,weights))` at bounds .1 and .7.

**Synthetic gates and pilot**

```python
from records import *
# rec(cell,n,shown,added,hits,ref,ratio=None,reach=None,
#     clipped=.01,late=True)
# j=arange(n), ratio=.8 for added or withheld, else 1
# reach=.4 for shown, .8 for withheld, level_ratio=1
# withheld=j>=shown, hits placed first when late=False
# open hits=j<ref; concatenate bounded and open records

for a in [
    ("b1",30000,11100,9990,10200,28920),
    ("k4",4000,4000,700,3760,3760),
]:
    r=rec(*a,late=False)
    r.loc[r.withheld==0,"reach"]=np.nan
    print(s.gate_table(r).verdict.tolist(),
          p.decisions(r).decision.tolist())

for a in [
    ("d1",6000,0,0,4700,5600,.8,.01),
    ("k4",4000,4000,700,3760,3760,None,-1.),
    ("p1",6000,0,0,2850,5760,.8,1.),
]:
    r=rec(*a,late=False)
    print(s.gate_table(r),p.decisions(r))
r.reach=.01
p.SHARE_GATES=p.SHARE_GATES-{"decision"}
print(p.decisions(r))
```

Importing `records` also runs the three supplied synthetic examples for original findings 1, 3 and 4. I additionally tried `NaN` on every B1 record, which correctly failed for the withheld records.

**Pilot mutations**

```python
from records import *
import inspect
r=rec("b1",30000,11100,9990,10092,28920)
k=rec("k4",4000,4000,0,3760,3760,late=False)
for before,after in [
    ("if apart and added.empty","if False and added.empty"),
    ("if apart else","if priced else"),
]:
    code=inspect.getsource(p.decisions).replace(before,after)
    ns=vars(p).copy()
    exec("from __future__ import annotations\n"+code,ns)
    print([ns["decisions"](x).decision.tolist() for x in [k,r]])
```

**Power and replay arithmetic**

```python
from scipy.stats import binom,beta
import numpy as np, math

def cp(n,c,f):
    return binom.sf(binom.ppf(.995,n,f),n,c)

for n,q in [(10530,.9143),(10530,.9101),
            (11280,.9153),(1710,.95),(9000,.936)]:
    print(n,cp(n,q,.90))
print(binom.cdf([1,5],100,.07))
print(beta.ppf(.005,[711,877,905,880],[290,124,96,121]))
print(binom.cdf(1895,2106,.9143))

def paired(n,l):
    m=np.arange(int(n*.035)+1)
    a=np.zeros_like(m)
    b=m+1
    for _ in range(12):
        j=(a+b)//2
        d=-.015
        v=-m+(2*n+m-2*j)*d
        q=(np.sqrt(np.maximum(v*v+8*n*(m-j)*d*(1-d),0))-v)/(4*n)
        good=2*j-m-n*d >= 2.5758293*np.sqrt(n*(2*q+d*(1-d)))
        b=np.where(good,j,b)
        a=np.where(good,a,j+1)
    return np.dot(binom.pmf(m,n,.02),
                  binom.sf(a-1,m,(.02-l)/.04))

# OPEN, SHOWN, PRICED copied from the design file with
# sed -n '/^OPEN = /,/^}/p' "$d"
pr=[cp(s.CELLS[k].replicates,v,s.CELLS[k].floor)
    for k,v in OPEN.items()]
for k,(sh,c,l) in SHOWN.items():
    n=round(sh*s.CELLS[k].replicates)
    pr.extend([cp(n,c,s.CELLS[k].floor),paired(n,l)])
for (k,_),(sh,c) in PRICED.items():
    pr.append(cp(round(sh*s.CELLS[k].replicates),c,.9))
print(math.prod(pr),1-sum(1-x for x in pr))
```

**Raw-zero reading and warning**

```python
from finished_clusters import *
from cleverly.longitudinal import _omission as o
from cleverly.longitudinal.estimator import _omission_text
from types import SimpleNamespace
import inspect

x=groups(4,20000)
x.loc[(x.W==1)&(x.A==1),"Y"]-=2
x.loc[(x.W>=2)&(x.A==1),"Y"]=3
for i in range(2):
    r=LTMLE({"never":(0,),"always":(1,)},
        reference="never",g_bounds=(.1,1.),n_folds=5,
        outcome_learner=DummyRegressor(),
        pseudo_learner=DummyRegressor(),
        treatment_learner=CellProbabilities(),
        simultaneous=False,random_state=1,q_bounds=(-11.,11.)
    ).fit(x,outcome="Y",treatment=["A"],
          baseline=["W"],time_varying=[[]])
    e=r["ey_regimen[always]"]
    print(e.omission_reach,e.inference)
    if not i:
        code=inspect.getsource(o.residual_size)
        exec("from __future__ import annotations\n"+
             code.replace("(zero, plain),",""),vars(o))

print(_omission_text(SimpleNamespace(
    bound_ratio=np.nextafter(.95,0),
    omission_reach=np.nextafter(.65,0))))
```