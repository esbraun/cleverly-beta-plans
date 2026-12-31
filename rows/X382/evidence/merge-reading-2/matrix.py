from common import *
import numpy as np, pandas as pd, pickle, hashlib
from cleverly.longitudinal import LTMLE, sequential
from cleverly.learners.crossfit import Folds
from cleverly.interventions import ModifiedPolicy
from cleverly.inference import node_variance as nv
from tests.discrete_law_longitudinal import CellMeans
original=nv.cell_reach
def audit(units,order,mass,coefficient,**kw):
    active=(mass>0)|(coefficient>0)
    cuts=nv._significant(order[active])
    calls.append(("cluster" if len(order)<kw["n"] else "row",np.unique(cuts,return_counts=True)[1].tolist()))
    return original(units,order,mass,coefficient,**kw)
nv.cell_reach=audit
calls=[]
def up(a,history):
    return np.ones_like(a)
def fit(model,case,scale,extra):
    calls.clear()
    rows=[]
    for g in range(42):
        for a in (0,1):
            for j in range(6):
                w=1.
                if case=="range": w=[1e-5,1,1000,1,1e4,1][g%6]
                if case in ("cluster","split"): w=1.000000001 if j in (2,4) else 1.
                if case=="cluster": w*=1+(g%3)*0.01
                if case=="fold": w=1+g%3
                y1=float(j==0)
                y2=float(y1 or (not a and j==1))
                rows.append((g,g%2,a,np.nan if y1 else j%2,y1,y2,w*scale))
    rows.extend((45+5*(i%4),i%2,1,1,0.,1.,0.) for i in range(extra))
    d=pd.DataFrame(rows,columns="g W A B Y1 Y2 wt".split())
    args=dict(outcome_learner=CellMeans(),treatment_learner=CellMeans())
    if model=="iterated_mean": args.update(pseudo_learner=CellMeans())
    arms={"a":1,"b":0}
    if case=="policy": arms={"p":ModifiedPolicy("up",apply=up,policy_kind="known")}
    outcomes=["Y1","Y2"]
    if case=="multi":
        d["Y3"]=d.Y2
        outcomes.append("Y3")
    if case=="policy": d.loc[d.wt>0,"Y2"]=d.Y1
    if case=="none": d.loc[d.wt>0,["Y1","Y2"]]=0.
    if case=="full":
        d["Y1"]=0.
        d["Y2"]=1.
    k=5 if case=="fold" else 1
    est=LTMLE(arms,horizons=[len(outcomes)],n_folds=k,random_state=31,simultaneous=False,
              survival_model=model,**args)
    if k>1: est._frozen_folds=(Folds((d.g%k).to_numpy(),k),)
    kw=dict(id="g") if case=="cluster" else {}
    r=est.fit(d,outcome=outcomes,baseline=["W"],weights="wt",
              treatment=["A","B"] if case in ("tie","cluster","split") else "A",**kw)
    states=[]
    vals=[]
    for name,e in r.estimates.items():
        states.append((name,e.inference,e.support.label,e.supplies_inference))
        vals.append([float(e.psi),float(e.plugin_std_error),float(e.node.node_variance if e.node else 0),
                     *(list(map(float,e.ci)) if e.supplies_inference else [])])
    cells=[sequential.boundary_cells(f) for f in r.fits.values()]
    snapshot=pickle.dumps((dict(r.estimates),cells,states,vals),protocol=5)
    return states,vals,list(calls),hashlib.sha256(snapshot).hexdigest()
def run():
    count=0
    for model in ("iterated_mean","hazard"):
        for case in "tie split range cluster fold multi policy none full".split():
            for scale in (1,17):
                try:
                    s,v,c,h=fit(model,case,scale,0)
                    print("positive",model,case,scale,h)
                    count+=1
                    if tree=="before": continue
                    t,u,b,_=fit(model,case,scale,61)
                    print("state",s,"same" if s==t else t,"first",v[0],"cuts",c,"same" if c==b else b)
                    if s==t:
                        print("max abs psi SE variance lower upper",np.max([np.abs(np.subtract(x,y)).tolist()+[0.]*(5-len(x)) for x,y in zip(v,u)],axis=0).tolist())
                except Exception as e: print("ERROR",model,case,scale,type(e).__name__,str(e)[:180])
    print("count",count)
save("matrix-"+tree,run)

