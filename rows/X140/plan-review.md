**Verdict: amend then implement.** One blocker, in B4. Part A may start once findings 5 and 9 to 11 are amended; part B waits for findings 1 to 6.

# X140 plan review

Plan: `rows/X140/plan.md` rev 1, plans commit `32dcd9ce63797c74c32f1047d7ef4674a23e92ce`. Code: cleverly-tmle `eccc61e2`. Stage: plan review; it accepts no optimization claim.

**Counts:** blocker 1, major 6, minor 5, nit 1.

| component | verdict |
| --- | --- |
| A1, A2, A3 | READY after findings 5 and 9 to 11 |
| A4 | READY |
| B1, B2 | REVISE (findings 2, 4) |
| B3 | READY |
| B4 | REVISE (finding 1) |
| tests, records, acceptance | REVISE (findings 3, 5, 6, 7) |

**Is the row statistical?** No, once findings 1, 2 and 4 are fixed: no estimand, loss, penalty or rule then moves. As written it is not result-preserving. B4 changes estimates on an uncensored panel.

`ctmle.py`, `collaborative.py` and `hazard.py` below are under `src/cleverly/`. "Reduced" is the probe's own `fast()` (B1 and B2); "warm" adds B4 as the plan states it. The driver is in the appendix. All runs used one BLAS thread.

## Plan claims checked

| claim | verdict |
| --- | --- |
| Baseline facts in the scope table (`ctmle.py:5427`, `5576`, `5602`, `5632`, `4169-4170`, `5745`, `5211`, `_oat_stack.py:867-878`) | true; `ctmle.py:5000` is a docstring line (finding 13) |
| `_plan_selector` knows the path length before any fit (`ctmle.py:3604-3625`) | true |
| `SurvivalCTMLE` cross-validates first (`collaborative.py:2689-2696`) | true |
| A2: `apply` rebuilds a targeted fit without a solve (`ctmle.py`, `_Selector.materialize`) | true, by source |
| A3: `RowDesign.rows` returns the same bytes (`causal_data.py:1853-1866`) | true, by its contract; the `oat` caller needs care (finding 10) |
| A4: the penalty is `tr(Cov) + n mean^2` (`ctmle.py:6098`); streaming keeps the selection | no finding: 200 `ordered` fits with a complement-coded pair, 0 changed selections, estimate difference 0 |
| B1: targeting arm a moves no other level and no later node (`hazard.py:3169-3230`) | true |
| B1: a row with `A != a` adds nothing to score or scale | true (`hazard.py:2952-3005`) |
| B1: score and scale both divide by the row count, so the stopping rules do not change | true for the main loop; false in the fallback fit (finding 8) |
| B1: the finite-difference step reads the largest covariate over its cells | true (`hazard.py:3751`); the size of the effect is understated (finding 2) |
| B1: penalty over every positive-weight row, other-arm loss constant in a pass | true |
| Same iteration count in each solve | held in every run here, including `max_iter=1` and `2` |
| Observation weights with zeros | same estimates bit for bit (60 zeros of 300, 196 solves, largest risk gap 3.2e-12) |
| B2: an aliased move reproduces the accepted candidate exactly | false under B4 (finding 1); false for inexact copies (finding 2) |
| B3: the aliasing from the factor's columns | no finding: `_active_columns_blocked` already runs the same loop on an `R` factor (`glm.py:622-642`) |
| B4: a separated fit keeps today's last iterate | no finding: in 10,111 heavy-tailed logistic fits, no warm fit converged where the cold one did not; 4 went the other way, which the fallback covers |
| Only accepted full-data positions feed the unconverged-mechanism warning | true (`collaborative.py`, `run_selection`, `_PathRow.of`); its meaning holds |
| 2,250, 7,950 and 1,970 core-hours | solves 2,254 and builds 7,944 reproduced; Newton gave 1,687 with 10 outer folds and approximate row counts, so consistent |
| X230, X279, X137 | no finding: X230 is docs lines 110-115, X279 a refusal text; no shared function |
| Sources | no finding: the greedy search (`collaborative.py:255`) and the two orderings (`collaborative-tmle.md:133`) are already stated so. Section 9 claims no more |

## Findings

### 1. Blocker: B4 breaks exact ties, so an uncensored panel gets another estimate

`greedy_rule` compares each trial with `current`, the accepted move's own trial risk (`collaborative.py:1242-1290`). Under B4 that risk comes from the warm fit. The next pass reads the accepted mechanism from the cold fit. A move that changes nothing should tie `current` exactly and force a restart. It now differs in the last digits, so about half the time it reads as an improvement and is accepted without the restart.

This is not a corner case. With no censoring, every censoring move is such a move. A covariate that is an affine copy of another is one too.

`t2.py nocens B1234 12` (n 300, w 3, T 3, horizon 2, 2 selection folds):

```
nocens B12   seeds 12 est differ 0 analysis path differ 0
nocens B1234 seeds 12 est differ 1 analysis path differ 7
scaled B1234 seeds 14 est differ 7 analysis path differ 10   (largest relative change 0.0047)
```

At seed 6 the selection for `a1` moves from 2 to 3 terms:

| | baseline | with B4 |
| --- | ---: | ---: |
| risk, a1 | 0.0460 | 0.0502 |
| risk difference | -0.0643 | -0.0601 |
| its plug-in interval | (-0.126, -0.005) | (-0.123, 0.006) |

The plan's evidence cannot see this: section 2 says `equal.py` ran "without the B3 and B4 fits".

**Fix.** Decide near-ties with today's code. In each pass, take every trial within a band (say 1e-6 relative) of the pass minimum or of `current`, score it with `position()`, and let the rule read those values. Let `current` always be the accepted position's shipped risk. Give a move that changes no active column or no fitted node the accepted risk itself, with no solve; without that, an uncensored panel loses the speed gain. `greedy_rule` calls `score` one move at a time, so say how `path` supplies a pass. Add an uncensored panel to the tests and to the acceptance cells.

### 2. Major: the reduced risk is off by up to 1e-8, not 1e-10, and that reorders redundant covariates

Section 3 says a ranking can differ only for risks that agree "to about 1e-10 relative". With the same mechanism fits (B1 and B2 alone), the largest gaps by treatment strength were:

```
strong 3, seed 3, default bounds   8.5e-09     strong 3, seed 3, g_bounds (1e-4, 1)  9.7e-09
strong 6, seed 1                   2.1e-09     strong 6, seed 2                      1.9e-09
```

The planned test and the B-wide limit are 1e-8, so they have no margin.

A covariate coded with its complement (`W2 = 1 - W0`) or as an affine copy gives risks that tie only to rounding. The reduced score then picks another member of the pair:

```
onehot B12 seeds 12 est differ 3 analysis path differ 8   (largest relative change 3.8e-14; selected terms differ at seed 8)
scaled B12 seeds 12 est differ 5 analysis path differ 8   (largest relative change 1.6e-12)
```

Estimates hold to 1e-12, but `moves`, `g1_terms` and `g2_terms` change. "Today's bits unless a ranking differs" is therefore weak for ordinary dummy coding.

**Fix.** The band of finding 1 fixes this too. Set its width from the measured error, at least ten times 1e-8, and record the largest gap over a grid of overlap. Restate the claim.

### 3. Major: the duplicate-covariate evidence and test never reach a tie

Ingestion drops an exact copy before the search:

```
make(..., mode="dup").baseline_names    -> ('W0', 'W1')
make(..., mode="onehot").baseline_names -> ('W0', 'W1', 'W2')
```

`tests/unit/test_survival_ctmle_planned_work.py:164` pins the same rule. So the "duplicated covariate" design of section 2, and the "duplicated terms" half of the fourth B test, exercise nothing.

**Fix.** Use designs that keep the redundant column: a complement, an affine copy, a sum of two covariates, a covariate equal to treatment, and no censoring at all. Assert in each that a tie with `current` occurs, as `test_the_witness_law_ties_and_restarts` does. Run them with B1 to B4 together, and add a mutation that lets the warm risk stand as `current`.

### 4. Major: the reduced solve fails when a training fold holds no row of the arm

The selection split is not stratified by treatment (`collaborative.py:2221`), and `selection_split=` accepts any labels. A rare arm can miss a fold's training rows. The shipped solve sees a zero score and returns. The reduced solve has no rows:

```
t12.py  base ok [0.0752, 0.1431, -0.0679]
        B12  ZeroDivisionError Weights sum to zero, can't be normalized
```

**Fix.** With no positive-weight row in the arm, score the trial as the start state's loss plus the penalty, with no solve. Test it with a declared split.

### 5. Major: tests listed as passing unedited will fail, and other callers are missing

| test | why it fails |
| --- | --- |
| `test_survival_ctmle_retention.py:120, 182, 249` | asserts `rebuilt == 0`; the plan counts every accepted position there |
| same file, `:310` | asserts `run.solves` equals the calls of `position()`; trials no longer call it |
| same file, `:169` | edits a source line of `path` that B1 replaces |
| `test_patience.py`, `test_a_fold_path_longer_than_the_full_path_is_not_read_past_it` | the full path is stubbed at 4 positions; A1 takes the length from the settings instead |
| `test_ctmle_sequence_witness.py`, `test_ctmle_sequence_replay.py` | their harness finds the selector through `_indexed_candidates_path` (`tests/canonical/ctmle_sequence_witness/harness.py:268-288`) |

The last row was run, with `build_path` reading `iter_path` as A1 needs for `lasso`: `RuntimeError: expected one analysis-sample selector, captured 0`.

Not named in the plan at all:

- `test_survival_ctmle_planned_work.py:161` and `:456` (finding 6).
- `test_ctmle.py:684, 721` and `test_simulated_confounding.py:1446, 1484`, which call `build_path` and `cross_validate(path)`.
- `tests/canonical/ctmle_sequence_witness/harness.py`, which the replay tests of a registered study use.

**Fix.** List each file with the property it guards and how the edited test still fails when that property breaks. Either keep `build_path`, `cross_validate(path)` and `_indexed_path` as they are, or name the edits.

### 6. Major: the planned Newton fits do not stay exact

Section 3 says "the planned counts stay exact for the same reason". That holds for pairs and solves. It does not hold for Newton fits: each accepted term set is fitted warm as a trial and cold when accepted. Paths of one branch also share trial fits today through `_g1` and `_g2`. A warm trial fit depends on its parent, so a shared cache would make a risk depend on which path ran first.

`test_one_path_per_branch_plans_the_newton_fits_exactly` (`:139-161`) requires `low == high == counted`. The test at `:456` also bounds the calls of `candidate` by the solves. `plan_selection`'s docstring and `collaborative-tmle.md:643-645` state the same definition.

**Fix.** Define the count for warm and cold fits, change `plan_selection` and its text, and state the trial cache's key and scope: branch, term set and parent, or one path only.

### 7. Major: the acceptance cells are not fully declared

- **Fixtures.** Only the A-ordered and A-greedy cells name a learner, and "L0" is defined only in a probe. No cell names its data law, seed, outcome learner or fold counts. For A-oat it decides the reading: at n 20,000, p 100 the baseline peak is 794.5 n-vectors with `GLM` and 427.1 with scikit-learn's logistic regression.
- **Difficult cells.** No cell has a tie or an uncensored panel, where finding 1's fix costs time.
- **Scale.** The procedure asks for 100k and 300k subjects where safe. Part B's public claim rests on n 8,000 alone, and part A stops at 100k.

The limits themselves can fail and are reachable:

| cell | estimate |
| --- | --- |
| B-main baseline wall | 627 s by the shipped price (418 to 1,809), default 5 selection folds; 3 pairs in about 45 min |
| A-ordered baseline wall | at most about 1,300 s: the audit's 1,326 s run included the logistic preorder, which `ordering=` skips |
| A-oat, one arm design alive at a time | 0.74 (`GLM`) and 0.78 (scikit-learn) of baseline, against 0.90 |

**Fix.** Write out each fixture. Add B-uncensored at B-main's size. Add one larger part B public cell, for example n 30,000, w 5, one horizon, or limit the claim to n 8,000 in the PR and docs.

### 8. Minor: the fallback fluctuation reads rows that the reduced solve drops

`hazard.py:_newton` scales its gradient by the mean absolute covariate over every at-risk row, with no weight. In a selection fold that includes the held-out rows of arm a. Its step check also uses the loss summed over both arms. So "their ratio does not depend on it" is false there. With the fallback forced:

```
t7.py  scale all rows / positive-weight rows: full 2.60  reduced 1.00;  largest risk gap 6.3e-14
```

The effect is harmless at the present tolerance. **Fix.** Correct the text, and add one test that forces the fallback.

### 9. Minor: A1 changes the order of random draws

The analysis path would run after the folds. A learner with `random_state=None` that draws from NumPy's global generator then gets other draws under a user's `np.random.seed`. The plan mentions only the order of failures. **Fix.** State that only seeded learners keep their digits.

### 10. Minor: two part A details to pin

- `_cross_fit_outcome_adaptive` predicts on every row and then takes the test rows (`ctmle.py`, `run_fold`). It does not use `cross_fit_predictions`, so the `_nuisance.py:4422` pattern does not carry over. Build one arm's full design at a time, and keep predicting on all rows.
- In `_oat_stack.py:867-878` the arm's design is already a temporary of the comprehension. That step changes nothing; drop it.

### 11. Minor: `final_step` and the pass's best need the non-finite rule

Both maps today turn a non-finite score into `inf` before `argmin` (`ctmle.py:5181-5225`, `_indexed_path_iter`), so index 0 wins when none is finite. A streaming "keep the smaller" with a raw NaN first never replaces it. **Fix.** State the mapping and test a NaN first option in `final_step`; `test_a_non_finite_criterion_is_never_chosen` covers only the path.

### 12. Minor: the docs list is short

Add these:

- `collaborative-tmle.md:640-671`: Newton fits "cached across arms and horizons", a solve that "works on whole (n, T) arrays whatever the horizon", the three price terms and the held-out ratios. The plan lists only 674-677.
- `longitudinal-tmle.md:4543-4570`: which positions the search holds, and the guard's terms.
- `point-treatment-tmle.md:3879`: "`CTMLE` ... builds whole designs the model does not count".
- The module docstring of `_selection_cost.py`.

### 13. Nit: one locator

`ctmle.py:5000` should be `4989`, where `build_path` slims the path and each candidate keeps its propensity.

## Not checked

- Bootstrap replays, `repeats` and `learners` with `PropensityArrays` were read, not run. They call the same search.
- Outer folds and all-censored nodes were not run with the reduced score; the planned test covers both.
- The acceptance cells were not run. Wall times are estimates.

## Appendix: the driver

`common.py`, then `t2.py <design> <kind> <seeds>`. `B12` replaces each trial's risk by the probe's reduced risk; `B1234` also takes the moved mechanism from a warm fit. The kept state is always the shipped one, as the plan says.

```python
import sys,os,time,warnings,json
os.environ["OMP_NUM_THREADS"]=os.environ["OPENBLAS_NUM_THREADS"]="1"
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
P='/home/user/cleverly-beta-plans/rows/X140/probes/proto_surv.py'
src=open(P).read()
HEAD=src.split("n,w,T,h=map")[0]; exec(HEAD)
FAST="orig=C._HazardSelector.position"+src.split("orig=C._HazardSelector.position")[1].split("parts={}\ndef both")[0]
exec(FAST); parts={}
def make(n,w,T,h,seed,strong=1.,mode="",cens=True,**kw):
    rng=np.random.default_rng(seed); W=rng.normal(size=(n,w)); W[:,w//2:]=(W[:,w//2:]>0)
    b=strong*np.r_[.5,-.4,np.zeros(w-2)]
    if mode=="onehot": W[:,0]=(W[:,0]>0); W[:,2]=1-W[:,0]
    if mode=="scaled": W[:,2]=-1.7*W[:,0]+.3
    if mode=="dup": W[:,2]=W[:,0]
    A=rng.binomial(1,1/(1+np.exp(-W@b))); hz=1/(1+np.exp(3-.5*(W@b)+.4*A)); c=1/(1+np.exp(3.5-.4*(W@b)-.2*A))*cens
    if mode=="leak": W[:,2]=2.*A+1
    ev=np.full(n,T); d=np.zeros(n,int); alive=np.ones(n,bool)
    for k in range(1,T+1):
        X=alive&(rng.random(n)<c)&(k>1); ev[X]=k-1; alive&=~X
        E=alive&(rng.random(n)<hz); ev[E]=k; d[E]=1; alive&=~E
    df=pd.DataFrame(W,columns=[f"W{i}" for i in range(w)]); df["time"]=ev.astype(float); df["event"]=d; df["A"]=A
    return LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=[f"W{i}" for i in range(w)])
def fit(data,h,**kw):
    return SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[h],**{**dict(selection_folds=2,random_state=0),**kw}).fit(data)
# --- B4 warm fits in their own cache
WG={}
def warm(blocks,active,target,weights,coef0):
    real=np.zeros
    first=[True]
    def z(shape,*a,**k):
        if first[0] and shape==coef0.size: first[0]=False; return coef0.copy()
        return real(shape,*a,**k)
    np.zeros=z
    try:
        with np.errstate(all="ignore"): return C._newton_passes(blocks,active,target,weights)
    finally: np.zeros=real
stat={"warm":0,"cold":0,"warmconv_coldnot":0}
def warmfits(m,mech,branch,train,terms,parent):
    key=(id(m),mech,branch,terms)
    if key in WG: return WG[key]
    cache=m._g1 if mech==0 else m._g2; fitter=m._fit_treatment if mech==0 else m._fit_retention
    cold=cache.get((branch,terms))
    if cold is None: cold=cache[(branch,terms)]=fitter(branch,train,terms)
    par=cache.get((branch,parent)); out=[]
    if par is None: par=cache[(branch,parent)]=fitter(branch,train,parent)
    new=[t for t in terms if t not in parent][0]; pos=terms.index(new)
    for (fold,fr,pred),cp,pp in zip(m._splits(branch,train),cold.parts,par.parts):
        cf,pf=(cp[1],pp[1]) if mech==0 else (cp[2],pp[2])
        fitted=() if mech==0 else cp[3]
        nf=cf
        if cf is not None:
            off=(1 if mech==0 else len(fitted))
            if mech==0 and pf is None:
                pa=np.array([True]); 
                pc=np.array([np.log(pp[2]/(1-pp[2]))]) if 0<pp[2]<1 else None; pconv=pc is not None
            else: pa,pc,pconv=pf.active,pf.coef,pf.converged
            want=np.insert(pa,off+pos,True)
            if pconv and (want==cf.active).all():
                full=np.zeros(pa.size); full[pa]=pc; full=np.insert(full,off+pos,0.)
                if mech==0:
                    cols=[m.covariates.index(t) for t in terms]; X=np.column_stack([np.ones(fr.sum()),m.data.baseline[fr][:,cols]])[:,cf.active]
                    f=warm(lambda:iter([(slice(None),X)]),cf.active,(m.observed==1).astype(float)[fr],m.data.weights[fr],full[cf.active])
                else:
                    mem=[np.flatnonzero(m.eligible[:,k]&fr) for k in fitted]
                    D=C._StackedDesign(m.data.baseline,m.observed,mem,tuple(fitted),[None if t==C.TREATMENT_TERM else m.covariates.index(t) for t in terms],m.block_rows)
                    f=warm(lambda:D.blocks(cf.active),cf.active,np.concatenate([m.censored[r,k] for r,k in zip(mem,fitted)]).astype(float),np.concatenate([m.data.weights[r] for r in mem]),full[cf.active])
                if f.converged:
                    nf=f; stat["warm"]+=1; stat["warmconv_coldnot"]+=(not cf.converged)
                else: stat["cold"]+=1
            else: stat["cold"]+=1
        out.append((cp[0],nf,cp[2]) if mech==0 else (cp[0],cp[1],nf,cp[3]))
    WG[key]=replace(cold,parts=tuple(out)); return WG[key]
class View:  # mechanisms seen by the trial score: trial cache for the moved mechanism, accepted (cold) cache for the other
    pass
def fastwarm(s,plan,branch,train,terms,move,start,horizon,weights):
    m=s.mechanisms
    if move is not None:
        mech=0 if move[0]=="g1" else 1
        parent=tuple(t for t in terms[mech] if t!=move[1])
        cache=m._g1 if mech==0 else m._g2
        w=warmfits(m,mech,branch,train,terms[mech],parent)
        cold=cache[(branch,terms[mech])]; cache[(branch,terms[mech])]=w; last.clear()
        try: return fast(s,plan,branch,train,terms,start,horizon,weights,parts)
        finally: cache[(branch,terms[mech])]=cold; last.clear()
    last.clear(); return fast(s,plan,branch,train,terms,start,horizon,weights,parts)
st2={}
def install(kind):
    st2.clear(); st2.update(n=0,maxrel=0.,mism=0,nonconv=0); parts.clear(); last.clear(); WG.clear()
    def position(self,plan,branch,train,terms,move,start,horizon,weights,n_steps):
        r=orig(self,plan,branch,train,terms,move,start,horizon,weights,n_steps)
        q,cv,it=(fastwarm(self,plan,branch,train,terms,move,start,horizon,weights) if kind=="B1234" else fast(self,plan,branch,train,terms,start,horizon,weights,parts))
        st2["n"]+=1; st2["maxrel"]=max(st2["maxrel"],abs(q-r.risk)/abs(r.risk)); st2["mism"]+=int(it!=r.record.n_iter or cv!=r.record.converged); st2["nonconv"]+=not r.record.converged
        return replace(r,loss=q-r.penalty)
    C._HazardSelector.position=orig if kind=="base" else position
def cmp(data,h,kind,**kw):
    install("base"); r0=fit(data,h,**kw); install(kind); r1=fit(data,h,**kw); C._HazardSelector.position=orig
    o=dict(kind=kind,sel=[],est=float(0))
    for k in r0.selection:
        a,b=r0.selection[k],r1.selection[k]
        o["sel"].append(dict(k=str(k),moves=a.moves==b.moves,steps=a.n_steps==b.n_steps,selected=(a.selected,b.selected),terms=a.selected_terms==b.selected_terms, s0=a.n_steps if a.n_steps!=b.n_steps else 0,s1=b.n_steps if a.n_steps!=b.n_steps else 0))
    f0,f1=r0.to_frame(),r1.to_frame(); x=f0.select_dtypes("number").to_numpy(float); y=f1.select_dtypes("number").to_numpy(float)
    o["est"]=float(np.nanmax(np.abs(x-y)/np.maximum(1e-300,np.abs(x)))); o["bitwise"]=bool(f0.select_dtypes("number").equals(f1.select_dtypes("number")))
    o.update({k:float(v) for k,v in st2.items()}); return o
```

```python
from common import *
import sys
name=sys.argv[1]; kind=sys.argv[2]; S=int(sys.argv[3]); 
kw=dict(plain={},dup=dict(mode="dup"),onehot=dict(mode="onehot"),scaled=dict(mode="scaled"),nocens=dict(cens=False))[name]
bad=[];nb=0
t=time.time()
for seed in range(S):
    if time.time()-t>50: S=seed; break
    o=cmp(make(300,3,3,2,seed,**kw),2,kind)
    if not o["bitwise"]:
        s=[(x["moves"],x["steps"],x["selected"],x["terms"]) for x in o["sel"]]
        bad.append((seed,f'{o["est"]:.2g}',s,f'{o["maxrel"]:.1e}'))
    nb+= not all(x["moves"] and x["steps"] for x in o["sel"])
print(name,kind,"seeds",S,"est differ",len(bad),"analysis path differ",nb,flush=True)
for b in sorted(bad,key=lambda z:-float(z[1]))[:3]: print("   ",b)
```

The smaller checks (`t7`, `t12`) call the same `install` and `fit`: `t7` replaces `hazard._secant_step` by a function that returns `None`; `t12` passes `selection_split=np.where(A == 1, 0, np.arange(n) % 2)`.

## Remediation (plan rev 2)

| finding | answer | where |
| --- | --- | --- |
| 1 | adopted, with one addition: every pass winner and near-tie is scored by `position()`, so `current` is always a shipped risk; no-op moves share one shipped score; a self-check rescores the pass when the two risks disagree. Tried on the review's own designs with B1 to B4 together: no fit differs | sections 2 and 3 |
| 2 | adopted: band 1e-6 relative; the claim and test tolerances restated. Gaps up to 1.7e-5 turned up in unconverged mechanism fits, so those are predicted by today's code (B2) and a warm fit past a linear predictor of 15 is refitted cold (B4); the largest gap is then 2.2e-8 | sections 2 and 3 |
| 3 | adopted: exact duplicates dropped from the evidence and tests; redundant designs that ingestion keeps, each asserting a tie | sections 2 and 4 |
| 4 | adopted, more simply: such a branch uses `position()` throughout | section 3 |
| 5 | adopted: every edited test and harness named with its property | section 4 |
| 6 | adopted: the Newton count is of distinct models; cache key and scope stated; the price adds the cold refits | section 3 |
| 7 | adopted: fixtures written out; 300k, uncensored, redundant and n 30,000 cells added; claim limited to the sizes run | section 5 |
| 8, 9, 10, 11, 12, 13 | adopted | sections 1, 3, 4 and 7 |
