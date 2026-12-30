# X393 independent plan review

Scripts and outputs: [evidence-review](evidence-review/). The report calls that folder `scratch`.

**Stop** — 2 blockers, 5 major, 1 minor. X393 rev 1 fails its own hazard SE gate. Redesign the variance rule before implementation.

## Blocker · The reported SE can double even at zero bias

High confidence. §§2, 2a, 3–4, `plan.md:58–62,72,110,118,142`, `estimators/tmle.py:6441–6461`, `probes/settle.patch`.

I used 16 independent groups of 24, balanced exposure, six independent fair binary outcomes per arm per group, each repeated at W=0 and 1. This is ordinary clustered data with a deliberately severe **one-iteration limit** on iterative targeting. The ridge outcome regression shrinks the arm difference. By symmetry both procedures have mean zero. The solved difference has variance 2(.25)/96 = .00520833. The 100,000-draw simulation gives .00523435 solved and .00124792 limited. In 32 library fits the shipped limited RMS SE was .03789 against sampling SD .03533. The trial gives .07756, more than 50% up in 32/32, including the one converged full fit. The first reported estimate is .01529, its solved centre .03125. The difference is random, so treating it as bias misses the failure.

The small simulation solves the ridge intercept equation q₁+q₀=p₁+p₀ and slope equation 192(p₁−q₁)=logit(q₁)/C−logit(q₀)/C. The normalized two-arm step shifts logits by ±√2 × 1e−5. Agreement with the 32 actual limited estimates is within 1.9e−9. Even a perfect solved-variance oracle gives .07217/.03533 = 2.04, outside D3's .90–1.15 if applied here. The upper target is .04063. No increase in solve accuracy closes that gap.

Smallest tested change for this law is keeping matched user controls and centre, giving .03789/.03533 = 1.07. That alone misses T1. Record open refits, withhold unsupported intervals or offer a separately labelled solved fit with its own estimate. Test both targets. This blocks the blanket replacement. The stress setting is optional and 0/32 default SEs changed.

`check.py` ran once per tree. The first three lines per run are the separate exact-law check.

**check.py**

~~~
import sys,time,warnings
if 'trial' in sys.argv: sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly import ReplicateDesign
from cleverly.data import CausalData
from cleverly.estimators import TMLE
from sklearn.linear_model import LogisticRegression as LR
warnings.filterwarnings('ignore')
g=np.repeat(np.arange(16),24)
a=np.tile(np.repeat([0,1],12),16)
cols={f'r{i}':(g!=i)*16/15 for i in range(16)}
def fit(y,c=.04,**kw):
    d=pd.DataFrame(dict(W=np.arange(384)%2,A=a,Y=y,w=1.,**cols))
    x=CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W'],
        weights='w',replicates=ReplicateDesign(tuple(cols),'JK1',mse=True))
    r=TMLE(outcome_learner=LR(C=c,tol=1e-10),treatment_learner=LR(),
        random_state=0,cross_fit=False,replicate_variance='refit',
        simultaneous=False,**kw).fit(x).single()
    e=next(iter(r.estimates.values()))
    return e.psi,e.std_error,all(f.converged for f in r.repeats[0].fluctuations.values())
limit=dict(step_bound=1e-5,max_iter=1)
y=(np.arange(384)%12<6+2*(1-a)*(2*(g%2)-1)).astype(int)
for rule in ['relative','scaled_var','sample_size']:
    print(rule,fit(y,1,stopping=rule,**limit))
rng=np.random.default_rng(393)
ys=rng.binomial(1,.5,(32,192)).repeat(2,axis=1)
for kw in [{},limit]:
    start=time.process_time()
    z=np.array([fit(y,**kw) for y in ys])
    print('limited',bool(kw),'first',z[0],'converged',sum(z[:,2]),
          'SD,mean SE,RMS SE,sec',np.round([z[:,0].std(ddof=1),z[:,1].mean(),
          np.mean(z[:,1]**2)**.5,(time.process_time()-start)/len(z)],6))
    np.savetxt('scratch/'+sys.argv[1]+str(bool(kw))+'.txt',z)
~~~

**main.log**

~~~
relative (0.0, 0.04133893449360373, True)
scaled_var (0.0, 0.04133893449360373, True)
sample_size (0.0, 0.041311554864694566, True)
limited False first [0.03125    0.05935368 1.        ] converged 32.0 SD,mean SE,RMS SE,sec [0.056954 0.076428 0.077557 1.058594]
limited True first [0.01529134 0.02902897 0.        ] converged 1.0 SD,mean SE,RMS SE,sec [0.027845 0.037339 0.037888 0.995117]
~~~

**trial.log**

~~~
relative (0.0, 0.04303314829119334, True)
scaled_var (0.0, 0.04303314829119334, True)
sample_size (0.0, 0.04303314829119334, True)
limited False first [0.03125    0.05935368 1.        ] converged 32.0 SD,mean SE,RMS SE,sec [0.056954 0.076428 0.077557 0.980957]
limited True first [0.01529134 0.05935368 0.        ] converged 1.0 SD,mean SE,RMS SE,sec [0.027845 0.076428 0.077557 1.02832 ]
~~~

**law.py**

~~~
import numpy as np
from scipy.special import expit,logit
rng=np.random.default_rng(393)
p=rng.binomial(96,.5,(100000,2))/96
p[:32]=np.random.default_rng(393).binomial(1,.5,(32,16,2,6)).mean((1,3))
m=p.mean(1)
x=p[:,1]-p[:,0]
d=x*.49
for _ in range(6):
    u,v=m+d/2,m-d/2
    k=2/(192*.04)
    d-=(d+k*(logit(u)-logit(v))-x)/(1+k*(1/u/(1-u)+1/v/(1-v))/2)
s=np.sign(x)*np.sqrt(2)*1e-5
z=expit(logit(u)+s)-expit(logit(v)-s)
for a in (x,z):
    print('variance SD mean',np.round([a.var(),a.std(),a.mean()],8))
print('max gap',np.max(abs(z[:32]-np.loadtxt('scratch/mainTrue.txt')[:,0])))
for b in ['False','True']:
    f=np.loadtxt('scratch/main'+b+'.txt')
    t=np.loadtxt('scratch/trial'+b+'.txt')
    print(b,'changed SE',sum(t[:,1]!=f[:,1]),'over 50% up',sum(t[:,1]>1.5*f[:,1]))
~~~

**law.log**

~~~
variance SD mean [ 0.00523435  0.07234879 -0.0001226 ]
variance SD mean [ 1.247920e-03  3.532596e-02 -5.996000e-05]
max gap 1.8830078607479095e-09
False changed SE 0 over 50% up 0
True changed SE 32 over 50% up 32
~~~

## Blocker · The row's own stop condition fires on converged hazards

High confidence. §§2a.4, 3, T2, `plan.md:110,118,142`, `longitudinal/hazard.py:5225–5268`, `longitudinal/estimator.py:8356–8378`.

The plan keeps a larger first step. On ordinary two-visit outcomes with eight clusters and the optional .05 step plus scaled_var, all five full fits converge. All ten trial SEs miss the default by over 1e−6 even in absolute units. Seed 396 moves .06707768 to .06744677 (+.55%). That is small in practice. It blocks the explicit gate, independently of the sampling-variance failure. In a separate relative-only walk at seed 396 the two converged first estimates were .139168 and .138823 (`walk.py`, `walk.log`).

`mixed.py` prints convergence and two SEs for shipped behavior (both jackknife patch hooks disabled), trial and default. `fix.py` forces .001 in the refits at seed 393 and recovers both default SEs to displayed precision. This fixes the numerical gate only. Decide which estimator to report before requiring this identity. Put the mixed case before D1.

**mixed.py**

~~~
import sys,warnings
sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly.longitudinal import LongitudinalData,LTMLE
from cleverly.longitudinal import estimator as mod
from sklearn.linear_model import LogisticRegression
warnings.filterwarnings('ignore')
settle,test=mod.settle,mod.unsettled
for seed in range(393,398):
    r=np.random.default_rng(seed)
    n=160
    w=r.normal(size=n)
    a=r.binomial(1,1/(1+np.exp(-w)))
    y=r.binomial(1,.26,n)
    z=np.maximum(y,r.binomial(1,.23,n))
    d=pd.DataFrame(dict(g=np.arange(n)//20,w=w,a=a,y=y,z=z))
    data=LongitudinalData.from_frame(d,baseline=['w'],treatment='a',outcome=['y','z'],id='g')
    def run(step,rule="relative"):
        x=LTMLE({'one':[1]},n_folds=1,outcome_learner=LogisticRegression(),
            treatment_learner=LogisticRegression(),simultaneous=False,random_state=0,
            cluster_variance='jackknife',survival_model='hazard',targeting='one_step',
            step_size=step,stopping=rule).fit(data)
        return x.converged,[(e.psi,e.std_error,e.supplies_inference) for e in x.estimates.values()]
    mod.settle,mod.unsettled=settle,test
    base=run(.001)
    large=run(.05,"scaled_var")
    mod.settle=lambda x:False
    mod.unsettled=lambda x:False
    old=run(.05,"scaled_var")
    print(seed,*(str(int(c))+" "+str(np.round([v[1] for v in es],8))
        for c,es in (old,large,base)),flush=True)
~~~

**mixed.log**

~~~
393 1 [0.04225496 0.03420048] 1 [0.06050339 0.03979907] 1 [0.06052731 0.03979524]
394 1 [0.05853892 0.06618639] 1 [0.05474329 0.06117385] 1 [0.05475329 0.06118915]
395 1 [0.04882106 0.09418827] 1 [0.05739717 0.08124012] 1 [0.05764784 0.08132362]
396 1 [0.06754653 0.09481185] 1 [0.06744677 0.07563163] 1 [0.06707768 0.07536773]
397 1 [0.04273809 0.05130494] 1 [0.04055048 0.03428818] 1 [0.04058395 0.03428384]
~~~

**fix.py**

~~~
exec(open("scratch/mixed.py").read().split("for seed")[0])
def force(x):
    settle(x)
    x.step_size=.001
settle_original=settle
mod.unsettled=test
seed=393
exec(open("scratch/mixed.py").read().split("for seed in range(393,398):")[1].split("    mod.settle,")[0].replace("\n    ","\n"))
mod.settle=force
print(run(.05,"scaled_var"))
~~~

**fix.log**

~~~
(True, [(0.26120443544263033, 0.06052731461516266, True), (0.3833558349646522, 0.039795237578701105, True)])
~~~

## Major · The score is not an estimate-error bound

High confidence. §2, `plan.md:47–58,62`, `methods.py:868–882`, `fluctuation/_score.py:732–787` (library paths relative to `src/cleverly`).

The seminorm inequality holds. A uniform little-o bound suffices in the worst case. A common error cancels in the mean-centred jackknife, so it is not necessary. More importantly, the code tests a score. With constant propensity p and prediction q, an arm update has score (observed treated fraction / p) × (treated mean − prediction). At fraction .05, p=.5 and residual .04 the score is .004, inside 1/200, while the arm error is eight times that threshold. Log ratios can amplify it again. Even if scaled_var bounded the estimate directly, the cap at 10 leaves 0.1 SE asymptotically. That gives only an order-SE bound.

Require local identification, a uniformly controlled inverse score derivative and plug-in derivative on the inference scale, stable nuisance fits and folds, and a negligible residual relative to sampling error for first-order equivalence. For a moving hazard covariate, require the same asymptotic linear expansion along both paths. Strict convexity on observed rows alone proves none of this. Keep the interval allowance separate from that proof.

## Major · A node bound drops an unrelated interval

High confidence. §§2a.3–4, 3, T4–5, `plan.md:106–110,121–130`, `longitudinal/sequential.py:4979–5042`, `fluctuation/iterative.py:1583–1595`, `longitudinal/estimator.py:7174–7187`.

The sequential solver explicitly finds **no root**, returns failure `bound_excludes_data` and leaves separation unset. The trial reads that as an open finite-root solve. The every-step clip also skips separation testing altogether. Conversely, a single separated node can cause the proposed fit-wide skip to hide another open node.

With default solver controls, eight groups, rates .05 and .32 and a declared .03 lower bound, 7/12 fits lost the common-arm interval despite convergence of the full fit. All seven recover the shipped SE when fitted alone. This is an optional bound, not evidence of loss with all settings default. The proposed warning about submodel_alpha points to the wrong control.

`bounds.py` compares today's jackknife (new veto disabled, controls already default), trial, then trial on the common arm alone when different. Each pair gives full convergence and SE or None. Keep a failure on the affected arm and its dependent contrasts, inspect each node and fold, and name node_bounds. Splitting the fit saved 7/7 here.

**bounds.py**

~~~
import sys,warnings
sys.path.insert(0,'scratch/trial/src')
import numpy as np,pandas as pd
from cleverly.longitudinal import LongitudinalData,LTMLE
from cleverly.longitudinal import estimator as m
from sklearn.linear_model import LogisticRegression as LR, LinearRegression
warnings.filterwarnings('ignore')
test=m.unsettled
for seed in range(393,405):
    r=np.random.default_rng(seed)
    a=np.arange(96)%2
    d=pd.DataFrame(dict(g=np.arange(96)//12,w=r.normal(size=96),a=a,
        y=r.binomial(1,np.where(a,.05,.32))))
    data=LongitudinalData.from_frame(d,baseline=['w'],treatment=['a'],outcome='y',id='g')
    def run(hook,both=True):
        m.unsettled=hook
        x=LTMLE({'zero':[0],**({'one':[1]} if both else {})},n_folds=1,
            outcome_learner=LinearRegression(),treatment_learner=LR(),node_bounds={1:(.03,1.)},
            simultaneous=False,random_state=0,cluster_variance='jackknife').fit(data)
        e=x['ey_regimen[zero]']
        return x.converged,round(e.std_error,7) if e.supplies_inference else None
    old=run(lambda x:False)
    reasons=set()
    def inspect(x):
        if not test(x): return False
        for f in x.repeats[0].fits.values():
            for s in f.steps:
                if s.fluctuation and not s.fluctuation.converged:
                    reasons.add((f.regimen.label,s.fluctuation.failure))
        return True
    new=run(inspect)
    print(seed,old,new,run(test,False) if old!=new else '-',sorted(reasons),flush=True)
~~~

**detail.log**

~~~
393 (True, 0.0650138) (True, 0.0650138) - []
394 (True, 0.0201557) (True, 0.0201557) - []
395 (True, 0.0996253) (True, 0.0996253) - []
396 (True, 0.0382447) (True, None) (True, 0.0382447) [('one', 'bound_excludes_data')]
397 (True, 0.0866213) (True, None) (True, 0.0866213) [('one', 'bound_excludes_data')]
398 (True, 0.0558732) (True, None) (True, 0.0558732) [('one', 'bound_excludes_data')]
399 (True, 0.0728404) (True, 0.0728404) - []
400 (True, 0.0845088) (True, None) (True, 0.0845088) [('one', 'bound_excludes_data')]
401 (True, 0.0558128) (True, None) (True, 0.0558128) [('one', 'bound_excludes_data')]
402 (True, 0.0753262) (True, None) (True, 0.0753262) [('one', 'bound_excludes_data')]
403 (False, 0.074195) (False, 0.074195) - []
404 (True, 0.0641574) (True, None) (True, 0.0641574) [('one', 'bound_excludes_data')]
~~~

## Major · A different centre is invisible and a failed centre blames good columns

High confidence. §§2–3, 6, `plan.md:60,128–131,157`, `data/replicates.py:17–27`, `inference/replicate.py:308–314,1045–1069,1254–1276`.

For settled draws S, settled full value s, reported value t and d=s−t, changing from s to t adds 2d Σcᵣ(Sᵣ−s) + d² Σcᵣ. The cross term need not vanish. For two equally weighted deviations .01 and .03 with d=−.02, the form drops from .0005 to .0001. The sums of coefficients are 1 for BRR, 1/(1−ρ)² for Fay, J−1 for JK1 and Σₕ(nₕ−1) for standard JKn. A common offset cancels under matched centring. The form includes the displacement of the replicate cloud from its own full statistic, without measuring arbitrary bias against truth.

The extra fit correctly centres **the solved statistic**. Today the summary's R refits refer to the reported statistic. With 16 successful columns and a failed centre the plan would mark all 16 failed, so the unchanged summary names 16 bad columns. Even on success it reports 16 refits and hides the 17th fit and its value. Store the centre, its provenance and failure separately, show both values when different, and test the summary after serialization. Keep the original matched pair for inference on a limited statistic.

## Major · A derived ratio still uses the limited estimate

High confidence. §§2a.2, 4, `plan.md:97–101,142`, `inference/results.py:1173–1217,2224–2258`, `inference/replicate.py:1094–1148`.

The shipped derived log risk ratio uses gradients (1/a,−1/b) at the reported arms. Replacing only their covariance cannot deliver default-fit SEs. For limited arms (.2,.4), solved arms (.1,.4) and solved covariance .0001 I, the trial gives √.003125 = .05590 against √.010625 = .10308 at the solved arms. This algebra concerns a ratio built after fitting, distinct from a directly refitted ratio. Even a perfect covariance oracle misses the 1e−6 gate. Boundary-node supplements and reference df also still come from the original fit.

Use matched full values for gradients and covariance, or restrict equivalence claims to direct refits, with a separate test for derived ratios and smooth contrasts. A fixed linear contrast passes this particular check.

## Major · The sampling gate can pass after discarding failures

High confidence. §§2a, 4–5, `plan.md:78–84,149–153`, `probes/declared-settle.md:11–17`, `probes/read_settle.py:29–40`.

D3 computes spread and coverage only among shown intervals. A method showing just 100 of 600, with SE/spread 1 and 95 covered, passes .943−.015 = .928 even if the other 500 fail. Even shipped sample_size and scaled_var pass on all 600 (ratios .948 and .976, coverage .960 and .953). D3 tests average calibration on one law. It cannot establish improvement. D1 compares the output dictionary, omitting the separately recorded full convergence flag, warnings and most stored state. D5 has no gate.

Require matched draws, count missing intervals against the denominator and report losses separately. At 600 and 566 default covers, require at least 557 covered, plus a retention gate. Compare paired coverage with uncertainty. Include the ridge, mixed hazard and bound witnesses before the long screen. Keep D2's relative tolerance and missing-interval rule explicit in §2a.4. A changed default needs one disposition across §§2a and 5, since recording a difference does not satisfy the stop rule.

## Minor · The extra fit is missing from both memory estimates

High confidence. §3.5 and T7, `plan.md:129,147`, `estimators/tmle.py:6755–6757`, `estimators/_memory.py:909–920`, `longitudinal/_memory_guard.py:2136–2142,2981–2985`.

Both memory paths still count R. With 16 columns and 17 available workers the parallel fit term can use 17 workers against 16 budgeted, a 6.25% increase in that term. I did not run parallel fits. Share the task count across preview and memory, retain R as the actual column count, and test an empty-follower early return. The preview counts nominal learner fits as an upper bound (`longitudinal/estimator.py:10423–10456`).

## Route audit and checks with no finding

- **Entry points.** No fifth direct worker found. Point dispatch is at `estimators/tmle.py:5503–5518`, longitudinal at `longitudinal/estimator.py:9444–9457`. The point gates at 2585–2694 exclude repeated, cross-fitted fold-specific or fold-evaluated updates, learned rules, incremental, vector and continuous dose fits. The longitudinal gates at 8082–8184 exclude repeats, learned regimens, joint learners and continuous nodes. Replicate refits exclude cross-fitting. Frozen folds and seeds, positive-mass deletions and the follower check remain relevant. No finding on private copies or ordinary raised refits.
- **Cases omitted or conflated in §1.** Point intermediate levels and missingness use the same workers (`estimators/tmle.py:3230,2684–2692,6450–6456`). A fitted fold-average policy can actually solve per fold (`longitudinal/sequential.py:6840–6945`). The combined flag is all-converged and separation is joined. Inspect individual folds for mixed failures. D4 uses a fitted policy returning a constant map (`probes/mixed369.py:8–18`), so it cannot detect relearning a data-dependent policy. Discrete survival and hazards enter LTMLE. Separate mediation, continuous survival and blip refits (`estimators/mediation.py:1584`, `survival/engine.py:1418`, `longitudinal/blip.py:3078`) do not add a direct worker.
- **Nested callers.** Ordinary bootstrap draws (`estimators/tmle.py:12574`, `longitudinal/estimator.py:12122`) are separate and cannot request both variances. Bootstrap weight columns do use the replicate worker. BRR, Fay and bootstrap perturbations can be SE-sized too (`inference/replicate.py:25–35`), so deletion scale alone cannot justify the distinction. Refutation, including bootstrap stability and measurement error, can replay an estimator retaining an inner jackknife (`validation/refute.py:4006,4369,4465,5573,6893`). Duplicating replicate rows is refused at 2094. Simulated confounding also calls stored estimators (`sensitivity/simulated_confounding.py:2377`, `sensitivity/_simulated_confounding_longitudinal.py:818`). Missingness refuses replicate refits and omitted-variable limits exclude these variances (`sensitivity/missingness.py:184`, `sensitivity/omitted_variable.py:2282`). Learner checks can switch to linearized variance (`validation/_learner_assessment.py:496,627`). Test a stored replay and its costs.
- **X369 does not agree.** `X369/plan.md:134,237` fails every regimen on any unconverged deletion (10/20 at seed 375). X393 §8 explicitly supersedes that rule. Replace both specifications and T7 together. D4's 61 retained intervals concern the fixed arm, not validation of the fitted policy's variance.
- **Exact feasibility.** Each deletion changes the control mean by ±2/180. The treated mean stays .5. JK1 gives √(16 × 15/16)/90 = .0430331483. With the original arm order and learner tolerance (`exact.py`, `exact.log`), shipped SEs were .04119161 twice and .04116437, about 4.3% short. The trial reaches the target in all three rules in `check.py`. That validates the solved-law calculation. The first shipped lines above use tighter learner tolerance and reversed arm order.
- **Reference and cost.** No independent critical-value change found. Equal small clusters use t with J−2 df (8 gives 6, 95% critical 2.447). JK1 with 16 contributing groups gives 15 (2.131). BRR and unadjusted Fay use indicator rank minus one, JKn groups minus strata, subject to caps (`inference/cluster.py:2518`, `data/replicates.py:990`, `inference/replicate.py:401`, `inference/influence.py:3368`). These references presume the variance belongs to the statistic. CPU seconds per fit were 1.059 → .981 default and .995 → 1.028 limited (+3.3%). These single runs do not establish a speedup. The centre adds 1/16 to the replicate count.
- **Independent screens.** `archive.py` and `archive.log` reproduce 648 D1 output matches, 2,630 intervals, 576 D2 SE ratios (.7472–2.3011 shipped, .9999999909–1.0000000041 trial), D3 trial coverage 585/600 and 576/600 and 61 D4 matches per tree. `rare.py` and `rare.log` found zero new vetoes in 192 default deletions across 24 one-node and two-visit hazard fits (8 groups, rates .04 and .32, seeds 393–404). `tiny.py` and `tinymain.log`, `tinytrial.log` matched all four JK1 SEs (.02502–.04355) with one event weight 1e−9 and one ordinary event in that arm.

## Limits

No test suite or registered study ran. Sparse checkout excluded canonical replicate tables including `tests/canonical/{few_cluster_floor_ltmle,replicate_weight_tmle}/replicates.parquet`, property tables, compressed pilot rows and other large study outputs. I could not verify study-wide invariance. I did not independently run all design families, best-iterate mutations, loaded-result replays, nested callers or every empty-cell combination. The default screens establish no universal guarantee. Git status reported no tracked changes and warned that the global ignore file was unreadable.

## Commands and tools used

PowerShell with `Get-Content`, `Get-ChildItem`, `Get-Command`, `Get-Process`, `Select-String`, `Select-Object`, `Where-Object`, `ForEach-Object`, `Measure-Object`, `Resolve-Path`, `Join-Path`, `New-Item`, `Copy-Item`, `Set-Location`, `Tee-Object`, `Out-Null`, LF writes via `Write-Lf` and .NET File APIs. `rg`, `git rev-parse HEAD`, `git ls-files -t`, `git status --short --untracked-files=no`, `git apply` on the scratch source copy. Single-threaded Python with bytecode disabled, `-c`, `check.py main|trial`, `law.py`, `exact.py main`, `walk.py`, `mixed.py`, `fix.py`, `rare.py`, `bounds.py`, `tiny.py main|trial`, `archive.py`.
