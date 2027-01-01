from check import *
from cleverly.estimators.serialize import dumps,loads
f=data(np.random.default_rng([387170011,1,1,1,1]))
for mode in ("raw","flip","reverse","zero","rescale","cost","single","empty","heavy"):
    t=f.copy()
    kw={}
    m=(t.W>.98)&(t.A==1)
    if mode=="flip": t.Y=1-t.Y
    if mode=="reverse": t=t.iloc[::-1].reset_index(drop=True)
    if mode=="cost": t.Y=t.Y*100.
    if mode=="single": t.Y=0
    if mode=="empty": t.loc[m,"A"]=0
    if mode in ("zero","rescale","heavy"):
        t["H"]=100. if mode=="rescale" else 1.
        if mode=="zero":
            t.loc[len(t)]=[.999,1,1,0]
        if mode=="heavy": t.loc[t.index[m][0],"H"]=40
        kw=dict(weights="H")
    try:
        r=fit(t,**kw)
        e=r.estimates["ey_regimen[rule]"]
        if mode=="raw":
            e=loads(dumps(r)).estimates[e.name]
        s=assess(e)
        print(mode,e.psi,e.inference,s[1].ci if s else None)
    except Exception as err: print(mode,type(err).__name__,str(err)[:100])
for e in point(f).single().estimates.values():
    s=assess(e)
    print(e.name,e.inference,s[1].ci if s else None)
for config in [dict(n_folds=5,repeats=2),dict(n_folds=1,g_bounds=(.49,.51)),
               dict(n_folds=1,cluster_variance="jackknife")]:
    try:
        rule=DynamicRegimen("rule",(lambda h:(h["W"]>.98).astype(float),),rule_kind="known")
        t=f.assign(G=np.arange(len(f))%50)
        z=LTMLE({"rule":rule},outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
            random_state=387170011,**config).fit(t,outcome="Y",treatment=["A"],baseline=["W"],
            time_varying=[[]],id="G" if "cluster_variance" in config else None)
        e=next(iter(z.estimates.values()))
        print(config,e.inference,e._before_level and e._before_level.inference)
    except Exception as err: print(config,type(err).__name__,str(err)[:120])
