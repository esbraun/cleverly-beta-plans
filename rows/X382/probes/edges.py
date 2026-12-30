"""Weighted boundaries, realized folds and saved draws."""
from check import *
from cleverly.longitudinal import LongitudinalData
def run(d,cls,active,cluster=False,**kw):
    switch(d,active)
    est=cls({"a":1,"b":0},reference="b",random_state=0,
        outcome_learner=t.LogisticRegression(),treatment_learner=t.LogisticRegression(),
        pseudo_learner=t.LinearRegression(),horizons=[2],simultaneous=False,**kw)
    return est.fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],
                   weights="wt",id="group" if cluster else None)

d=t.sample(7)
a=d.A==1
m=a&(d.Y1==0)
d["group"]=np.arange(len(d))//10
d.loc[d.group<2,"wt"]=0
ref=run(d,LTMLE,False,n_folds=3)
f=ref.folds.assignment
print("fold",np.unique(f,return_counts=True))
part=d.copy()
part.loc[m&(f==f[0])&(d.wt>0),"Y2"]=1.
part.loc[m&(d.wt==0),"Y2"]=1.
for name,x,kw in [
    ("empty arm",d.assign(wt=d.wt*(~a)),dict(n_folds=1)),
    ("empty node",d.assign(wt=d.wt*(~m)),dict(n_folds=1)),
    ("empty validation",d.assign(wt=d.wt*(f!=f[0])),dict(n_folds=3)),
    ("empty training",d.assign(wt=d.wt*(f==f[0])),dict(n_folds=3)),
    ("clusters",d,dict(cluster=True,n_folds=1)),
    ("repeated",d,dict(n_folds=3,repeats=2)),
    ("partial",part,dict(n_folds=3))]:
    print(name,sum(x.wt>0),sum(m&(x.wt>0)),x.loc[m&(x.wt>0),"Y2"].sum(),flush=True)
    for cls in (LTMLE,SDR):
        for active,frame in [(False,x),(True,x),(False,x[x.wt>0].reset_index(drop=True))]:
            try: r=run(frame,cls,active,**kw)
            except Exception as e:
                print(cls.__name__,active,type(e).__name__,str(e)[:96])
                continue
            saved=pickle.loads(pickle.dumps(r))
            assert status(saved)==status(r)
            flags=[[s.constant_folds for s in next(iter(draw.fits.values())).steps] for draw in saved.repeats]
            e=next(iter(saved.estimates.values()))
            print(cls.__name__,active,round(e.psi,7),[v[1] for v in status(r)],flags,
                  e.node.loadings.nodes if e.node else None,flush=True)
