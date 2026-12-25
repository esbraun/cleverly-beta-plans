# X133 plan review, round 7

**Verdict: implement.** Every round-6 finding is closed. No blocker and no major was found. Two minors and two nits are text corrections, to be made in the same change. They need no repeat review.

Read: rev 7, plans commit `957f21fecdc71ede372c4b71a67f5b2480ff384c`, as a diff from `7f9e9f1c880d22fe3f6beb74ec5082db3167e15a`. Only round 6's fixes and the statements they touch were read.

New findings: 0 blockers, 0 majors, 2 minors, 2 nits. Of round 6's 5 findings, all 5 are closed.

"Python" is `/home/user/cleverly-tmle/.venv/bin/python -B -W ignore` with one BLAS thread, run in one folder that holds the scripts of the appendix.

## Round 6's findings

| finding | closed? | why |
| --- | --- | --- |
| 1, major: step 5 blocks real rejections | yes | `pilot_dictionary.py designs` reproduces all 13 lines of 2a.1; at most 0.03 of draws are blocked. The wrong sentences are gone, W13 has a case, and P2 gates it |
| 2, major: an extreme value that the sample misses | yes | 2a.3 names the law as the hardest input, with rates by both SEs. The docs and D1 carry it, and the end condition of 2a.4 no longer holds trivially |
| 3, minor: L7 cannot detect a missing unseen term | yes | With one event, step 5 without the unseen events rejects 0.139; the shipped rule 0 |
| 4, minor: statements that disagree | yes | 0.48, the squared typical value, the rows for `c²`, the `WARNING` for a blocked rejection and the docs row are in. The replacement for "2.2 times" is still wrong: new finding 1 |
| 5, nit: a sentence in 2.5 | yes | Reworded as a signal linear in the covariates with skewed noise behind it |

## New findings

### 1. Minor: "up to 3 times nominal" is not the largest fold tail that the checks let through

2.3 says that the fold tail "where the checks let a rejection through is up to 3 times nominal". 2a.3 says the same of "laws it lets through" (20 events, 0.037). The plan's own hardest law whose noise the sample shows has a larger one. `Python pilot_dictionary.py 0.07 60 61`:

```
curved cost 1.5, SD .5, error 2, 5000, 2     L 0.07 | fold tail 0.0617 (nominal 0.0125) combined 0.0057 | ... refused 0.162 blocked 0.017
```

That is 4.9 times nominal, and step 5 lets 0.0057 through. The law that no check can see has fold tails of 0.13 to 0.26 with nothing blocked (cells 85 to 87), up to 21 times nominal. The combined rates are right, so no level claim changes.

**Remediation.** In 2.3 and in 2a.3's "Hardest inputs" write: "up to 5 times nominal on laws whose noise the sample shows (curved cost, log SD 1.5: 0.062), and up to 0.26 on the law under 'What no check can see'".

### 2. Minor: section 5 does not fully follow the new cells

- "M2 and M3 require the same fits to reject above 0.05 once the check is off." M2 now keeps step 5 and drops only its unseen events. Write: "M2 requires it once the unseen events are dropped, M3 once step 5 is off."
- D1 is "the fits of L1", but the law with `M` = 30 needs fits of its own, and the row gives no draws for it. It is also to be "read against both SEs". At `M` = 30 and the boundary, the null is false by the reported SE in every draw, as 2a.3 says, so the second reading is 0 by construction and tells nothing.
  Give the law its own ungated row: 5,000 rows, two folds, 8,000 draws, `M` = 30 at the boundary, and `M` = 45 with `CS` = 0.22 population SEs for the reading by both SEs.
- "Sizing" does not name P2. Add it, and say that each of its two laws is gated alone. Its margin is large (see below).

### 3. Nit: the special case for two values is a choice, not a need, and its edge should be said

A third value anywhere in the arm turns the stricter form off. On the rare law with one event and five more covariates the rate is then 0.0367 instead of 0.0018 (`div=1/3`). This is under 0.05, and it is the disclosed kind: all 147 rejections in 4,000 draws come from the 514 samples with no event in the level, and none from the others (`seen.py`). No change of rule is asked.

**Remediation.** One sentence in 2a.3: "An outcome with a third value gets the three separate events; the same law then gives 0.037 with five more covariates, all from samples without an event."

### 4. Nit: "2a.3's hardest input" in section 5

The rare-level law of L5 is still called "2a.3's hardest input". 2a.3 now names another. Write "2a.3's level rows".

## Checks with no finding

- **`direction_counts` against 2.5, step 5.** They agree. Each arm adds three terms to each sum. Each term is the largest `e²` times `Σf⁴/Σf²`, both over the arm's rows for `u` and over all rows for `c`. All folds' rows are used. The single term of three times the size is only for the first sum, and only when `Y` has at most two values in that arm. The scale is `n_v/n`, and the limit is `r_n/2` for the smaller count in every fold.
- **When the special case can switch wrongly.** A continuous outcome cannot have two values in an arm that passes the count of step 1 (100 rows per fold), except by a real point mass, and then the stricter form can only block more. The arms are judged apart, which is right. For three values see nit 3.
- **Laws with three values or normal noise elsewhere.** One to three events per fold and arm, or half an event, in the left-out level (75% of rows), error 8, five more covariates: elsewhere three equal steps of 0.1, 0.25, 0.5 or 1, or normal noise of SD 0.5 or 1. Combined rate at most 0.0005 in 2,000 draws each, against 0.05 to 0.24 without step 5.
- **The near-binary law with other sizes** (`div=1/3`, 4,000 draws): three more covariates 0.0027; eight 0.0270; half an event 0.0013; two events with three more covariates 0.0003.
- **L7 and M2 fail for the right reason.** With `un=0` the rate is 0.139 and with the shipped rule 0, on the same draws. M2's expected 0.13 is far above its gate at 8,000 draws. A build without the unseen events fails L7.
- **P2 fails for the right reason.** `Python p2.py`, 400 draws, rejections that step 5 blocks among those above the threshold: 14% treated, 1 of 319 as shipped and 69 of 319 (0.216) with one term of three times the size; gamma shape 4, 8 of 386 and 71 of 386 (0.184). The gate of 0.15 on the upper bound passes the first of each pair and fails the second.
- **The reworded end condition** separates the two kinds correctly. On the law with `M` = 30, all 860 rejections in 4,000 draws come from samples without the value; when it occurs, step 1 refuses.
- **Quoted numbers.** Cells 57 to 61 and 85 to 87 agree with 2a.3: combined 0, 0, 0.0007, 0.0057, 0.0027, and 0.1135, 0.1998, 0.2940. The rates by both SEs are 0.077, 0.114 and 0.168 (8,000 draws, SE 0.003 to 0.004) against the plan's 0.07, 0.11 and 0.16. That is within noise of the plan's smaller run.
- **Not tried.** The public `TMLE` call, `dependent`, the 50,000-row cells, and the rest of the plan.

## Appendix: scripts

`brk6.py` is in round 6's appendix. `brk7.py` is `brk6.py` with this law added to `LAWS`:

```python
def three(a, n, rng):   # level 0: 0/1 with rate q; elsewhere three values 0, w, 2w (or normal noise of SD w if nor)
    c = np.where(rng.random(n) < a["s"], 0, 1 + (rng.random(n) < .5)); h = (c == 0) * 1.
    X = np.c_[dummies(c, a["full"]), rng.random((n, a.get("d", 0)))]; G = np.full(n, a["g"]); w = a["w"]
    b = np.where(c == 0, a["q"], w); o = w + w * rng.normal(size=n) if a.get("nor") else w * rng.integers(0, 3, n)
    return X, (rng.random(n) < G) * 1., np.where(c == 0, (rng.random(n) < a["q"]) * 1., o), b, G, h
```

Calls, each argument a quoted string to `brk7.py`:

```
law='refrare',s=.75,q=.00106667,tp=8,d=0,n=5000,K=2,g=.5,full=0,R=4000,un=0        (M2; without un=0: L7)
law='refrare',s=.75,q=.00106667,tp=8,d=5,n=5000,K=2,g=.5,full=0,R=4000,div=1/3     (near-binary; d, q varied)
law='three',s=.75,q=.00106667,tp=8,d=5,n=5000,K=2,g=.5,full=0,R=2000,w=.5          (w, q varied; nor=1)
law='spike',s=.5,sd=.4,lam=1,M=35,frac=.347,n=5000,g=.5,tp=8,K=2,full=0,R=8000     (M=40, frac=.307; M=45, frac=.293)
seen.py: the near-binary call with cut=.5; the spike call with M=30, no frac, cut=15, R=4000
```

`p2.py`

```python
import sys,numpy as np,inspect
sys.path.insert(0,"/home/user/cleverly-beta-plans/rows/X133")
from concurrent.futures import ProcessPoolExecutor
import pilot_dictionary as P
src=inspect.getsource(P.direction_counts); assert "if lump else" in src
exec(src.replace("lump = k == 0 and len(np.unique(Y[rows])) <= 2","lump = LUMP or (k == 0 and len(np.unique(Y[rows])) <= 2)"),P.__dict__)
def job(j): P.LUMP=j[1]; return P.power_one(j[0])
if __name__=="__main__":
    with ProcessPoolExecutor(4) as pool:
        for d in (("normal",-2.0,0),("gamma",0.0,4),("normal",-1.2,0)):
            for L in (False,True):
                t,h,k,f=np.array(list(pool.map(job,[(("ridge0.05",5000,2,.07,s,d,1),L) for s in range(400)]))).T; o=t>h
                print(d,"one term" if L else "shipped","| above threshold %d of 400, blocked %d, share %.3f"%(o.sum(),(o&(f==0)).sum(),(f[o]==0).mean()),flush=True)
```

`seen.py`

```python
# split the last flag: events in the left-out level's treated rows (values > cut), added to run's output as "fold"
import inspect, brk7, numpy as np, sys
from concurrent.futures import ProcessPoolExecutor
src=inspect.getsource(brk7.run).replace("(abs(T[0]) > .75 * se + z * S[0], rej,","(((h==1)&(A==1)&(Y>a['cut'])).sum(), rej,")
exec(src.replace("def run","def run2"),brk7.__dict__)
def f(j): return brk7.run2(j)
if __name__=="__main__":
    with ProcessPoolExecutor(4) as pool:
        for c in sys.argv[1:]:
            a=eval("dict("+c+")"); o=np.array(sum(pool.map(f,[(a,s,a["R"]//4) for s in range(4)]),[]))
            o=o[o[:,5]==0]; print(c,"\n   not refused",len(o),"| events: draws, rejected",[(e,int((o[:,0]==e).sum()),int(o[o[:,0]==e,1].sum())) for e in range(6)],"rejected in all",int(o[:,1].sum()))
```

## Remediation in rev 8

All four findings are adopted as text, with the wording proposed; the law no check can see gets its own ungated row, D3.
