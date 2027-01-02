import warnings
from screen import sample,np
from base import _iptw
from cleverly.estimators.serialize import dumps,loads

d,_,p=sample("600-0.5-d",7422937902001)
for kind in ["reverse","zero","repeat","cluster","constant","scale"]:
    values=[]
    for change in (False,True):
        x=d.copy()
        ix=np.arange(len(x))
        cfg=dict(random_state=74229379,estimands=["ate"],max_iter=1000)
        kw={}
        if kind=="reverse" and change: ix=ix[::-1]
        if kind=="zero":
            if change:
                x["wt"]=(ix>=30).astype(float)
                kw.update(weights="wt",mechanism_law="target")
            else: ix=ix[30:]
        if kind=="repeat": cfg.update(cross_fit=True,n_folds=3,repeats=3)
        if kind=="cluster":
            x["cl"]=ix//2
            kw.update(id="cl")
        if kind=="constant": x.loc[x.A==1,"Y"]=1.
        if change and kind in ("repeat","cluster","constant"): x.Y+=7
        if change and kind=="scale": x.Y*=4
        with warnings.catch_warnings(record=True):
            f=_iptw(**cfg).fit(x.iloc[ix].reset_index(drop=True),outcome="Y",
                treatment="A",covariates=["W1","W2"],treatment_probabilities=np.c_[1-p,p][ix],**kw).single()
        e=f.estimates["ate"]
        assert loads(dumps(f)).estimates["ate"].psi==e.psi
        values.append(e.psi/(4 if change and kind=="scale" else 1))
    print(kind,values[1]-values[0],e.inference,flush=True)
