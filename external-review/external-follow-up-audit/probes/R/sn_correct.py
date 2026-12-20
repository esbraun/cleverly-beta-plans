"""Excluded SNMM pilot and deterministic design checks. No main or confirmation CLI."""
from collections import Counter
from itertools import product
import json
import math
import os
from pathlib import Path
import resource
import sys
from time import monotonic
import warnings

import numpy as np
import pandas as pd
from scipy.stats import binom, binomtest

from cleverly.exceptions import CleverlyError
from cleverly.learners import GLM
from cleverly.longitudinal import StructuralNestedMean

PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
N, R, ALPHA = 2000, 16000, .0002
P = .0005141505829491666
RARE = 1 - 2*P
KEYS = ("blip[A1:1:intercept]", "blip[A2:1:A1]", "blip[A2:1:intercept]", "ate_regimen[a vs n]")
TRUTH = np.array([2., .7, .5, 3.2])
CASES = ("ordinary", "tail", "dense", "missing", "five", "six", "clump", "warn")


def emit(event, **fields):
    print(json.dumps(dict(event=event, **fields), allow_nan=False, sort_keys=True), flush=True)


def require(ok, *details):
    if not ok:
        raise ValueError(str(details))


def err(a, b):
    return float(np.max(np.abs(np.asarray(a)-np.asarray(b))))


def law(r):
    # Index 4W + 2A1 + A2. Construct the joint law independently of the GLM checks.
    states = np.array(list(product((0, 1), repeat=3)))
    joint = np.array([.1875, .1875, .125*(1-r), .125*r,
                      .0625, .0625, .375*(1-r), .375*r])
    w, a, b = states.T
    require(np.all(joint>0) and abs(joint.sum()-1)<1e-14, "probability table")
    p = .25+.5*w
    g = .5+(r-.5)*a
    require(err(joint,.5*np.where(a,p,1-p)*np.where(b,g,1-g))<1e-15, "factorization")
    return states, joint, (a==1)&(b==0)


def outcome(w, a, l, b, v):
    return w + l + a + (.5+.7*a)*b + v


def exact_law(r):
    states, joint, hit = law(r)
    expected_mass = P if r==RARE else .25
    require(abs(joint[hit].sum()-expected_mass)<1e-15, "rare indicator mass")
    require(abs(joint[hit & (states[:,0]==1)].sum()/expected_mass-.75)<1e-12,
            "rare W composition")
    # +/-1 is a cubature for centered additive disturbances in conditional means.
    w,a,b = np.repeat(states,4,axis=0).T
    u,v = np.tile(np.array(list(product((-1.,1.),repeat=2))), (8,1)).T
    wt = np.repeat(joint/4,4)
    l = w+a+u
    y = outcome(w,a,l,b,v)
    def effects(lag):
        def f(x,z):
            return outcome(w,x,w+lag*x+u,z,v)
        return np.column_stack([f(1,0)-f(0,0),f(1,1)-f(1,0)-f(0,1)+f(0,0),
                                f(0,1)-f(0,0),f(1,1)-f(0,0)])
    require(err(effects(1), TRUTH)<1e-13 and err(effects(0), TRUTH)>.9,"blip truth")
    p = .25+.5*w
    m = .5*(1-p)+r*p
    g = .5+(r-.5)*a
    q1 = 2*w+2*p+.25*(1-p)+1.2*r*p
    q2 = w+l+a+.25+(1.2*r-.25)*a
    h1 = w[:,None]
    h2 = np.column_stack([w,l,a])
    checks = {}
    # m22 product is formed by multiplying back A1, never by fitting A1*A2 on H2.
    for name,x,target,expected in (
            ("q1",h1,y,q1), ("m11",h1,a,p), ("m21",h1,b,m),
            ("m21_product",h1,a*b,r*p), ("q2",h2,y,q2), ("m22",h2,b,g)):
        observed = []
        for row in x:
            same = np.all(x==row,axis=1)
            observed.append(wt[same] @ target[same] / wt[same].sum())
        fit = GLM(family="gaussian" if name.startswith("q") else "binomial")
        pred = fit.fit(x,target,sample_weight=wt).predict(x)
        checks[name] = [err(observed,expected),err(pred,expected)]
        require(max(checks[name])<1e-9,"nuisance",name,checks[name])
    # Exact class failures, even for the dense law.
    reduced = GLM(family="gaussian").fit(h2[:,[0,2]],y,sample_weight=wt).predict(h2[:,[0,2]])
    omit_l = err(reduced,q2)
    bad_product = err(p*m,r*p)
    require(omit_l>.9 and err(p,np.full(len(p),.5))>.2 and err(q1,wt@y)>1.,
            "coarsening control")
    require(err(r*p,m)>.3 and err(a*g,g)>.4,"product/time-index control")
    if r==RARE:
        require(bad_product>.08 and err(g,.5)>.4,"conditional dependence control")
    # Moments of the residualized score with all future blips removed.
    own = b-g
    z = np.column_stack([own,a*own])
    raw = y-q1-2*(a-p)-.5*(b-m)
    s1 = wt @ ((a-p)*(raw-.7*(a*b-r*p)))
    s2 = (wt * (y-q2-(.5+.7*a)*own)) @ z
    wrong = float(wt @ ((a-p)*raw))
    require(abs(s1)<1e-12 and err(s2,0)<1e-12 and wrong>.05,"score control")
    emit("law", r=r, joint=joint.tolist(), rare=float(joint[hit].sum()),
         truth=TRUTH.tolist(), nuisance_errors=checks, omitted_L=omit_l,
         product_independence_error=bad_product, omitted_future_score=wrong)


def tail_mass():
    k = np.arange(6,N+1)
    sf = float(binom.sf(5,N,P))
    pm = binom.pmf(k,N,P)/sf
    require(abs(pm.sum()-1)<1e-11 and abs(sf-.0006824922756304)<1e-14
            and abs(pm[0]-.8563893690865)<1e-12,"tail law")
    return pm/pm.sum()


def design():
    pm = tail_mass()
    sf = float(binom.sf(5,N,P))
    # Exactly one of the five 400-row blocks can contain every hit when K >= 6.
    loss = float(5*binom.sf(5,400,P)*(1-P)**1600/sf)
    hyper = sum(pm[k-6]*5*(math.comb(400,k)/math.comb(N,k)) for k in range(6,401))
    require(abs(loss-hyper)<1e-13 and 0<loss<.001, "fold probability")
    other = float((3*binom.cdf(49,N,.25)+15*.75**1600)/sf)
    require(other<1e-100, "other structural exclusions")
    stuck = float(binomtest(R,R,float(pm[0])).pvalue)
    require(stuck<=.001,"stuck mutation")
    require(binomtest(R,R,loss).pvalue<=.001 and binomtest(0,6*R,.75).pvalue<=.001,
            "clump or rare-W mutation invisible")
    emit("selection", tail=sf, six=float(pm[0]), clumped=loss, other_bound=other,
         stuck_p=stuck, planned_tail=R, hypergeometric=float(hyper))
    power(1-loss)
    power(.99)
    power(.90)


def gate(m):
    h = binom.ppf(ALPHA,m,.95).astype(int)
    h = h - (binom.cdf(h,m,.95)>ALPHA).astype(int)
    require(np.all(binom.cdf(h,m,.95)<=ALPHA) and np.all(binom.cdf(h+1,m,.95)>ALPHA),
            "cutoff crossing")
    return h


def planning_grid(n, rho):
    lo = int(binom.ppf(1e-14,n,rho))
    hi = int(binom.ppf(1-1e-14,n,rho))
    m = np.arange(max(lo,500),hi+1)
    weight = binom.pmf(m,n,rho)
    omitted = float(binom.cdf(m[0]-1,n,rho)+binom.sf(m[-1],n,rho))
    require(omitted<1e-11 and abs(weight.sum()+omitted-1)<1e-9, "planning mass")
    h = gate(m)
    radius = np.array([math.isqrt(19*int(x)//400) for x in m])
    require(np.all(400*radius**2<=19*m) and np.all(400*(radius+1)**2>19*m),"near edge")
    return m,weight,h,radius,omitted


def power(rho):
    m,w,h,d,om1 = planning_grid(R,rho)
    mc,wc,hc,_,om2 = planning_grid(4*R,rho)
    require(gate(np.array([500,1600,3200])).tolist()==[455,1486,2994],"gate controls")
    for q in (.95,.945,.94,.936,.92):
        direct = float(w @ binom.cdf(h-d-1,m,q))
        near = float(w @ (binom.cdf(h+d,m,q)-binom.cdf(h-d-1,m,q)))
        fresh = float(wc @ binom.cdf(hc,mc,q))
        final = direct + near*fresh
        if q==.95:
            require(final<=2*ALPHA,"per-target null bound")
        if q==.94 and rho>=.99:
            require(final>.95,"power at .94")
        emit("power", rho=rho, q=q, first=float(w @ binom.cdf(h,m,q)), direct=direct,
             near=near, fresh=fresh, final=final, omitted_bound=om1+om2,
             short500=float(binom.cdf(499,R,rho)), short1600=float(binom.cdf(1599,R,rho)),
             expected_issued=R*rho, nominal_mcse=math.sqrt(.0475/(R*rho)))


def partitions(seed):
    order = np.random.RandomState(seed).permutation(N)
    out = np.empty(N,dtype=int)
    out[order] = np.repeat(np.arange(5),400)
    return out


def frame(case,seed,fit_seed):
    rng = np.random.default_rng(seed)
    states, joint, hit = law(.5 if case=="dense" else RARE)
    if case in ("ordinary","dense"):
        idx = rng.choice(8,size=N,p=joint)
    else:
        k = (6+int(rng.choice(N-5,p=tail_mass())) if case=="tail" else
             {"missing":0,"five":5,"six":6,"clump":6,"warn":6}[case])
        def sample(mask,n):
            q = joint[mask]
            return rng.choice(np.flatnonzero(mask),size=n,p=q/q.sum())
        pool = np.concatenate([sample(hit,k),sample(~hit,N-k)])
        if case in ("six","clump","warn"):
            # Wiring fixtures use deterministic rank positions inside known folds.
            blocks = [np.flatnonzero(partitions(fit_seed)==j) for j in range(5)]
            order = np.concatenate(blocks) if case=="clump" else np.stack(blocks).T.ravel()
        else:
            order = rng.permutation(N)
        idx = np.empty(N,dtype=int)
        idx[order] = pool
        require(int(hit[idx].sum())==k,"requested K")
    w,a,b = states[idx].T
    l = w+a+rng.normal(size=N)
    y = outcome(w,a,l,b,rng.normal(size=N))
    return pd.DataFrame(dict(W=w,A1=a,L2=l,A2=b,Y=y))


def wiring(f, result, folds):
    # Fit H1 by stratum averages. H2 fits one main-effects logit and OLS.
    w,a,l,b,y = (f[name].to_numpy(float) for name in ("W","A1","L2","A2","Y"))
    h2 = np.column_stack([w,l,a])
    q1,p,m,t,q2,g = np.empty((6,N))
    for j in range(5):
        test = folds==j
        train = ~test
        for level in (0.,1.):
            sub = train & (w==level)
            for dest,source in ((q1,y),(p,a),(m,b),(t,a*b)):
                dest[test & (w==level)] = source[sub].mean()
        x = np.column_stack([np.ones(N),h2])
        q2[test] = x[test] @ np.linalg.lstsq(x[train],y[train],rcond=None)[0]
        g[test] = GLM(family="binomial").fit(h2[train],b[train]).predict(h2[test])
    diag = result.structural_diagnostics
    actual = np.asarray([v[:,0] for v in diag.class_probabilities])
    prob_error = err(actual,np.stack([p,g]))
    # Solve both equations at once, ordering columns as A1, A2, A1*A2.
    d = a-p
    r = b-g
    z = np.column_stack([r,a*r])
    X = np.column_stack([d,b-m,a*b-t])
    Z = np.column_stack([np.zeros(N),z])
    h = np.vstack([d @ X,z.T @ Z])
    coef = np.linalg.solve(h,np.r_[d @ (y-q1),z.T @ (y-q2)])
    score = np.column_stack([d*(y-q1-X@coef),z*(y-q2-Z@coef)[:,None]])
    ic = N * score @ np.linalg.inv(h).T
    contrast = np.array([[1,0,0],[0,0,1],[0,1,0],[1,1,1]])
    es = [result.estimates[k] for k in KEYS]
    point_error = err(contrast @ coef,[e.psi for e in es])
    curve_error = err(ic @ contrast.T,np.column_stack([e.influence_curve for e in es]))
    # Deliberate mutation: omit the off-diagonal propagation to the A1 coefficient.
    wrong = N*score[:,0]/h[0,0]
    loss = err(wrong,ic[:,0])
    expected_ratios = [np.mean(d*d)/np.var(a),np.mean(r*r)/np.var(b),
                       np.mean(a*r*r)/(a.mean()*np.var(b))]
    ratio_error = err(np.concatenate(diag.identification_ratio), expected_ratios)
    require(prob_error<1e-8 and point_error<1e-7 and curve_error<1e-5 and ratio_error<1e-8,
            "OOF/score mismatch",prob_error,point_error,curve_error,ratio_error)
    require(loss>1e-4, "off-diagonal mutation invisible")
    return dict(probability_error=prob_error, point_error=point_error, curve_error=curve_error,
                ratio_error=ratio_error, omitted_block_difference=loss, ratios=expected_ratios)


def attempt(case,seed,fit_seed):
    start = monotonic()
    folds = partitions(fit_seed)
    f = frame(case,seed,fit_seed)
    codes = (2*f.A1+f.A2).to_numpy()
    c = np.bincount(codes,minlength=4).tolist()
    cells = (c[:2],c[2:],[sum(c[:2]),sum(c[2:])])
    info = min((u*v/(u+v) if u+v else 0.) for u,v in cells)
    train = [np.bincount(codes[folds!=j],minlength=4).tolist() for j in range(5)]
    absent = [j for j,t in enumerate(train) if min(t)==0]
    expected = ("missing" if min(c)==0 else "floor" if info<5 else
                "split" if absent else "return")
    if case in ("missing","five","six","clump","warn"):
        require(expected==dict(missing="missing",five="floor",six="return",
                               clump="split",warn="return")[case], "fixture",case)
    margin = .15 if case=="warn" else .01
    record = dict(case=case,seed=seed,fit_seed=fit_seed,k=c[2],counts=c,training=train,
                  rare_W1=int(f.W.to_numpy()[codes==2].sum()),
                  info=info,expected=expected,margin=margin)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            result = StructuralNestedMean(
                {"a":1,"n":0},reference="n",blip_features={1:[],2:["A1"]},
                outcome_learner=GLM(family="gaussian"),treatment_learner=GLM(family="binomial"),
                n_folds=5,random_state=fit_seed,positivity_margin=margin).fit(
                    f,outcome="Y",treatment=["A1","A2"],baseline=["W"],
                    time_varying=[[],["L2"]],family="gaussian")
        except CleverlyError as exc:
            message = str(exc)
            correct = (type(exc).__name__=="DataError" and "node 2 (A2)" in message and
                       ((expected=="missing" and "no row with A1 != 0" in message) or
                        (expected=="floor" and "too weakly identified" in message) or
                        (expected=="split" and any(f"training rows of fold {j} " in message
                                                  for j in absent))))
            record.update(returned=False,refusal=type(exc).__name__,message=message[:900],ok=correct)
        else:
            report = result.to_frame().set_index("estimand")
            ok = expected=="return" and np.array_equal(result.folds.assignment,folds)
            states = {}
            for k in KEYS:
                e = result.estimates[k]
                public = (e.psi,e.std_error,*e.ci)
                row = report.loc[k]
                same = tuple(row[x] for x in ("psi","std_err","ci_lower","ci_upper"))==public
                label = e.support.label
                states[k] = [label,e.support.row,str(e.inference),str(e.interval_scale),same]
                ok = (ok and e.supplies_inference and same and row["support"]==label=="supported"
                      and e.support.row=="G42.two_nodes" and str(e.inference)=="influence_curve"
                      and str(e.interval_scale)=="skew_t" and public[1:]==(e.plugin_std_error,*e.plugin_interval)
                      and all(map(math.isfinite,public)) and public[1]>0 and public[2]<public[3])
            record.update(returned=True,states=states,ok=bool(ok))
    record["warnings"] = dict(Counter(x.category.__name__ for x in seen))
    record["warning_examples"] = {x.category.__name__:str(x.message)[:500] for x in seen}
    record["fit_seconds"] = monotonic()-start
    if record["returned"]:
        record.update(wiring(f,result,folds))
        expected_warning = bool(min(record["ratios"])<margin)
        record["ok"] &= record["warnings"]==({"PositivityWarning":1} if expected_warning else {})
        if case in ("six","warn","dense"):
            record["ok"] &= expected_warning==(case=="warn")
    elif seen:
        record["ok"] = False
    record.update(seconds=monotonic()-start,rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    emit("attempt",**record)
    return record


def pilot(rev):
    started = monotonic()
    require(len(rev)==40 and all(ch in "0123456789abcdef" for ch in rev),"revision")
    stamp = Path("runs/wave-long-sn-pilot.txt").read_text().splitlines()
    require(stamp[0]==PIN+" "+rev and any("library src cleverly __init__.py" in s for s in stamp),
            "runtime pin")
    require(all(os.environ.get(k)=="1" for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS",
            "MKL_NUM_THREADS","BLIS_NUM_THREADS","NUMEXPR_NUM_THREADS","POLARS_MAX_THREADS")),
            "thread caps")
    emit("start",library=PIN,plans=rev,pilot_only=True,cases=CASES)
    exact_law(RARE)
    exact_law(.5)
    design()
    rows = []
    for j,case in enumerate(CASES):
        for i in range(8):
            seed = 71650000+100*j+i
            rows.append(attempt(case,seed,seed+1000000))
    problems = [r["seed"] for r in rows if not r["ok"]]
    for case in ("tail","dense","six","warn"):
        if not any(r["case"]==case and r["returned"] for r in rows):
            problems.append("missing return "+case)
    emit("complete",attempts=len(rows),problems=problems,seconds=monotonic()-started,
         rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
    return 2 if problems else 0


if __name__=="__main__":
    require(len(sys.argv)==3 and sys.argv[1]=="pilot","excluded pilot only")
    raise SystemExit(pilot(sys.argv[2]))
