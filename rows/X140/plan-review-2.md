**Verdict: amend then implement.** Part A may start now. Part B waits for findings 1 to 3.

# X140 plan review 2

Plan: `rows/X140/plan.md` rev 2, plans commit `3ddc1848cb4e58cbf2579923f68253fe37feba8f`. Code: cleverly-tmle `eccc61e2`. Scope: the fixes since rev 1 and what they touch. This review accepts no optimization claim.

**Counts:** blocker 1, major 2, minor 4, nit 1.

`collaborative.py` and `glm.py` are under `src/cleverly/longitudinal/` and `src/cleverly/learners/`. All runs used one BLAS thread. "Gap" is the relative difference between a trial's reduced and shipped risk.

## Previous findings

| finding | state |
| --- | --- |
| 1, B4 breaks exact ties | closed for exact ties: no decision differed on uncensored, affine, rare or eight-node panels. B4 has a new failure (finding 1) and the no-op rule has a gap (finding 3) |
| 2, reduced risk off by up to 1e-8 | not closed: the band is wide enough for well-conditioned fits only (finding 1), and too wide to save time at larger n (finding 2) |
| 3, the duplicate design never ties | closed |
| 4, no training row in the arm | closed: `position()` runs throughout |
| 5, tests that fail or were missing | closed except the retention test (finding 4) |
| 6, planned Newton fits | closed: distinct term sets in a split match `plan_selection` and `test_one_path_per_branch_plans_the_newton_fits_exactly`. The new price term is wrong (finding 2) |
| 7, acceptance cells not declared | fixtures closed except one file (finding 7); three part B limits are out of reach or have no margin (finding 2) |
| 8, fallback fluctuation | closed |
| 9, order of random draws | closed |
| 10, two part A details | closed |
| 11, non-finite rule in A2 | closed |
| 12, docs list | closed |
| 13, locator | closed |

## Checks

| check | result |
| --- | --- |
| Winner is always a contender when the reduced risks are good | no finding: the smallest reduced risk is always scored by `position()` and step 4 verifies it |
| Restart pass, `current`, forced addition | no finding: `current` is always a shipped value |
| No contender; all risks non-finite | no finding: a non-finite reduced risk is itself a contender, so the pass is all shipped |
| Non-converged trials | no finding: `max_iter=1` gave 2,707 of 2,781 trials unconverged and no changed decision |
| Warm cache shared by arms and horizons | no finding for well-conditioned fits |
| No-op moves share one bit-identical score | true except from the empty treatment model (finding 3): 0 violations in the other cases |
| Weights with zeros, 2 outer folds, 8 nodes, an all-censored node, heavy tails, `penalty=False`, `g_bounds=(1e-6, 1)` | no decision differed; largest gap 3.3e-7, with extreme weights. The all-censored design gave one usable fit |
| Near-collinear covariates | fails (finding 1) |
| The remaining risk as stated in section 3 | the logic is right: a wrong choice needs an error of about 1e-6 on a trial that is not a contender. The reassurance "45 times smaller" is false (finding 1) |
| Pass-unedited list | no finding, by source. `test_check_4_scoring_the_initial_state_changes_the_selection` patches `score`, which reaches the contenders; step 4 then rescores the pass |
| Baseline times in the 60 min budget | no finding: shipped price in seconds, point (low to high): B-main 1,110 (721 to 3,276), B-large 402, B-redundant 282, B-overlap 281, B-uncensored 229. A cells at small n scale to about 5 min each |

## Findings

### 1. Blocker: a warm fit of near-collinear covariates gives a wrong risk, and the estimate changes

Aliasing keeps a column whose residual is above 1e-11 of its norm (`glm.py:54`, `:657`). A covariate stored next to its rounded copy therefore stays in the model, for example Celsius beside Fahrenheit in 32-bit floats, or shares that sum to one after rounding. Its information matrix is close to singular. Newton from zero and Newton from the accepted fit then stop at different coefficients, and both can report convergence. The conditions of B4 (accepted fit converged, active set, warm convergence, predictor below 15) pass.

The repository's own `rule_decide.py`, given a 32-bit Fahrenheit copy of `W0` (appendix, `f32.py`):

```
plain seeds 1 differ 1 {'passes': 52, 'trials': 192, 'shipped': 87, 'gap': 3.7e-05, 'rescored': 7, ...}
risk a1          shipped  0.052157   rule  0.054118
risk difference  shipped -0.004543   rule -0.002583
```

The shipped fit run twice is identical, so this is the rule. More designs (n 300, 3 covariates, 3 nodes), with the rule driving the search:

| design | fits | wrong decisions | fits with another path or estimate | largest gap |
| --- | ---: | ---: | ---: | ---: |
| copy plus noise of 1e-8 | 13 | 18 | 4 | 4.0e-3 |
| 32-bit Fahrenheit copy | 12 | 1 | 1 | 3.4e-2 |
| three 32-bit shares summing to 1 | 12 | 4 | 1 | 2.3e-2 |
| copy plus noise of 1e-9 | 13 | 6 | 0 | 1.6e-4 |

Step 4 does not protect, because it checks contenders only. B1 and B2 with cold fits are fine: gap 1.8e-10 on the first design and 9.7e-11 on the second. So B4 is the cause.

It also corrects the first review. That review found no warm fit that converged where the cold one did not. Here 14 of 420 accepted warm fits did so in the Fahrenheit design, and 17 of 423 in the shares design.

**Fix.** Use the factor of B3. If any active column's residual is below 1e-4 of its norm in the trial's design, fit the trial cold by today's code. I ran this guard: no wrong decision and no changed fit in 13, 12, 12 and 12 fits of the four designs (same data, except that the 1e-9 design ran one fit fewer), the largest gap was 4.3e-10, and no warm fit converged where the cold one did not. Add the first three designs to the pinned tests and to the reduced-against-shipped test, with a mutation that removes the guard. Restate the largest measured gap.

### 2. Major: the 1e-6 band takes in most trials at the acceptance sizes, so the speed gain goes away

The risk is a sum over units and is mostly the baseline loss. Adding a covariate moves it by a small absolute amount, so relative differences between trials shrink as n grows. In the B-large fixture a pass spans about 1e-7 to 3e-6 of the risk. Every trial in the band costs a shipped solve and a cold fit.

Share of trials that are contenders on the full-branch path (appendix, `band.py`; T 20, horizon 10):

| n, w | band 1e-6 | 1e-7 | 1e-8 | 1e-9 |
| --- | ---: | ---: | ---: | ---: |
| 1,000, 10 | 0.22 | 0.11 | 0.10 | 0.10 |
| 4,000, 20 (B-main) | 0.56 | 0.16 | 0.06 | 0.05 |
| 30,000, 5 (B-large) | 1.00 | 0.62 | 0.40 | 0.22 |
| 30,000, 5, seed 2 | 1.00 | 0.52 | 0.33 | 0.22 |
| 100,000, 5 (first 3 passes) | 1.00 | 0.53 | 0.13 | 0.10 |

Consequences, from measured times per trial and a warm fit at 0.4 to 0.7 of a cold one:

| cell | limit | estimate |
| --- | ---: | ---: |
| B-main | 0.40 | about 0.75 |
| B-large | 0.70 | 0.90 to 1.0 |
| B-overlap | 0.60 | 0.51 to 0.57, no margin |
| B-uncensored | 0.60 | 0.42 |
| B-redundant | 0.75 | 0.54 to 0.61 |

Section 2's "about a fifth at w 100" and the 1,200 core-hours at n 100,000 are unsupported for the same reason. So is the new price term, which counts one shipped solve per pass. B-wide cannot show the problem, because it times the kernel without the decision rule.

**Fix.** Scale the band to the error, not to the risk. With the guard of finding 1 the gap was 2.1e-12 to 3.6e-10 at n 4,000 and 1.3e-10 at n 1,000. The plan's own worst gap is 2.2e-8 at n 300. As absolute errors the largest of these are all near 1e-6, which suggests an absolute band near 1e-5 and a step 4 threshold a tenth of it. That is a lead from few cells, not a proof. Measure the absolute gap over n in {300, 4,000, 30,000} by overlap and weights, set the band at ten times the largest, and record the contender share at the B-main and B-large sizes. Then restate the core-hour estimate, price the measured share, and set the limits before any candidate run. At one contender per pass I estimate about 0.33 for B-large, so its limit is reachable.

### 3. Major: a dropped treatment column is not a no-op from the empty treatment model

Step 3 says the fit and predictions are "the accepted ones, bit for bit". The empty treatment model is a weighted share, computed by hand (`collaborative.py:1013-1016`). A first treatment term that is aliased gives an intercept-only Newton fit instead. The two differ in the last digits:

```
rare covariate (2 ones in 300), 11 fits: 10 passes where the shared score is not the shipped one
one such pass: 53.55692912233929 shared, 53.556929122339135 shipped
```

The probe hides this. It leaves the empty model out of its no-op test (`rule_decide.py`, the last clause of `noop=`), and the plan does not say so. No accepted move changed in the 73 fits where I ran the text as written. The value can still become `current`, so exact ties are no longer today's. This is the fault that the first review's blocker was about.

The wording has a second fault. "Its column is aliased or the split has no fitted node" makes every treatment move a no-op on an uncensored panel. The second half holds for censoring moves only.

**Fix.** Define a no-op by mechanism. A treatment move is one when the accepted treatment model is not empty and its column is aliased in every split. A censoring move is one when, in every split, its column is aliased or no node is fitted. In both cases the rest of the active set must be the accepted one. Add a mutation test in which a rare covariate, constant in a training fold, is the first treatment move.

### 4. Minor: `exact` cannot show a second build

The edited retention test asks that `exact` equals the calls of `position()`, and claims to fail when "a position is built twice". A second build raises both numbers. Today `rebuilt == 0` catches it, and `test_survival_ctmle_retention.py:177` and `:210` need `rebuilt > 0`. The plan names no edit for those two. **Fix.** Keep `rebuilt` beside `exact`, or assert that no `(terms, n_steps)` key repeats in a pass.

### 5. Minor: the self-check test must shift the risk down

"A reduced risk shifted by 1e-5 on the winner triggers step 4" holds only for a downward shift. An upward one takes the winner out of the contenders. The rule then compares only trials whose two risks agree, and picks the runner-up with no rescoring. **Fix.** State a downward shift, and add the upward one as the documented limit of the rule. Scale both to the band chosen under finding 2.

### 6. Minor: three details of the rule are left open

- A contender with a finite reduced risk and a non-finite shipped one gives a NaN comparison, so step 4 stays off. State that it rescores the pass.
- No-op moves share a score, but `move`, `g1_terms`, `g2_terms` and `dropped` differ by move, and `_PathRow.of` reads them from the kept position (`collaborative.py:2759`). State that the winner carries its own.
- B1 always adds the penalty. `penalty=False` must return zero, as `score` does (`collaborative.py:1385`). The probe ignores the setting too.

### 7. Minor: the probe and the fixture differ from the text

- The probe reads each no-op's own shipped score, so it never tests the sharing of step 3. My runs did.
- It leaves unconverged trials out of the smallest risk and out of step 4. The plan includes them, which is the safer reading.
- It takes aliasing from the cold fit, so B3 has no end-to-end evidence yet. The planned test covers it.
- `rule_common.py` reads and runs `proto_surv.py` from a fixed path, so the runner must copy three files, not two.

**Fix.** Name the third file and say in section 2 what the probe does not simulate.

### 8. Nit: name what the smallest risk is taken over

Step 2 should say whether "the smallest" includes unconverged trials.

## Not checked

- No acceptance cell was run. The B-main estimate combines the contender share of a whole path with times per trial from its first 8 passes. The other B estimates use times and shares from up to 55 s of a path.
- The absolute band of finding 2 was not run as a rule.
- Part A changes were read, not run again.

## Appendix: two scripts

Run with the repository's Python, `OMP_NUM_THREADS=1` and `OPENBLAS_NUM_THREADS=1`.

`f32.py`, finding 1:

```python
import sys
D='/home/user/cleverly-beta-plans/rows/X140/probes/'; sys.path.insert(0,D); sys.argv=['x','plain','1']
s=open(D+'rule_decide.py').read()
mk='''
def make(n,w,T,h,seed,**_):
    rng=np.random.default_rng(9); W=rng.normal(size=(n,w)); W[:,w//2:]=(W[:,w//2:]>0); W[:,2]=np.float32(1.8*W[:,0]+32)
    lin=np.clip(W@np.r_[.5,-.4,0.],-6,6)
    A=rng.binomial(1,1/(1+np.exp(-lin))); hz=1/(1+np.exp(3-.5*lin+.4*A)); c=1/(1+np.exp(3.5-.4*lin-.2*A))
    ev=np.full(n,T); d=np.zeros(n,int); al=np.ones(n,bool)
    for k in range(1,T+1):
        X=al&(rng.random(n)<c)&(k>1); ev[X]=k-1; al&=~X
        E=al&(rng.random(n)<hz); ev[E]=k; d[E]=1; al&=~E
    C_=[f"W{i}" for i in range(w)]; df=pd.DataFrame(W,columns=C_); df["time"]=ev.astype(float); df["event"]=d; df["A"]=A
    return LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=C_)
'''
exec(s.replace("bad=0; t=time.time()",mk+"bad=0; t=time.time()"))
print(r0.to_frame()[["estimand","psi"]]); print(r1.to_frame()[["estimand","psi"]])
```

`band.py n w seed strong seconds`, finding 2:

```python
# contenders per band along whole paths, driven by the reduced cold score; the winner's state is shipped
import sys; n,w,seed=map(int,sys.argv[1:4]); strong=float(sys.argv[4]); LIM=float(sys.argv[5]); sys.argv=['x']; sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X140/probes')
from rule_common import *
d=make(n,w,20,10,seed,strong=strong); BS=(1e-6,1e-7,1e-8,1e-9); S=dict(paths=0,passes=0,trials=0); cnt=np.zeros(4,int); T0=time.time()
class Stop(Exception): pass
def path(self,plan,horizon,branch,train,visit=None):
    W=self.data.weights*(1. if train is None else train.astype(float)); acc=[]; rem=[m for p in self.pools for m in p]; start=self.start; steps=0; st=False
    def terms(mv): c=(set(),set()); [c[0 if a=="g1" else 1].add(b) for a,b in mv]; return self._ordered(0,c[0]),self._ordered(1,c[1])
    pos=orig(self,plan,branch,train,terms([]),None,start,horizon,W,0); cur=pos.risk
    while rem:
        q=[]
        for mv in rem:
            if time.time()-T0>LIM: raise Stop
            r,cv,_=fast(self,plan,branch,train,terms(acc+[mv]),start,horizon,W,parts); q.append(r if cv else np.inf)
        q=np.array(q); cnt[:]+=[(q<=q.min()*(1+b)).sum()+np.isinf(q).sum() for b in BS]; S["trials"]+=len(q); S["passes"]+=1
        b=int(np.argmin(q)); new=orig(self,plan,branch,train,terms(acc+[rem[b]]),rem[b],start,horizon,W,steps)
        if not new.risk<cur and not st: st=True; steps+=1; start=pos.state; continue
        st=False; acc.append(rem.pop(b)); pos=new; cur=new.risk
    S["paths"]+=1
C._HazardSelector.path=path
C._HazardSelector.cross_validate=lambda self,plan,h: (self.path(plan,h,"full",None), 1/0)
try: SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[10],selection_folds=2,random_state=0).fit(d)
except (Stop,ZeroDivisionError): pass
print(dict(n=n,w=w,seed=seed,strong=strong),S,"contender share by band",dict(zip(BS,np.round(cnt/S["trials"],2))))
```

## Remediation (plan rev 3)

| finding | answer |
| --- | --- |
| 1 | Accepted, and answered at the cause: warm starts are dropped, so every trial uses the shipped mechanism fit. The first three designs give no differing fit in 27 fits (`probes/rule3.py`) and join the pinned tests. In place of the warm start, B3 is a one-sweep Newton iteration with the same bits (`probes/onesweep.py`) |
| 2 | Accepted. The absolute gap was measured (`probes/gapabs.py`, `rule3.py`): at most 1.0e-6, at n 300 with treatment coefficients times 6, and 1.9e-8 at n 1,000 to 30,000. The band is 1e-4 absolute, step 4 triggers at 1e-5. Contender shares and costs at every cell size are in section 2 (`probes/cellcost.py`); limits, price terms and the core-hour projection (about 3,000, not 1,200) are restated |
| 3 | Accepted: a no-op is defined by mechanism, with the empty treatment model excluded, and the test is added |
| 4 | Accepted: `rebuilt` stays, `exact` is added, and the test asserts that no key repeats in a pass |
| 5 | Accepted: both shifts are tests, scaled to the new band |
| 6 | Accepted: all three details are in section 3 |
| 7 | Accepted: the third file is named. The new probe shares the no-op score, includes unconverged trials and covers `penalty=False`; shared aliasing is no longer in the plan. Section 2 says what the probe leaves out |
| 8 | Accepted: unconverged trials count in the smallest |
