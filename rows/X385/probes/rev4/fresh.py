"""Run after repeat.py. Append each completed draw and resume by case and index."""
import csv
from pathlib import Path
import sys
from time import process_time
import warnings
warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from cleverly.longitudinal import LTMLE, SDR, IPSI, DynamicRegimen, Repeated
from cleverly.interventions import Incremental
from cleverly.longitudinal import estimator as E
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
from support import projection, checks

here = Path(__file__).parent
exec((here.parent/"close-check/blocks.py").read_text().split("from scipy.linalg")[1]
     .split("def flags")[0].replace(" import qr","from scipy.linalg import qr"))
rule = DynamicRegimen("r",(lambda h: 1.*(h["W"]>.5),),rule_kind="known")
original = E._msm_estimates
def capture(data, fits, **kw):
    global panel, m
    panel = data
    m = next(f for f in fits if f.cause in (None, "first"))
    return original(data, fits, **kw)
E._msm_estimates = capture
smooth = "line quadratic additive logline sdrline ipsiline weighted".split()
cost = "three units masses ghosts regimens visits crossed loglines sdr tilt small site1 site4".split()
events = [law+"-"+method for law in ("survival","competing")
          for method in ("iterated","hazard","hazard-lines")]


def trial(case, i):
    event = case in events
    site = case.startswith("site")
    control = case in smooth
    n = 600
    rng = np.random.default_rng((3855100 if event else 3854100)+i)
    a, v = rng.integers(2, size=(2,n))
    w = rng.random(n)
    z = rng.uniform(-1,1,n)
    g = rng.integers(3,size=n)
    site_id = (np.arange(n) < (int(case[-1]) if site else 0)).astype(float)
    df = pd.DataFrame(dict(A=a,V=v,W=w,Z=z,G=g,S=site_id))
    est = IPSI if case in ("tilt","ipsiline") else SDR if case in ("sdr","sdrline") else LTMLE
    follow = np.ones(n,bool) if est is IPSI else a == (w>.5)
    hot = (a==1) & follow & (g==2)
    last = 2 if event or case in ("visits","crossed") else 1
    link = "logit" if event else "log" if case in ("loglines","logline") else "identity"
    plans = {"r":Incremental(2.) if est is IPSI else rule}
    opts = {}
    if case in ("regimens","crossed"):
        plans["n"] = (0,)
    if event:
        comp = case.startswith("competing")
        u, q = rng.random((2,n))
        d = (u>=.9) & comp
        risk = (u>=.12) & ~d
        df["B"] = (u<.12).astype(float)
        df["Y"] = np.where(risk,q<np.where(hot,.008,.24),np.nan)
        outcome = ["B","Y"]
        if comp:
            df["D"] = d.astype(float)
            df["F"] = np.where(risk,q>=.9,np.nan)
            outcome = {"first":outcome, "second":["D","F"]}
        def logit(x):
            return np.log(x/(1-x))
        s = .78 if comp else .88
        truth = logit(.12+s*.124)-logit(.12+s*.24)
        if "iterated" in case: opts.update(pseudo_learner=LinearRegression())
        if "hazard" in case:
            opts.update(survival_model="hazard", targeting="one_step")
    else:
        rare = rng.binomial(1,.01,n)
        ordinary = rng.gamma(2,2.5,n)
        df["Y"] = ordinary if site or control else np.where(hot,1000*rare,ordinary)
        df["B"] = rng.gamma(2,2.5,n)
        outcome = "Y" if last == 1 else Repeated(["B","Y"])
        opts.update(q_bounds=(0 if link=="log" else -1,2000))
        truth = dict(units=2.5/64, loglines=np.log(1.5), tilt=10/3,
                     small=(5-7.5*2**-42)/(1-2**-42)).get(case, 0 if control or site else 2.5)
    def design(l,t,h):
        G, Z = np.asarray(h["G"]), np.asarray(h["Z"])
        I = np.ones_like(Z)
        if control:
            if case == "quadratic": return np.c_[I,Z,Z**2]
            if case == "additive": return np.c_[I,Z,h["V"]]
            return np.c_[I,Z]
        if site: return np.c_[I,h["S"]]
        A, B = (G==1)*1., (G==2)*1.
        if case == "units": A, B = A/64, B*64
        if case == "ghosts": B += 3*(Z>.8)
        if case == "small": B += (G==0)*2**-42
        x = np.c_[I,A,B]
        if case in ("sdr","loglines") or case.endswith("-lines"):
            x = np.c_[x,x*Z[:,None]]
        cols = [x*((l,t)==("r",last))]
        for label in plans:
            for j in range(1,last+1):
                if (label,j) != ("r",last):
                    tail = np.c_[I,Z,Z**2] if case in ("regimens","visits") else np.c_[I,Z]
                    cols.append(tail*((label,j)==(l,t)))
        return np.column_stack(cols)
    def weights(l,t,h):
        Z = np.asarray(h["Z"])
        if case == "weighted": return 2+Z
        if case == "ghosts": return (Z<=.8)*1.
        return np.choose(np.asarray(h["G"],int),[1.,1e-4,1e4])
    if case in ("ghosts","masses","weighted"):
        opts_m = dict(weights=weights,weights_kind="known")
    else:
        opts_m = {}
    terms = tuple("abcdefghi"[:design("r",last,df).shape[1]])
    msm = MSM(design=design,terms=terms,design_kind="known",link=link,**opts_m)
    fitted = est(plans, msm=msm,n_folds=1,random_state=0,**opts,
                 outcome_learner=LogisticRegression() if event else LinearRegression(),
                 treatment_learner=LogisticRegression()).fit(
        df,outcome=outcome,baseline=["V","W","Z","G"]+(["S"] if site else []),
        treatment=["A"] if last==1 else "A",time_varying=[[]]*last)
    parts = projection(panel,m)
    j = 1 if control or site else 0 if case=="small" else 2
    e = fitted.estimates["msm_regimen["+terms[j]+(E.CAUSE_INFIX+"first" if event and comp else "")+"]"]
    X = m.model.design
    active = m.model.weights > 0
    idx = next(k for k,f in enumerate(m.fits) if f.horizon==last and m.model.cells[k].label=="r")
    y = df.Y.to_numpy()
    def flat(values, rows):
        for b in (0,1):
            r = values[rows & (a==b)]
            if len(r) and np.ptp(r)==0:
                return True
        return False
    eligible = follow & np.isfinite(y) & active[:,idx]
    group = site_id if site else g
    expected = False if control else any(flat(y,eligible & (group==b)) for b in (0,1 if site else 2))
    sibling = flat(y,eligible & (group==0)) if not control else False
    def flag(masks):
        for mask in masks:
            for k,f in enumerate(m.fits):
                if f.hazard_clever is not None:
                    scored = f.hazard_clever[:,f.horizon-1]!=0
                    if f.horizon==2: scored &= risk
                else:
                    step = next(t for t in f.steps if t.time==f.horizon)
                    scored = step.trained_on & (step.clever!=0)
                values = np.asarray(panel.event_by(f.horizon,f.cause) if event else panel.outcome_at(f.horizon))
                scored = scored & np.isfinite(values)
                if k==idx:
                    assert np.array_equal(scored & active[:,k],eligible)
                if flat(values,scored & mask[:,k]):
                    return True
        return False
    ux, ix = np.unique(X[active],axis=0,return_inverse=True)
    part, read = blocks(ux,j)
    old = np.full(active.shape,-1)
    old[active] = part[ix]
    first = flag(old==b for b in read)
    actual = flag(checks(parts,j))
    other = flag(checks(parts,0)) if j else False
    shown = e.supplies_inference
    hit = shown and e.ci[0]<=truth<=e.ci[1]
    return list(map(int,[expected,first,actual,shown,hit,other,sibling,
                         site and not np.any(eligible & (site_id==1))]))+[e.inference]


if __name__ == "__main__":
    path = here/"verified.csv"
    fields = "case i expected initial exact shown hit base base_expected empty status error cpu".split()
    prior = list(csv.DictReader(path.open())) if path.exists() else []
    seen = {(r["case"],int(r["i"])) for r in prior}
    with path.open("a",newline="") as out:
        writer = csv.writer(out,lineterminator="\n")
        if not prior: writer.writerow(fields)
        for case in cost+events+smooth:
            for i in range(60):
                if (case,i) in seen: continue
                start = process_time()
                try:
                    values = trial(case,i)
                    error = ""
                except Exception as exc:
                    error = type(exc).__name__
                    if i==0 or error in ("AssertionError","AttributeError","TypeError","KeyError"):
                        raise
                    values = [0]*8+[""]
                writer.writerow([case,i,*values,error,round(process_time()-start,5)])
                out.flush()
            print(case,flush=True)
